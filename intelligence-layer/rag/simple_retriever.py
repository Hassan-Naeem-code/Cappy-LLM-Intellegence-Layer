"""
Simple retrieval system with Qdrant integration
"""

import asyncio
from dataclasses import dataclass
from typing import Any, Dict, List

import torch
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, Filter, PointStruct, VectorParams


@dataclass
class Document:
    """Document container"""

    content: str
    score: float
    metadata: Dict[str, Any]


class SimpleRetriever:
    """
    Simple retrieval system using Qdrant vector database.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize retriever.

        Args:
            config: Configuration dictionary
        """
        self.config = config
        qdrant_config = config["databases"]["qdrant"]

        # Initialize Qdrant client
        self.client = QdrantClient(
            host=qdrant_config["host"], port=qdrant_config["port"]
        )

        self.collection_name = qdrant_config["collection_name"]
        self.embedding_dim = config["models"]["embedding"]["dimension"]

        # Create collection if it doesn't exist
        self._ensure_collection()

        print(f"✅ Retriever initialized (collection: {self.collection_name})")

    def _ensure_collection(self):
        """Create collection if it doesn't exist"""
        try:
            collections = self.client.get_collections().collections
            collection_names = [c.name for c in collections]

            if self.collection_name not in collection_names:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.embedding_dim, distance=Distance.COSINE
                    ),
                )
                print(f"✅ Created collection: {self.collection_name}")
            else:
                print(f"✅ Collection '{self.collection_name}' already exists")
        except Exception as e:
            print(f"⚠️ Collection check error: {e}")
            print(
                "💡 Note: System will work without vector search if Qdrant is unavailable"
            )
            print(
                "💡 To enable vector search, start Qdrant: docker run -p 6333:6333 qdrant/qdrant"
            )

    async def retrieve(
        self, query_embedding: torch.Tensor, top_k: int = 10
    ) -> List[Document]:
        """
        Retrieve relevant documents.

        Args:
            query_embedding: Query embedding tensor
            top_k: Number of results to return

        Returns:
            List of retrieved documents
        """
        try:
            # Ensure query_embedding is a tensor
            if isinstance(query_embedding, str):
                print(f"❌ Invalid query_embedding type: {type(query_embedding)}")
                return []

            # Convert tensor to list
            if hasattr(query_embedding, "cpu"):
                query_vector = query_embedding.cpu().numpy().tolist()
            else:
                # Fallback if it's already a numpy array or list
                query_vector = (
                    query_embedding.tolist()
                    if hasattr(query_embedding, "tolist")
                    else query_embedding
                )

            # Search in Qdrant
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(
                None,
                lambda: self.client.search(
                    collection_name=self.collection_name,
                    query_vector=query_vector,
                    limit=top_k,
                ),
            )

            # Convert to Document objects
            documents = []
            for result in results:
                doc = Document(
                    content=result.payload.get("content", ""),
                    score=result.score,
                    metadata=result.payload,
                )
                documents.append(doc)

            return documents

        except ConnectionError as e:
            print(f"❌ Qdrant connection failed: {e}")
            print("💡 Tip: Start Qdrant with: docker run -p 6333:6333 qdrant/qdrant")
            return []
        except Exception as e:
            print(f"❌ Retrieval error: {e}")
            print(f"❌ Error type: {type(e)}")
            return []

    async def index_documents(
        self,
        documents: List[str],
        embeddings: torch.Tensor,
        metadata: List[Dict[str, Any]] = None,
    ):
        """
        Index documents for retrieval.

        Args:
            documents: List of document texts
            embeddings: Document embeddings
            metadata: Optional metadata for each document
        """
        try:
            points = []
            for idx, (doc, emb) in enumerate(zip(documents, embeddings)):
                point = PointStruct(
                    id=idx,
                    vector=emb.cpu().numpy().tolist(),
                    payload={
                        "content": doc,
                        "index": idx,
                        **(metadata[idx] if metadata else {}),
                    },
                )
                points.append(point)

            # Upload to Qdrant
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: self.client.upsert(
                    collection_name=self.collection_name, points=points
                ),
            )

            print(f"✅ Indexed {len(documents)} documents")

        except Exception as e:
            print(f"❌ Indexing error: {e}")

    async def get_collection_info(self) -> Dict[str, Any]:
        """Get information about the collection"""
        try:
            loop = asyncio.get_event_loop()
            info = await loop.run_in_executor(
                None, lambda: self.client.get_collection(self.collection_name)
            )

            return {
                "name": info.name,
                "vectors_count": info.vectors_count,
                "points_count": info.points_count,
                "status": info.status,
            }
        except Exception as e:
            print(f"❌ Collection info error: {e}")
            return {}
