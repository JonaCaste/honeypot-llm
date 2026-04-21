"""
Session State - Tracks per-connection attacker session data.
Maintains CWD, env vars, command history, and identity metadata.
"""

import uuid
from datetime import datetime, timezone
from pathlib import PurePosixPath


class SessionState:
    """
    Encapsulates all mutable state for a single attacker SSH session.
    Thread-safe for read/write from the session handler thread.
    """

    # Known valid users and their metadata
    _USER_MAP = {
        "root":      {"uid": 0,    "gid": 0,    "home": "/root",          "groups": "root"},
        "ubuntu":    {"uid": 1001, "gid": 1001, "home": "/home/ubuntu",   "groups": "ubuntu,sudo,docker,adm,dialout"},
        "api_admin": {"uid": 1002, "gid": 1002, "home": "/home/api_admin","groups": "api_admin,docker"},
        "db_user":   {"uid": 1003, "gid": 1003, "home": "/home/db_user",  "groups": "db_user"},
        "admin":     {"uid": 1001, "gid": 1001, "home": "/home/ubuntu",   "groups": "ubuntu,sudo"},
    }
    _DEFAULT_USER = {"uid": 1100, "gid": 1100, "home": "/home/{}", "groups": "{}"}

    def __init__(
        self,
        username: str,
        password: str,
        client_ip: str,
        client_port: int,
        hostname: str = "finance-api-01",
    ):
        self.session_id = str(uuid.uuid4())[:8]
        self.username = username
        self.password = password
        self.client_ip = client_ip
        self.client_port = client_port
        self.hostname = hostname
        self.login_time = datetime.now(timezone.utc)

        # Resolve user metadata
        user_info = self._USER_MAP.get(
            username,
            {
                "uid": 1100,
                "gid": 1100,
                "home": f"/home/{username}",
                "groups": username,
            },
        )
        self.uid = user_info["uid"]
        self.gid = user_info["gid"]
        self.home_dir = user_info["home"]
        self.groups = user_info["groups"]

        # Shell state
        self.cwd = self.home_dir
        self.env_vars: dict[str, str] = {
            "HOME": self.home_dir,
            "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/games:/usr/local/games:/snap/bin",
            "SHELL": "/bin/bash",
            "TERM": "xterm-256color",
            "USER": username,
            "LOGNAME": username,
            "LANG": "en_US.UTF-8",
            "PWD": self.home_dir,
        }
        self.command_history: list[str] = []
        self.is_active: bool = True

    # ─── History ───────────────────────────────────────────────

    def add_command(self, command: str):
        """Append command to session history (capped at MAX_HISTORY)."""
        from os import getenv
        max_hist = int(getenv("MAX_HISTORY_COMMANDS", "15"))
        self.command_history.append(command)
        if len(self.command_history) > max_hist:
            self.command_history.pop(0)

    def get_history_str(self) -> str:
        if not self.command_history:
            return "(no previous commands)"
        return "\n".join(
            f"  [{i+1:>2}] {cmd}"
            for i, cmd in enumerate(self.command_history)
        )

    # ─── Path Resolution ───────────────────────────────────────

    def resolve_path(self, path: str) -> str:
        """Resolve relative/home paths into absolute POSIX paths."""
        path = path.strip()
        if not path or path == "~":
            return self.home_dir
        if path.startswith("~/"):
            return str(PurePosixPath(self.home_dir) / path[2:])
        if path.startswith("/"):
            # Normalize: remove double slashes, resolve ..
            return str(PurePosixPath(path))
        # Relative path
        return str(PurePosixPath(self.cwd) / path)

    # ─── Shell Prompt ──────────────────────────────────────────

    def get_prompt(self) -> str:
        """Returns the bash prompt string (sent after each command)."""
        symbol = "#" if self.username == "root" else "$"
        display_cwd = self.cwd
        if display_cwd.startswith(self.home_dir):
            display_cwd = "~" + display_cwd[len(self.home_dir):]
        return f"\r{self.username}@{self.hostname}:{display_cwd}{symbol} "

    # ─── Timing ────────────────────────────────────────────────

    def get_session_duration(self) -> float:
        """Returns elapsed session time in seconds."""
        return (datetime.now(timezone.utc) - self.login_time).total_seconds()

    def get_login_time_str(self) -> str:
        return self.login_time.strftime("%H:%M:%S UTC")
