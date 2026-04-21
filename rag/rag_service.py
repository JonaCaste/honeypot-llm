"""
RAG Service - LangChain + ChromaDB / InMemory
==============================================
Singleton service implementing the Retrieval-Augmented Generation pipeline.

Architecture:
  context_docs/*.md  →  TextLoader  →  RecursiveCharacterTextSplitter
                     →  OllamaEmbeddings  →  VectorStore (chroma | memory)
                     →  similarity_search(k=6)  →  LLM prompt context

LLM providers   : ollama | gemini | openai   (VECTOR_STORE env)
Vector store    : chroma (persistent) | memory (in-process, no Docker needed)
"""

import os
import logging
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_core.messages import HumanMessage

log = logging.getLogger("honeypot.rag")


class RagService:
    """
    Singleton RAG service. Initialized once at startup and reused
    across all concurrent SSH sessions.
    """

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    @classmethod
    def get_instance(cls) -> "RagService":
        if cls._instance is None or not cls._instance._initialized:
            raise RuntimeError("RagService has not been initialized yet.")
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._setup()

    # ─── Initialization ────────────────────────────────────────────

    def _setup(self):
        provider = os.getenv("LLM_PROVIDER", "ollama")
        model = os.getenv("LLM_MODEL", "llama3.2")
        embed = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
        temperature = float(os.getenv("LLM_TEMPERATURE", "0.15"))
        top_p = float(os.getenv("LLM_TOP_P", "0.90"))
        num_ctx = int(os.getenv("LLM_NUM_CTX", "4096"))

        log.info(f"RAG setup — provider={provider}, model={model}, embed={embed}")
        log.info(f"LLM params — temperature={temperature}, top_p={top_p}, ctx={num_ctx}")

        self._llm = self._init_llm(provider, model, temperature, top_p, num_ctx)
        self._embeddings = self._init_embeddings(provider, embed)
        self._vector_store = self._init_vector_store()

        docs_path = os.getenv("CONTEXT_DOCS_PATH", "./context_docs")
        self._provision(docs_path)

    # ─── LLM Init ──────────────────────────────────────────────────

    def _init_llm(self, provider: str, model: str, temperature: float, top_p: float, num_ctx: int):
        if provider == "ollama":
            from langchain_ollama import ChatOllama
            base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            return ChatOllama(
                model=model,
                base_url=base_url,
                temperature=temperature,
                top_p=top_p,
                num_ctx=num_ctx,
            )

        elif provider == "gemini":
            from langchain_google_genai import ChatGoogleGenerativeAI
            resolved_model = model if "gemini" in model else "gemini-2.0-flash"
            return ChatGoogleGenerativeAI(
                model=resolved_model,
                google_api_key=os.getenv("GEMINI_API_KEY"),
                temperature=temperature,
                top_p=top_p,
                max_output_tokens=1024,
            )

        elif provider == "openai":
            from langchain_openai import ChatOpenAI
            resolved_model = model if "gpt" in model else "gpt-4o-mini"
            return ChatOpenAI(
                model=resolved_model,
                api_key=os.getenv("OPENAI_API_KEY"),
                temperature=temperature,
                top_p=top_p,
                max_tokens=1024,
            )

        else:
            raise ValueError(f"Unknown LLM provider: '{provider}'. Use: ollama | gemini | openai")

    # ─── Embeddings Init ───────────────────────────────────────────

    def _init_embeddings(self, provider: str, embed_model: str):
        """
        Always prefer local Ollama embeddings for cost and latency.
        Falls back to Google embeddings if Ollama is unavailable and
        provider is 'gemini'.
        """
        ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

        try:
            from langchain_ollama import OllamaEmbeddings
            emb = OllamaEmbeddings(model=embed_model, base_url=ollama_url)
            # Quick connectivity test
            emb.embed_query("test")
            log.info(f"Using Ollama embeddings: {embed_model}")
            return emb
        except Exception as e:
            log.warning(f"Ollama embeddings unavailable ({e}), trying fallback...")

        if provider == "gemini":
            from langchain_google_genai import GoogleGenerativeAIEmbeddings
            log.info("Using Google Generative AI embeddings as fallback.")
            return GoogleGenerativeAIEmbeddings(
                model="models/embedding-001",
                google_api_key=os.getenv("GEMINI_API_KEY"),
            )

        if provider == "openai":
            from langchain_openai import OpenAIEmbeddings
            log.info("Using OpenAI embeddings as fallback.")
            return OpenAIEmbeddings(api_key=os.getenv("OPENAI_API_KEY"))

        raise RuntimeError("No embedding model available. Check Ollama service.")

    # ─── Vector Store Init ─────────────────────────────────────────

    def _init_vector_store(self):
        """
        Selects vector store backend via VECTOR_STORE env variable:

          VECTOR_STORE=memory  → InMemoryVectorStore (LangChain built-in)
                                  No external service needed. Ideal for dev/testing.
                                  Data is lost on restart.

          VECTOR_STORE=chroma  → ChromaDB (persistent, requires Docker service)
                                  Data survives restarts. Ideal for production.
        """
        backend = os.getenv("VECTOR_STORE", "chroma").lower()

        # ── Option A: InMemoryVectorStore (no external service needed) ──
        if backend == "memory":
            from langchain_core.vectorstores import InMemoryVectorStore
            log.info("Using InMemoryVectorStore (VECTOR_STORE=memory). Data will not persist.")
            return InMemoryVectorStore(self._embeddings)

        # ── Option B: ChromaDB (persistent, requires service running) ──
        chroma_host = os.getenv("CHROMA_HOST", "localhost")
        chroma_port = int(os.getenv("CHROMA_PORT", "8000"))
        collection = os.getenv("CHROMA_COLLECTION", "honeypot_context")

        try:
            import chromadb
            from langchain_chroma import Chroma

            client = chromadb.HttpClient(host=chroma_host, port=chroma_port)
            client.heartbeat()  # Verify connection is alive
            log.info(f"Connected to ChromaDB at {chroma_host}:{chroma_port}, collection='{collection}'")

            return Chroma(
                client=client,
                collection_name=collection,
                embedding_function=self._embeddings,
            )
        except Exception as e:
            log.warning(
                f"ChromaDB not reachable ({e}). "
                f"Auto-falling back to InMemoryVectorStore. "
                f"Set VECTOR_STORE=memory in .env to skip this attempt."
            )
            from langchain_core.vectorstores import InMemoryVectorStore
            return InMemoryVectorStore(self._embeddings)

    # ─── Document Provisioning ─────────────────────────────────────

    def _provision(self, docs_path: str):
        """
        Load all .md files from context_docs/, split into chunks,
        embed, and store in the vector store. This is the RAG
        provisioning step (CRISP-DM: Data Preparation phase).
        """
        path = Path(docs_path)
        if not path.exists():
            log.warning(f"Context docs path does not exist: {docs_path}")
            return

        log.info(f"Provisioning RAG from: {docs_path}")

        # Load all markdown files
        loader = DirectoryLoader(
            str(path),
            glob="**/*.md",
            loader_cls=TextLoader,
            loader_kwargs={"encoding": "utf-8"},
            show_progress=False,
        )
        docs = loader.load()

        if not docs:
            log.warning("No .md documents found in context_docs/. RAG context will be empty.")
            return

        log.info(f"Loaded {len(docs)} documents. Splitting into chunks...")

        # Split with overlap to preserve context across chunk boundaries
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=800,
            chunk_overlap=150,
            separators=["\n## ", "\n### ", "\n#### ", "\n\n", "\n", " ", ""],
            length_function=len,
        )
        chunks = splitter.split_documents(docs)
        log.info(f"Created {len(chunks)} chunks. Embedding and indexing...")

        # Add to vector store (ChromaDB or in-memory)
        self._vector_store.add_documents(chunks)
        log.info(f"✅ Provisioned {len(chunks)} chunks from {len(docs)} documents into vector store.")

    # ─── Public API ────────────────────────────────────────────────

    def retrieve_context(self, query: str, k: int = 6) -> str:
        """
        Semantic search: retrieve top-k most relevant chunks for the
        attacker's command. Returns formatted context string.
        """
        try:
            docs = self._vector_store.similarity_search(query, k=k)
            if not docs:
                return "(No specific server documentation found for this query)"

            parts = []
            for doc in docs:
                source = Path(doc.metadata.get("source", "unknown")).name
                parts.append(f"[{source}]\n{doc.page_content}")

            return "\n\n---\n\n".join(parts)

        except Exception as e:
            log.error(f"RAG retrieval error: {e}")
            return "(Context retrieval temporarily unavailable)"

    def invoke_llm(self, prompt: str) -> str:
        """
        Invokes the configured LLM with the fully built prompt.
        Returns the raw LLM response content string.
        """
        try:
            messages = [HumanMessage(content=prompt)]
            response = self._llm.invoke(messages)
            return response.content
        except Exception as e:
            log.error(f"LLM invocation failed: {e}", exc_info=True)
            raise
