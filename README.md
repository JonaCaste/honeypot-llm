# 🍯 LLM Honeypot — SSH Honey Trap con RAG + LLM

> Honeypot de Alta Interacción Dinámico basado en LangChain, ChromaDB y Ollama.  
> Simula un servidor Linux Ubuntu 22.04 completo vía SSH, respondiendo con IA.

---

## Arquitectura

```
PuTTY / SSH Client
       │  SSH-2.0 (port 2222)
       ▼
┌─────────────────────────────────────────┐
│  SSH Server (Paramiko)                  │
│  • Acepta cualquier credencial          │
│  • Spoofea: OpenSSH_8.9p1 Ubuntu        │
│  • Multi-sesión concurrente             │
└────────────────┬────────────────────────┘
                 │ comando raw
                 ▼
┌─────────────────────────────────────────┐
│  Middleware / Orchestrator              │
│  • SessionState (cwd, history, env)     │
│  • Manejo nativo: cd, export, exit      │
│  • PromptBuilder (anti-injection)       │
└──────┬───────────────────┬─────────────┘
       │ query semántico    │ prompt completo
       ▼                    ▼
┌────────────┐    ┌──────────────────────┐
│  ChromaDB  │    │  Ollama LLM          │
│  (RAG)     │    │  (llama3.2 / mistral)│
│  8 docs MD │    │  temp=0.15, top_p=.9 │
└────────────┘    └──────────────────────┘
       │
       ▼
┌─────────────────┐
│  Audit Logger   │
│  JSONL diario   │
│  (async thread) │
└─────────────────┘
```

---

## Requisitos

- **Docker** + **Docker Compose** (recomendado)
- **Python 3.11+** (para ejecución local / dev)
- **PuTTY** u otro cliente SSH

> Para GPU: NVIDIA GPU + NVIDIA Container Toolkit (opcional, mejora velocidad de Ollama)

---

## 🐳 Opción A — Docker Compose (Recomendado)

### 1. Configurar entorno

```bash
cd honeypot/
cp .env.example .env
# Editar .env si se desea cambiar el modelo o puerto
```

### 2. Levantar todos los servicios

```bash
docker compose up --build
```

El startup hace automáticamente:
1. Espera que ChromaDB y Ollama estén listos
2. Descarga `llama3.2` y `nomic-embed-text` vía Ollama
3. Provisiona los 8 documentos RAG en ChromaDB
4. Inicia el servidor SSH en el puerto **2222**

### 3. Conectar con PuTTY

```
Host: localhost (o IP del servidor)
Port: 2222
Connection type: SSH
```

Acepta **cualquier usuario/contraseña**. Ejemplos:
- `ubuntu` / `ubuntu123`
- `root` / `toor`
- `admin` / `admin`

### 4. Ver logs en tiempo real

```bash
# Logs del honeypot
docker compose logs -f honeypot

# Logs de auditoría (JSONL)
cat logs/honeypot_$(date +%Y-%m-%d).jsonl | python -m json.tool
```

### 5. Detener

```bash
docker compose down
```

---

## 🐍 Opción B — Entorno Virtual Python (Local Dev)

> Requiere Ollama y ChromaDB instalados/corriendo localmente.

### 1. Crear entorno virtual

```bash
cd honeypot/
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar entorno

```bash
cp .env.example .env
```

Editar `.env` y ajustar:
```env
OLLAMA_BASE_URL=http://localhost:11434   # Ollama local
CHROMA_HOST=localhost                    # ChromaDB local
```

### 4. Pre-requisitos locales

```bash
# Instalar Ollama (https://ollama.com)
ollama pull llama3.2
ollama pull nomic-embed-text

