"""
SSH Session Handler - Interactive Shell Emulator
=================================================
CRISP-DM Deployment Phase: Manages per-session I/O loop.

Handles:
- MOTD display (realistic Ubuntu 22.04 welcome message)
- Character-by-character terminal I/O with local echo
- Escape sequence filtering (arrow keys, function keys)
- Backspace, Ctrl+C, Ctrl+D handling
- Command buffering and submission to Orchestrator
- Prompt rendering after each command
"""

import os
import logging
from datetime import datetime, timezone

from middleware.session_state import SessionState

log = logging.getLogger("honeypot.session")

# ──────────────────────────────────────────────────────────────────────────────
# MOTD Template — mimics real Ubuntu 22.04 server
# ──────────────────────────────────────────────────────────────────────────────
_MOTD = """\r
Welcome to Ubuntu 22.04.3 LTS (GNU/Linux 5.15.0-91-generic x86_64)\r
\r
 * Documentation:  https://help.ubuntu.com\r
 * Management:     https://landscape.canonical.com\r
 * Support:        https://ubuntu.com/advantage\r
\r
  System information as of {date}\r
\r
  System load:  0.08               Processes:             147\r
  Usage of /:   45.2%% of 476.62GB  Users logged in:       0\r
  Memory usage: 63%%               IPv4 address for eth0: {ip}\r
  Swap usage:   2%%\r
\r
 * Strictly confidential. Unauthorized access is prohibited.\r
   Violations are logged and will be prosecuted.\r
\r
Last login: {last_login} from {last_ip}\r
\r
"""


class HoneypotSessionHandler:
    """
    Handles a single attacker's interactive SSH shell session.
    Runs in its own thread (spawned by server.py).
    """

    # Control byte constants
    _CR = 0x0D      # Carriage Return
    _LF = 0x0A      # Line Feed
    _BS = 0x08      # Backspace
    _DEL = 0x7F     # Delete (also backspace on most terminals)
    _ETX = 0x03     # Ctrl+C
    _EOT = 0x04     # Ctrl+D (EOF)
    _TAB = 0x09     # Tab
    _ESC = 0x1B     # Escape (start of escape sequence)

    def __init__(self, channel, client_addr: tuple, username: str, password: str,
                 orchestrator, audit_logger):
        self.channel = channel
        self.client_addr = client_addr
        self.orchestrator = orchestrator
        self.audit_logger = audit_logger

        hostname = os.getenv("HONEYPOT_HOSTNAME", "finance-api-01")
        server_ip = os.getenv("HONEYPOT_IP", "10.0.1.15")
        self._server_ip = server_ip

        self.session = SessionState(
            username=username,
            password=password,
            client_ip=client_addr[0],
            client_port=client_addr[1],
            hostname=hostname,
        )

    # ─── I/O Helpers ───────────────────────────────────────────────

    def _send(self, text: str):
        """Encode and send UTF-8 text to the SSH channel."""
        if not self.channel or self.channel.closed:
            return
        try:
            self.channel.send(text.encode("utf-8", errors="replace"))
        except Exception as e:
            log.debug(f"Send error ({self.client_addr[0]}): {e}")

    def _send_motd(self):
        now = datetime.now(timezone.utc)
        motd = _MOTD.format(
            date=now.strftime("%a %b %d %H:%M:%S UTC %Y"),
            ip=self._server_ip,
            last_login=now.strftime("Sun %b %d 02:33:18 2024"),
            last_ip="185.220.101.45",  # Looks like a Tor exit node (realistic)
        )
        self._send(motd)

    # ─── Main Session Loop ─────────────────────────────────────────

    def handle(self):
        """
        Blocking I/O loop for the attacker's session.
        Processes input byte by byte, buffers lines, dispatches commands.
        """
        # Log session start
        self.audit_logger.log_session_start(self.session)

        # Send MOTD and initial prompt
        self._send_motd()
        self._send(self.session.get_prompt())

        input_buffer = ""
        escape_state = 0  # FSM: 0=normal, 1=got_ESC, 2=got_ESC[

        try:
            while True:
                if not self.channel or self.channel.closed:
                    break

                try:
                    data = self.channel.recv(1024)
                except Exception:
                    break

                if not data:
                    break

                for byte in data:
                    # ── Escape sequence FSM ───────────────────────
                    if escape_state == 1:
                        escape_state = 2 if byte == 0x5B else 0  # '[' ?
                        continue
                    if escape_state == 2:
                        escape_state = 0  # Consume escape sequence byte
                        continue

                    # ── Control characters ────────────────────────
                    if byte == self._ESC:
                        escape_state = 1
                        continue

                    if byte in (self._CR, self._LF):
                        self._send("\r\n")
                        command = input_buffer.strip()
                        input_buffer = ""

                        if command:
                            if command in ("exit", "logout", "quit"):
                                self._send("logout\r\n")
                                return  # End session

                            # Dispatch to orchestrator → RAG → LLM
                            response = self.orchestrator.process_command(
                                command=command,
                                session=self.session,
                            )
                            if response:
                                # Normalize newlines for terminal
                                output = response.replace("\n", "\r\n")
                                if not output.endswith("\r\n"):
                                    output += "\r\n"
                                self._send(output)

                        self._send(self.session.get_prompt())
                        continue

                    if byte in (self._BS, self._DEL):
                        if input_buffer:
                            input_buffer = input_buffer[:-1]
                            self._send("\x08 \x08")  # Erase character
                        continue

                    if byte == self._ETX:  # Ctrl+C
                        self._send("^C\r\n")
                        input_buffer = ""
                        self._send(self.session.get_prompt())
                        continue

                    if byte == self._EOT:  # Ctrl+D
                        if not input_buffer:
                            self._send("logout\r\n")
                            return
                        continue

                    if byte == self._TAB:
                        # Tab completion placeholder (no-op for now)
                        continue

                    # ── Printable ASCII ───────────────────────────
                    if 0x20 <= byte <= 0x7E:
                        char = chr(byte)
                        input_buffer += char
                        self._send(char)  # Local echo

        except Exception as e:
            log.error(f"Session loop error ({self.client_addr[0]}): {e}", exc_info=True)
        finally:
            self.audit_logger.log_session_end(self.session)
            try:
                self.channel.close()
            except Exception:
                pass
            log.info(
                f"Session closed  id={self.session.session_id}  "
                f"ip={self.client_addr[0]}  "
                f"user='{self.session.username}'  "
                f"duration={self.session.get_session_duration():.1f}s  "
                f"cmds={len(self.session.command_history)}"
            )
