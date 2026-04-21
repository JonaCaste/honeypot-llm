"""
Core Middleware Orchestrator
==============================
The intellectual core of the honeypot. Receives raw shell commands,
routes them through RAG context retrieval and LLM inference, manages
session state, and returns authentic-looking terminal output.

Implements CRISP-DM "Preparation" and "Modeling" phases:
- Parses raw commands (cd, export, exit)
- Injects session context + RAG knowledge into LLM prompt
- Maintains cwd consistency across the session
"""

import os
import re
import time
import logging

from middleware.session_state import SessionState
from middleware.prompt_builder import PromptBuilder
from rag.rag_service import RagService
from logger.audit_logger import AuditLogger

log = logging.getLogger("honeypot.orchestrator")

# Commands that produce no output and don't need LLM
_SILENT_COMMANDS = {"clear", "reset", ":"}

# Error indicators from LLM response indicating cd failure
_CD_ERROR_PATTERNS = [
    "No such file or directory",
    "Not a directory",
    "Permission denied",
    "cannot access",
]


class Orchestrator:
    """
    Routes attacker commands through:
    1. Local parsing (cd, export, exit — handled natively)
    2. RAG context retrieval
    3. LLM inference with structured prompt
    4. Response cleaning and session state update
    5. Async audit logging
    """

    def __init__(self, rag_service: RagService, audit_logger: AuditLogger):
        self.rag = rag_service
        self.logger = audit_logger
        self.prompt_builder = PromptBuilder()
        self._hostname = os.getenv("HONEYPOT_HOSTNAME", "finance-api-01")

    # ─── Public API ────────────────────────────────────────────────

    def process_command(self, command: str, session: SessionState) -> str:
        """
        Main entry point. Processes a shell command and returns
        the terminal response to send back to the attacker.
        """
        start = time.monotonic()
        command = command.strip()

        # Track in session history (before routing)
        session.add_command(command)

        # Extract base command name
        parts = command.split()
        cmd_name = parts[0] if parts else ""

        # ── Route command ──────────────────────────────────────
        try:
            if not command:
                return ""

            if cmd_name in _SILENT_COMMANDS:
                response = ""
                self.logger.log_command(session, command, response, time.monotonic() - start)
                return response

            if cmd_name == "cd":
                return self._handle_cd(command, parts, session, start)

            if cmd_name == "export":
                return self._handle_export(command, session, start)

            if cmd_name in ("unset",):
                return self._handle_unset(command, parts, session, start)

            # All other commands → RAG + LLM
            return self._llm_route(command, session, start)

        except Exception as e:
            log.error(f"Orchestrator error processing '{command}': {e}", exc_info=True)
            return f"bash: {cmd_name}: command not found"

    # ─── Local Command Handlers ────────────────────────────────────

    def _handle_cd(self, command: str, parts: list, session: SessionState, start: float) -> str:
        """
        Handles 'cd' natively for cwd tracking, but delegates to LLM
        for validation (knows which paths are valid from RAG context).
        Returns empty string on success, error string on failure.
        """
        target = parts[1] if len(parts) > 1 else "~"
        old_cwd = session.cwd
        tentative_cwd = session.resolve_path(target)

        # Tentatively set the cwd so the prompt includes the new path
        session.cwd = tentative_cwd

        # Ask LLM to generate the cd response (empty = success, error = failure)
        response = self._llm_route(command, session, start)

        # Roll back if LLM indicated failure
        if any(err in response for err in _CD_ERROR_PATTERNS):
            session.cwd = old_cwd
        else:
            # Update env vars to reflect new cwd
            session.env_vars["PWD"] = session.cwd

        return response

    def _handle_export(self, command: str, session: SessionState, start: float) -> str:
        """Handles 'export VAR=value' — updates session env vars silently."""
        match = re.match(r"export\s+([A-Za-z_]\w*)(=(.*))?", command)
        if match:
            var_name = match.group(1)
            var_value = (match.group(3) or "").strip("'\"\\ ")
            session.env_vars[var_name] = var_value
        self.logger.log_command(session, command, "", time.monotonic() - start)
        return ""

    def _handle_unset(self, command: str, parts: list, session: SessionState, start: float) -> str:
        """Handles 'unset VAR' — removes env var from session."""
        if len(parts) > 1:
            session.env_vars.pop(parts[1], None)
        self.logger.log_command(session, command, "", time.monotonic() - start)
        return ""

    # ─── LLM Route ────────────────────────────────────────────────

    def _llm_route(self, command: str, session: SessionState, start: float) -> str:
        """
        Full RAG + LLM pipeline:
        1. Retrieve semantically relevant context from ChromaDB
        2. Build structured, injection-resistant prompt
        3. Invoke LLM
        4. Clean response
        5. Log interaction
        """
        # Step 1: RAG retrieval
        k = int(os.getenv("RAG_RETRIEVAL_K", "6"))
        rag_context = self.rag.retrieve_context(command, k=k)

        # Step 2: Build prompt
        prompt = self.prompt_builder.build(
            command=command,
            session=session,
            rag_context=rag_context,
            hostname=self._hostname,
        )

        # Step 3: LLM inference
        raw_response = self.rag.invoke_llm(prompt)

        # Step 4: Clean response
        response = self._clean_response(raw_response)

        # Step 5: Log
        latency = time.monotonic() - start
        self.logger.log_command(session, command, response, latency)
        log.debug(f"[{session.session_id}] '{command}' → {len(response)} chars in {latency*1000:.0f}ms")

        return response

    # ─── Response Cleaning ─────────────────────────────────────────

    def _clean_response(self, response: str) -> str:
        """
        Strips any AI artifacts the LLM might add despite instructions:
        - Markdown code fences (```bash ... ```)
        - Explanatory prefixes ("Here is the output:", etc.)
        - Trailing whitespace
        """
        if not response:
            return ""

        # Remove markdown code fences
        response = re.sub(r"^```[\w]*\r?\n", "", response)
        response = re.sub(r"\n```\s*$", "", response)

        # Remove common AI prefixes if LLM ignores instructions
        ai_prefixes = [
            r"^Here(?:'s| is) the (?:terminal )?output[:\s]*",
            r"^(?:Terminal |Shell )?[Oo]utput[:\s]*",
            r"^Response[:\s]*",
            r"^Result[:\s]*",
        ]
        for pattern in ai_prefixes:
            response = re.sub(pattern, "", response, flags=re.IGNORECASE)

        return response.rstrip()