# ChromaDB (en otro terminal)
pip install chromadb
chroma run --path ./chroma_data --port 8000
```

### 5. Generar clave SSH

```bash
python scripts/generate_keys.py
```

### 6. Verificar RAG (opcional)

```bash
python scripts/provision_rag.py --test-query "cat /etc/passwd"
```

### 7. Iniciar honeypot

```bash
python main.py
```

### 8. Conectar con PuTTY

```
Host: localhost
Port: 2222
```

---

## 📁 Estructura del Proyecto

```
honeypot/
├── docker-compose.yml          # Orquestación: honeypot + ollama + chromadb
├── Dockerfile                  # Imagen Python del honeypot
├── entrypoint.sh               # Startup: espera Ollama, descarga modelos
├── requirements.txt            # Dependencias Python
├── .env.example                # Plantilla de configuración
├── main.py                     # Entry point principal
│
├── ssh_server/
│   ├── server.py               # Servidor SSH Paramiko (multi-thread)
│   └── session_handler.py      # Loop I/O, MOTD, terminal emulation
│
├── middleware/
│   ├── orchestrator.py         # Pipeline RAG+LLM, manejo de cd/export
│   ├── prompt_builder.py       # Prompt anti-injection estructurado
│   └── session_state.py        # CWD, historial, env por sesión
│
├── rag/
│   └── rag_service.py          # Singleton LangChain: ChromaDB + Ollama
│
├── logger/
│   └── audit_logger.py         # Logger async JSONL (hilo separado)
│
├── context_docs/               # Documentos RAG (base de conocimiento)
│   ├── 01_server_profile.md    # Hardware, OS, uptime
│   ├── 02_filesystem_structure.md  # Directorios y archivos
│   ├── 03_common_commands.md   # Outputs esperados (ps, id, date...)
│   ├── 04_user_accounts.md     # /etc/passwd, /etc/group, .ssh/
│   ├── 05_network_config.md    # IPs, puertos, rutas, UFW
│   ├── 06_running_services.md  # systemctl, crontab, docker ps
│   ├── 07_sensitive_data.md    # Credenciales ficticias (lure)
│   └── 08_configuration_files.md  # nginx, postgres, redis, sshd
│
├── scripts/
│   ├── provision_rag.py        # Prueba/reverifica el RAG
│   └── generate_keys.py        # Pre-genera claves SSH
│
├── logs/                       # Logs JSONL (generados en runtime)
└── ssh_keys/                   # Clave RSA host (generada automáticamente)
```

---

## ⚙️ Parámetros de Configuración

| Variable | Default | Descripción |
|----------|---------|-------------|
| `LLM_PROVIDER` | `ollama` | `ollama` \| `gemini` \| `openai` |
| `LLM_MODEL` | `llama3.2` | Modelo LLM a usar |
| `LLM_TEMPERATURE` | `0.15` | Baja = más determinista (recomendado para shell) |
| `LLM_TOP_P` | `0.90` | Nucleus sampling |
| `LLM_NUM_CTX` | `4096` | Ventana de contexto en tokens |
| `EMBEDDING_MODEL` | `nomic-embed-text` | Modelo de embeddings |
| `SSH_PORT` | `2222` | Puerto SSH expuesto |
| `HONEYPOT_HOSTNAME` | `finance-api-01` | Hostname del servidor falso |
| `MAX_HISTORY_COMMANDS` | `15` | Comandos del atacante incluidos en el prompt |
| `RAG_RETRIEVAL_K` | `6` | Chunks recuperados del vector store |

---

## 📊 Formato de Logs (JSONL)

Cada línea en `logs/honeypot_YYYY-MM-DD.jsonl` es un evento JSON:

```json
{"timestamp":"2024-01-15T14:18:19Z","event":"auth_attempt","client_ip":"185.220.101.45","client_port":42981,"username":"root","password":"toor"}
{"timestamp":"2024-01-15T14:18:20Z","event":"session_start","session_id":"a3f8b2c1","client_ip":"185.220.101.45","username":"root"}
{"timestamp":"2024-01-15T14:18:35Z","event":"command","session_id":"a3f8b2c1","username":"root","cwd":"/root","command":"cat /etc/passwd","response":"root:x:0:0...","latency_ms":1243.5}
{"timestamp":"2024-01-15T14:19:02Z","event":"session_end","session_id":"a3f8b2c1","duration_s":42.1,"command_count":8,"commands":["whoami","id","cat /etc/passwd",...]}
```

---

## 🔧 Agregar Modelos LLM Alternativos

### Usar Gemini (Google)
```env
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.0-flash
GEMINI_API_KEY=tu_api_key_aqui
```

### Usar OpenAI
```env
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
OPENAI_API_KEY=tu_api_key_aqui
```

### Usar Mistral (local con Ollama)
```env
LLM_PROVIDER=ollama
LLM_MODEL=mistral
```

---

## ⚠️ Advertencias de Seguridad

1. **NO exponer al internet** el puerto 2222 en producción sin un firewall adecuado.
2. Los logs capturan credenciales reales — tratar como datos sensibles.
3. Las credenciales en `context_docs/07_sensitive_data.md` son **completamente ficticias**.
4. Usar en un entorno aislado (VLAN, red de laboratorio).
