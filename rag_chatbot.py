"""Module 7: PDF RAG chatbot using FAISS + sentence-transformers."""

import re
from dataclasses import dataclass, field

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from src.config import CHUNK_OVERLAP, CHUNK_SIZE, EMBEDDING_DIM, EMBEDDING_MODEL, TOP_K_CHUNKS
from src.gemini_service import generate

RAG_ANSWER_PROMPT = """Answer only using the context below. If the answer is not in the context, say "I cannot find that in your uploaded materials."

Context:
{context}

Question:
{question}

Give a clear, concise answer. Cite which part of the context you used when helpful."""


@dataclass
class KnowledgeBase:
    chunks: list[str] = field(default_factory=list)
    index: faiss.IndexFlatL2 | None = None
    model: SentenceTransformer | None = None
    source_name: str = ""

    def _get_model(self) -> SentenceTransformer:
        if self.model is None:
            self.model = SentenceTransformer(EMBEDDING_MODEL)
        return self.model

    def _chunk_text(self, text: str) -> list[str]:
        text = re.sub(r"\s+", " ", text).strip()
        if not text:
            return []
        chunks = []
        start = 0
        while start < len(text):
            end = start + CHUNK_SIZE
            chunks.append(text[start:end])
            start = end - CHUNK_OVERLAP
        return chunks

    def build_from_text(self, text: str, source_name: str = "document") -> int:
        self.chunks = self._chunk_text(text)
        self.source_name = source_name
        if not self.chunks:
            self.index = None
            return 0

        model = self._get_model()
        embeddings = model.encode(self.chunks, show_progress_bar=False)
        embeddings = np.array(embeddings, dtype=np.float32)
        if embeddings.shape[1] != EMBEDDING_DIM:
            raise ValueError(f"Expected embedding dim {EMBEDDING_DIM}, got {embeddings.shape[1]}")

        self.index = faiss.IndexFlatL2(EMBEDDING_DIM)
        self.index.add(embeddings)
        return len(self.chunks)

    def is_ready(self) -> bool:
        return self.index is not None and len(self.chunks) > 0

    def retrieve(self, query: str, k: int = TOP_K_CHUNKS) -> list[str]:
        if not self.is_ready():
            return []
        model = self._get_model()
        query_vec = model.encode([query], show_progress_bar=False).astype(np.float32)
        k = min(k, len(self.chunks))
        _, indices = self.index.search(query_vec, k)
        return [self.chunks[i] for i in indices[0] if i >= 0]

    def ask(self, question: str) -> tuple[str, list[str]]:
        retrieved = self.retrieve(question)
        if not retrieved:
            return (
                "No knowledge base loaded. Upload study material PDFs first.",
                [],
            )
        context = "\n\n---\n\n".join(retrieved)
        answer = generate(RAG_ANSWER_PROMPT.format(context=context[:8000], question=question))
        return answer, retrieved
