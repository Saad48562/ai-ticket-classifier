"""RAG service for SOP knowledge base."""
import json
import logging
from pathlib import Path

import boto3
import botocore.exceptions
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import settings
from app.models.ticket import RAGResult, SOPChunk
from app.services.bedrock_service import bedrock_service

logger = logging.getLogger(__name__)


class RAGService:
    def __init__(self):
        self._embedder: SentenceTransformer | None = None
        self._chunks: list[SOPChunk] = []
        self._embeddings: np.ndarray | None = None
        self._loaded = False

    @property
    def embedder(self) -> SentenceTransformer:
        if self._embedder is None:
            logger.info("Loading local embedding model (all-MiniLM-L6-v2)...")
            self._embedder = SentenceTransformer("all-MiniLM-L6-v2")
        return self._embedder

    def load_sops(self, sops_dir: Path | None = None) -> int:
        sops_dir = sops_dir or settings.sops_dir
        if not sops_dir.exists():
            logger.warning(f"SOPs directory not found: {sops_dir}")
            return 0

        self._chunks = []
        md_files = list(sops_dir.glob("*.md"))
        logger.info(f"Loading {len(md_files)} SOP files from {sops_dir}")

        for md_file in md_files:
            content = md_file.read_text(encoding="utf-8")
            chunks = self._chunk_text(content, md_file.name)
            self._chunks.extend(chunks)

        if self._chunks:
            self._generate_embeddings()

        self._loaded = True
        logger.info(f"Loaded {len(self._chunks)} SOP chunks")
        return len(self._chunks)

    def _chunk_text(self, text: str, source_file: str, chunk_size: int = 500, overlap: int = 50) -> list[SOPChunk]:
        words = text.split()
        chunks: list[SOPChunk] = []

        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            if len(chunk_words) < 50:
                continue
            chunk_text = " ".join(chunk_words)
            chunk = SOPChunk(
                content=chunk_text,
                source_file=source_file,
                chunk_index=len(chunks),
                similarity_score=0.0,
            )
            chunks.append(chunk)

        return chunks

    def _generate_embeddings(self) -> None:
        if not self._chunks:
            self._embeddings = np.empty((0, settings.embedding_dim), dtype=np.float32)
            return

        texts = [chunk.content for chunk in self._chunks]

        if bedrock_service.is_available():
            try:
                logger.info("Generating embeddings via Bedrock Titan...")
                embeddings = bedrock_service.get_embeddings(texts)
                if embeddings.shape[0] == len(self._chunks) and embeddings.shape[1] == settings.embedding_dim:
                    self._embeddings = embeddings
                    logger.info(f"Generated {len(embeddings)} embeddings via Bedrock")
                    return
            except (boto3.exceptions.Boto3Error, botocore.exceptions.BotoCoreError, json.JSONDecodeError, KeyError, ConnectionError) as e:
                logger.warning(f"Bedrock embeddings failed, falling back to local model: {e}")

        logger.info("Generating embeddings via local model...")
        self._embeddings = self.embedder.encode(texts, convert_to_numpy=True, show_progress_bar=True)
        logger.info(f"Generated {len(self._embeddings)} embeddings locally")

    def retrieve(self, query: str, top_k: int | None = None, threshold: float | None = None) -> RAGResult:
        if not self._loaded or len(self._chunks) == 0:
            logger.warning("No SOPs loaded, returning empty result")
            return RAGResult(relevant_chunks=[], summary="No SOP knowledge base available.", sources=[])

        top_k = top_k or settings.top_k_results
        threshold = threshold or settings.similarity_threshold

        query_embedding = self._get_query_embedding(query)
        similarities = cosine_similarity(query_embedding.reshape(1, -1), self._embeddings)[0]

        top_indices = np.argsort(similarities)[::-1][:top_k]
        filtered_indices = [i for i in top_indices if similarities[i] >= threshold]

        if not filtered_indices:
            logger.info(f"No chunks above threshold {threshold}")
            return RAGResult(
                relevant_chunks=[],
                summary="No relevant SOP steps found for this issue.",
                sources=[],
            )

        relevant_chunks = []
        sources = set()

        for idx in filtered_indices:
            chunk = self._chunks[idx]
            chunk.similarity_score = float(similarities[idx])
            relevant_chunks.append(chunk)
            sources.add(chunk.source_file)

        summary = self._synthesize_summary(query, relevant_chunks)

        return RAGResult(
            relevant_chunks=relevant_chunks,
            summary=summary,
            sources=sorted(sources),
        )

    def _get_query_embedding(self, query: str) -> np.ndarray:
        if bedrock_service.is_available():
            try:
                return bedrock_service.get_embeddings([query])[0]
            except (boto3.exceptions.Boto3Error, botocore.exceptions.BotoCoreError, json.JSONDecodeError, KeyError, ConnectionError) as e:
                logger.warning(f"Bedrock query embedding failed, using local: {e}")

        return self.embedder.encode([query], convert_to_numpy=True)[0]

    def _synthesize_summary(self, query: str, chunks: list[SOPChunk]) -> str:
        if not chunks:
            return "No relevant SOP steps found."

        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            context_parts.append(f"[Source: {chunk.source_file}]\n{chunk.content}")

        context = "\n\n---\n\n".join(context_parts)

        if bedrock_service.is_available():
            try:
                prompt = self._build_synthesis_prompt(query, context)
                response = bedrock_service.client.invoke_model(
                    modelId=settings.bedrock_model_id,
                    body=json.dumps({
                        "anthropic_version": "bedrock-2023-05-31",
                        "max_tokens": 800,
                        "temperature": 0.2,
                        "messages": [{"role": "user", "content": prompt}],
                    }),
                    contentType="application/json",
                    accept="application/json",
                )
                result = json.loads(response["body"].read())
                return result["content"][0]["text"].strip()
            except (boto3.exceptions.Boto3Error, botocore.exceptions.BotoCoreError, json.JSONDecodeError, KeyError, ConnectionError) as e:
                logger.warning(f"Bedrock synthesis failed, using simple concatenation: {e}")

        return "\n\n".join([f"**From {c.source_file}:**\n{c.content[:300]}..." for c in chunks[:3]])

    def _build_synthesis_prompt(self, query: str, context: str) -> str:
        return f"""You are an IT support expert. Given a user's issue and relevant SOP excerpts, synthesize clear, actionable troubleshooting steps.

User Issue: {query}

Relevant SOP Excerpts:
{context}

Provide a concise, numbered list of troubleshooting steps an L1/L2 support agent should follow. Be specific and practical. If the SOPs don't fully address the issue, note what additional information would be needed."""


rag_service = RAGService()