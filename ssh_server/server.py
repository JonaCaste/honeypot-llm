"""
SSH Server - Network Interface Module
=======================================
CRISP-DM Deployment Phase: The attacker's first point of contact.

Uses Paramiko to create a realistic SSH-2.0 server that:
- Presents itself as OpenSSH_8.9p1 Ubuntu (realistic fingerprint)
- Accepts ALL credential combinations (username + password logging)
- Handles concurrent sessions via threading
- Auto-generates RSA host key on first run
- Delegates shell sessions to HoneypotSessionHandler
"""

import os
import socket
import threading
import logging
import paramiko

from .session_handler import HoneypotSessionHandler

log = logging.getLogger("honeypot.server")


class HoneypotSSHServer:
    """
    Multi-threaded SSH server that accepts all authentication attempts
    and routes interactive shell sessions to the LLM middleware.
    """

    def __init__(self, host: str, port: int, keys_path: str, orchestrator, audit_logger):
        self.host = host
        self.port = port
        self.orchestrator = orchestrator
        self.audit_logger = audit_logger
        self._running = False
        self._socket: socket.socket | None = None
        self._host_key = self._load_or_generate_host_key(keys_path)

    # ─── Host Key ──────────────────────────────────────────────────

    def _load_or_generate_host_key(self, keys_path: str) -> paramiko.RSAKey:
        os.makedirs(keys_path, exist_ok=True)
        key_file = os.path.join(keys_path, "ssh_host_rsa_key")

        if os.path.exists(key_file):
            log.info(f"Loading SSH host key from {key_file}")
            return paramiko.RSAKey(filename=key_file)

        log.info("Generating new 2048-bit RSA host key...")
        key = paramiko.RSAKey.generate(bits=2048)
        key.write_private_key_file(key_file)
        log.info(f"Host key saved to {key_file}")
        return key

    # ─── Server Lifecycle ──────────────────────────────────────────

    def start(self):
        """Starts the TCP listener and blocks indefinitely."""
        self._running = True
        self._socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._socket.bind((self.host, self.port))
        self._socket.listen(50)
        self._socket.settimeout(1.0)  # Non-blocking accept for clean shutdown

        log.info(f"SSH honeypot listening on {self.host}:{self.port}")

        while self._running:
            try:
                client_sock, client_addr = self._socket.accept()
                log.info(f"New connection: {client_addr[0]}:{client_addr[1]}")
                thread = threading.Thread(
                    target=self._handle_client,
                    args=(client_sock, client_addr),
                    daemon=True,
                    name=f"session-{client_addr[0]}",
                )
                thread.start()
            except socket.timeout:
                continue
            except OSError:
                break

    def stop(self):
        self._running = False
        if self._socket:
            try:
                self._socket.close()
            except OSError:
                pass

    # ─── Connection Handler ────────────────────────────────────────

    def _handle_client(self, client_sock: socket.socket, client_addr: tuple):
        transport = None
        try:
            transport = paramiko.Transport(client_sock)
            transport.add_server_key(self._host_key)

            # Spoof a realistic OpenSSH version string
            transport.local_version = "SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.6"

            server_iface = _HoneypotServerInterface(
                client_addr=client_addr,
                audit_logger=self.audit_logger,
            )
            transport.start_server(server=server_iface)

            # Wait for client to open a channel
            channel = transport.accept(timeout=30)
            if channel is None:
                log.debug(f"No channel opened by {client_addr[0]}")
                return

            # Wait for shell/exec request
            server_iface.shell_event.wait(timeout=20)
            if not server_iface.shell_requested:
                channel.close()
                return

            # Delegate to session handler
            handler = HoneypotSessionHandler(
                channel=channel,
                client_addr=client_addr,
                username=server_iface.username,
                password=server_iface.password,
                orchestrator=self.orchestrator,
                audit_logger=self.audit_logger,
            )
            handler.handle()

        except paramiko.SSHException as e:
            log.debug(f"SSH exception from {client_addr[0]}: {e}")
        except Exception as e:
            log.error(f"Unexpected error from {client_addr[0]}: {e}", exc_info=True)
        finally:
            if transport:
                try:
                    transport.close()
                except Exception:
                    pass
            try:
                client_sock.close()
            except Exception:
                pass


class _HoneypotServerInterface(paramiko.ServerInterface):
    """
    Paramiko ServerInterface implementation.
    Accepts ALL authentication attempts to maximize attacker retention.
    Captures and logs all credentials for threat intelligence.
    """

    def __init__(self, client_addr: tuple, audit_logger):
        self.client_addr = client_addr
        self.audit_logger = audit_logger
        self.username: str = ""
        self.password: str = ""
        self.shell_event = threading.Event()
        self.shell_requested = False

    # ─── Authentication Handlers ───────────────────────────────────

    def get_allowed_auths(self, username: str) -> str:
        return "password,publickey"

    def check_auth_password(self, username: str, password: str) -> int:
        self.username = username
        self.password = password
        self.audit_logger.log_auth_attempt(
            client_ip=self.client_addr[0],
            client_port=self.client_addr[1],
            username=username,
            password=password,
        )
        # Honeypot: always accept
        return paramiko.AUTH_SUCCESSFUL

    def check_auth_publickey(self, username: str, key) -> int:
        self.username = username
        self.password = "(public-key)"
        self.audit_logger.log_auth_attempt(
            client_ip=self.client_addr[0],
            client_port=self.client_addr[1],
            username=username,
            password="(public-key)",
        )
        # Accept public keys too (attacker might try with a key)
        return paramiko.AUTH_SUCCESSFUL

    def check_auth_none(self, username: str) -> int:
        return paramiko.AUTH_FAILED

    # ─── Channel Handlers ──────────────────────────────────────────

    def check_channel_request(self, kind: str, chanid: int) -> int:
        if kind == "session":
            return paramiko.OPEN_SUCCEEDED
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED

    def check_channel_pty_request(
        self, channel, term: str, width: int, height: int,
        pixelwidth: int, pixelheight: int, modes: bytes
    ) -> bool:
        return True

    def check_channel_shell_request(self, channel) -> bool:
        self.shell_requested = True
        self.shell_event.set()
        return True

    def check_channel_exec_request(self, channel, command: bytes) -> bool:
        # Also accept exec requests (e.g. non-interactive SSH commands)
        self.shell_requested = True
        self.shell_event.set()
        return True

    def check_channel_window_change_request(
        self, channel, width: int, height: int,
        pixelwidth: int, pixelheight: int
    ) -> bool:
        return True
