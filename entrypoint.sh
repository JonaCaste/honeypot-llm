#!/bin/bash
set -e

echo "════════════════════════════════════════"
echo "  LLM Honeypot - Starting Up"
echo "  Provider: ${LLM_PROVIDER:-ollama}"
echo "  Model:    ${LLM_MODEL:-llama3.2}"
echo "════════════════════════════════════════"

# ── Wait for Ollama (only when using local LLM) ──
if [ "${LLM_PROVIDER:-ollama}" = "ollama" ]; then
    echo "[*] Waiting for Ollama to be available..."
    MAX_RETRIES=40
    RETRY=0
    until curl -sf "http://ollama:11434/api/tags" > /dev/null 2>&1; do
        RETRY=$((RETRY+1))
        if [ $RETRY -ge $MAX_RETRIES ]; then
            echo "[!] ERROR: Ollama not available after ${MAX_RETRIES} retries. Exiting."
            exit 1
        fi
        echo "    Waiting... ($RETRY/$MAX_RETRIES)"
        sleep 5
    done
    echo "[+] Ollama is ready."

    # Pull LLM model
    MODEL="${LLM_MODEL:-llama3.2}"
    echo "[*] Pulling LLM model: $MODEL ..."
    curl -sf "http://ollama:11434/api/pull" \
        -H "Content-Type: application/json" \
        -d "{\"name\":\"$MODEL\",\"stream\":false}" \
        > /dev/null || echo "[!] Warning: Could not pull $MODEL (may already exist)"
    echo "[+] LLM model ready."

    # Pull embedding model
    EMBED="${EMBEDDING_MODEL:-nomic-embed-text}"
    echo "[*] Pulling embedding model: $EMBED ..."
    curl -sf "http://ollama:11434/api/pull" \
        -H "Content-Type: application/json" \
        -d "{\"name\":\"$EMBED\",\"stream\":false}" \
        > /dev/null || echo "[!] Warning: Could not pull $EMBED (may already exist)"
    echo "[+] Embedding model ready."
fi

echo "[*] Launching SSH Honeypot on port 2222..."
exec python main.py
