"""
LLM Honeypot - Main Entry Point
================================
Initializes the RAG service and starts the SSH honeypot server.
All components use singletons to ensure a single initialization.
"""

import os
import sys
import signal
import logging
from dotenv import load_dotenv

# Configure logging before imports
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("honeypot.main")


def main():
    load_dotenv()

    log.info("=" * 50)
    log.info("  LLM HONEYPOT - Initializing")
    log.info(f"  Provider : {os.getenv('LLM_PROVIDER', 'ollama')}")
    log.info(f"  Model    : {os.getenv('LLM_MODEL', 'llama3.2')}")
    log.info(f"  SSH Port : {os.getenv('SSH_PORT', '2222')}")
    log.info("=" * 50)

    # ── 1. Audit Logger (async, always first) ──────────────────
    from logger.audit_logger import AuditLogger
    logs_path = os.getenv("LOGS_PATH", "./logs")
    audit_logger = AuditLogger(logs_path)

    # ── 2. RAG / LLM Service (singleton, heavy init) ───────────
    log.info("Initializing RAG service (may take a moment)...")
    try:
        from rag.rag_service import RagService
        rag_service = RagService()
        log.info("✅ RAG service initialized successfully.")
    except Exception as e:
        log.error(f"❌ Fatal: Failed to initialize RAG service: {e}", exc_info=True)
        sys.exit(1)

    # ── 3. Orchestrator (middleware core) ──────────────────────
    from middleware.orchestrator import Orchestrator
    orchestrator = Orchestrator(rag_service=rag_service, audit_logger=audit_logger)

    # ── 4. SSH Honeypot Server ─────────────────────────────────
    from ssh_server.server import HoneypotSSHServer
    ssh_host = os.getenv("SSH_HOST", "0.0.0.0")
    ssh_port = int(os.getenv("SSH_PORT", "2222"))
    ssh_keys = os.getenv("SSH_KEYS_PATH", "./ssh_keys")

    server = HoneypotSSHServer(
        host=ssh_host,
        port=ssh_port,
        keys_path=ssh_keys,
        orchestrator=orchestrator,
        audit_logger=audit_logger,
    )

    # ── Graceful shutdown ──────────────────────────────────────
    def handle_shutdown(sig, frame):
        log.info("Shutdown signal received. Stopping gracefully...")
        server.stop()
        audit_logger.stop()
        log.info("Honeypot stopped.")
        sys.exit(0)

    signal.signal(signal.SIGTERM, handle_shutdown)
    signal.signal(signal.SIGINT, handle_shutdown)

    log.info(f"🍯 Honeypot SSH server listening on {ssh_host}:{ssh_port}")
    server.start()  # Blocking


if __name__ == "__main__":
    main()
