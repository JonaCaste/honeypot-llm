"""
Asynchronous Audit Logger
==========================
CRISP-DM Deployment Phase: Captures all honeypot events to a
daily rotating JSONL file without blocking the attacker's session.

Uses a background thread + queue so the I/O never adds latency
to the LLM response loop. Each line is a valid JSON object.

Log events:
  auth_attempt   → Credential capture (username, password, IP)
  session_start  → New SSH session established
  command        → Command + LLM response + latency
  session_end    → Session closed with full command history
"""

import json
import logging
import queue
import threading
from datetime import datetime, timezone
from pathlib import Path

log = logging.getLogger("honeypot.logger")


class AuditLogger:
    """
    Thread-safe, non-blocking audit logger.
    All writes are dispatched to a background thread via a queue.
    """

    def __init__(self, logs_path: str):
        self._path = Path(logs_path)
        self._path.mkdir(parents=True, exist_ok=True)
        self._queue: queue.Queue = queue.Queue(maxsize=10_000)
        self._running = True
        self._thread = threading.Thread(
            target=self._writer_loop,
            name="audit-logger",
            daemon=True,
        )
        self._thread.start()
        log.info(f"Audit logger ready. Logs directory: {self._path}")

    # ─── Public Logging Methods ────────────────────────────────────

    def log_auth_attempt(
        self,
        client_ip: str,
        client_port: int,
        username: str,
        password: str,
    ):
        """Logs credential capture — the most valuable honeypot intel."""
        self._enqueue({
            "event": "auth_attempt",
            "client_ip": client_ip,
            "client_port": client_port,
            "username": username,
            "password": password,
        })
        log.info(f"AUTH  {client_ip}:{client_port}  user='{username}'  pass='{password}'")

    def log_session_start(self, session):
        """Logs the beginning of an SSH session."""
        self._enqueue({
            "event": "session_start",
            "session_id": session.session_id,
            "client_ip": session.client_ip,
            "client_port": session.client_port,
            "username": session.username,
            "password": session.password,
        })
        log.info(f"SESSION_START  id={session.session_id}  from={session.client_ip}  user='{session.username}'")

    def log_command(
        self,
        session,
        command: str,
        response: str,
        latency_s: float,
    ):
        """Logs a command interaction — command input, LLM output, and latency."""
        self._enqueue({
            "event": "command",
            "session_id": session.session_id,
            "client_ip": session.client_ip,
            "username": session.username,
            "cwd": session.cwd,
            "command": command,
            "response": response,
            "latency_ms": round(latency_s * 1000, 1),
        })

    def log_session_end(self, session):
        """Logs session termination with full command history (forensic summary)."""
        self._enqueue({
            "event": "session_end",
            "session_id": session.session_id,
            "client_ip": session.client_ip,
            "username": session.username,
            "duration_s": round(session.get_session_duration(), 1),
            "command_count": len(session.command_history),
            "commands": session.command_history,
        })
        log.info(
            f"SESSION_END  id={session.session_id}  "
            f"duration={session.get_session_duration():.1f}s  "
            f"commands={len(session.command_history)}"
        )

    # ─── Shutdown ──────────────────────────────────────────────────

    def stop(self):
        """Gracefully flushes remaining entries and stops the writer thread."""
        self._running = False
        self._queue.put(None)  # Poison pill
        self._thread.join(timeout=5)

    # ─── Internal: Background Writer ───────────────────────────────

    def _enqueue(self, data: dict):
        """Adds timestamp and enqueues log entry (non-blocking)."""
        data["timestamp"] = datetime.now(timezone.utc).isoformat()
        try:
            self._queue.put_nowait(data)
        except queue.Full:
            log.warning("Audit log queue full! Dropping entry.")

    def _writer_loop(self):
        """Background thread: dequeues and writes log entries to file."""
        while self._running:
            try:
                entry = self._queue.get(timeout=1.0)
                if entry is None:
                    break  # Poison pill received
                self._write_entry(entry)
            except queue.Empty:
                continue
            except Exception as e:
                log.error(f"Logger writer error: {e}")

        # Flush remaining entries before exit
        while not self._queue.empty():
            try:
                entry = self._queue.get_nowait()
                if entry:
                    self._write_entry(entry)
            except queue.Empty:
                break

    def _write_entry(self, entry: dict):
        """Writes a single JSON line to today's log file."""
        date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        log_file = self._path / f"honeypot_{date_str}.jsonl"
        try:
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError as e:
            log.error(f"Failed to write log entry: {e}")
