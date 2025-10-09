"""
High-performance embedding engine for semantic understanding
"""

import torch
from sentence_transformers import SentenceTransformer
from typing import Union, List, Optional
import asyncio
from functools import lru_cache


class EmbeddingEngine:
    """
    Optimized embedding generation using sentence-transformers.
    Supports batching, caching, and async operations.
    """

    def __init__(self, model_name: str, device: str = "cuda"):
        """
        Initialize embedding engine.

        Args:
            model_name: HuggingFace model identifier
            device: Device to run on ('cuda' or 'cpu')
        """
        self.model_name = model_name
        self.device = device if torch.cuda.is_available() else "cpu"

        print(f"🔄 Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name, device=self.device)
        self.embedding_dim = self.model.get_sentence_embedding_dimension()

        print(f"✅ Embedding model loaded (dim={self.embedding_dim}, device={self.device})")

    async def encode(
        self,
        texts: Union[str, List[str]],
        batch_size: int = 32,
        normalize: bool = True,
        show_progress: bool = False
    ) -> torch.Tensor:
        """
        Encode text(s) into embeddings asynchronously.

        Args:
            texts: Single text or list of texts
            batch_size: Batch size for encoding
            normalize: Whether to L2 normalize embeddings
            show_progress: Show progress bar

        Returns:
            Tensor of embeddings
        """
        try:
            # Run in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            embeddings = await loop.run_in_executor(
                None,
                lambda: self.model.encode(
                    texts,
                    batch_size=batch_size,
                    normalize_embeddings=normalize,
                    convert_to_tensor=True,
                    device=self.device,
                    show_progress_bar=show_progress
                )
            )

            # Validate the result is actually a tensor
            if not isinstance(embeddings, torch.Tensor):
                print(f"❌ encode() returned {type(embeddings)} instead of tensor")
                raise ValueError(f"Expected torch.Tensor, got {type(embeddings)}")

            return embeddings
            
        except Exception as e:
            print(f"❌ Embedding encoding failed: {e}")
            raise

    async def encode_queries(
        self,
        queries: Union[str, List[str]],
        normalize: bool = True
    ) -> torch.Tensor:
        """
        Encode queries with query-specific prefix.

        Args:
            queries: Query string(s)
            normalize: Whether to normalize

        Returns:
            Query embeddings
        """
        if isinstance(queries, str):
            queries = [queries]

        # Add query prefix for better retrieval
        prefixed = [f"query: {q}" for q in queries]
        return await self.encode(prefixed, normalize=normalize)

    async def encode_documents(
        self,
        documents: Union[str, List[str]],
        normalize: bool = True
    ) -> torch.Tensor:
        """
        Encode documents with document-specific prefix.

        Args:
            documents: Document string(s)
            normalize: Whether to normalize

        Returns:
            Document embeddings
        """
        if isinstance(documents, str):
            documents = [documents]

        # Add document prefix
        prefixed = [f"passage: {doc}" for doc in documents]
        return await self.encode(prefixed, normalize=normalize)

    @staticmethod
    def cosine_similarity(
        emb1: torch.Tensor,
        emb2: torch.Tensor
    ) -> torch.Tensor:
        """
        Compute cosine similarity between embeddings.

        Args:
            emb1: First embedding(s)
            emb2: Second embedding(s)

        Returns:
            Similarity scores
        """
        return torch.cosine_similarity(emb1, emb2, dim=-1)

    def get_dimension(self) -> int:
        """Get embedding dimension"""
        return self.embedding_dim
