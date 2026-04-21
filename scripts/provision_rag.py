"""
RAG Provisioning Script
========================
Run this script to verify and re-provision the RAG knowledge base
WITHOUT starting the full honeypot. Useful for testing context docs.

Usage:
    python scripts/provision_rag.py

    Or to also test a sample query:
    python scripts/provision_rag.py --test-query "cat /etc/passwd"
"""

import sys
import os
import argparse

# Add parent dir to path so we can import honeypot modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv

load_dotenv()


def main():
    parser = argparse.ArgumentParser(description="Provision the RAG knowledge base")
    parser.add_argument("--test-query", type=str, default=None,
                        help="Test a retrieval query after provisioning")
    parser.add_argument("--k", type=int, default=6,
                        help="Number of chunks to retrieve (default: 6)")
    args = parser.parse_args()

    print("=" * 60)
    print("  LLM Honeypot - RAG Provisioning Script")
    print("=" * 60)
    print(f"  Provider  : {os.getenv('LLM_PROVIDER', 'ollama')}")
    print(f"  Embed     : {os.getenv('EMBEDDING_MODEL', 'nomic-embed-text')}")
    print(f"  ChromaDB  : {os.getenv('CHROMA_HOST', 'localhost')}:{os.getenv('CHROMA_PORT', '8000')}")
    print(f"  Docs path : {os.getenv('CONTEXT_DOCS_PATH', './context_docs')}")
    print("=" * 60)

    import logging
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s - %(message)s")

    print("\n[*] Initializing RAG service...")
    try:
        from rag.rag_service import RagService
        rag = RagService()
        print("[+] RAG service initialized successfully!")
    except Exception as e:
        print(f"[!] ERROR: {e}")
        sys.exit(1)

    if args.test_query:
        print(f"\n[*] Testing retrieval for query: '{args.test_query}'")
        context = rag.retrieve_context(args.test_query, k=args.k)
        print("\n--- Retrieved Context ---")
        print(context)
        print("--- End Context ---")

        print(f"\n[*] Invoking LLM with query '{args.test_query}'...")
        from middleware.prompt_builder import PromptBuilder
        from middleware.session_state import SessionState

        session = SessionState(
            username="testuser",
            password="test",
            client_ip="127.0.0.1",
            client_port=9999,
        )
        builder = PromptBuilder()
        prompt = builder.build(
            command=args.test_query,
            session=session,
            rag_context=context,
            hostname=os.getenv("HONEYPOT_HOSTNAME", "finance-api-01"),
        )
        response = rag.invoke_llm(prompt)
        print("\n--- LLM Response ---")
        print(response)
        print("--- End Response ---")

    print("\n✅ Provisioning complete.")


if __name__ == "__main__":
    main()
