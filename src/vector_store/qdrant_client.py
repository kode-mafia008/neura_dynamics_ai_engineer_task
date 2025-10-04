"""Qdrant vector store client."""

import logging
from typing import List, Dict, Any, Optional, Tuple
import os

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue
)
from langchain.docstore.document import Document


logger = logging.getLogger(__name__)


class QdrantVectorStore:
    """Manages Qdrant vector database operations."""
    
    def __init__(
        self,
        collection_name: str = "documents",
        dimension: int = 1536,
        use_memory: bool = True,
        host: str = "localhost",
        port: int = 6333,
        distance_metric: str = "cosine"
    ):
        """
        Initialize Qdrant vector store.
        
        Args:
            collection_name: Name of the collection
            dimension: Dimension of embedding vectors
            use_memory: Use in-memory storage (True) or connect to server (False)
            host: Qdrant server host
            port: Qdrant server port
            distance_metric: Distance metric (cosine, euclidean, dot)
        """
        self.collection_name = collection_name
        self.dimension = dimension
        self.use_memory = use_memory
        
        # Initialize client
        if use_memory:
            self.client = QdrantClient(":memory:")
            logger.info("Initialized Qdrant client with in-memory storage")
        else:
            self.client = QdrantClient(host=host, port=port)
            logger.info(f"Initialized Qdrant client connected to {host}:{port}")
        
        # Set distance metric
        distance_map = {
            "cosine": Distance.COSINE,
            "euclidean": Distance.EUCLID,
            "dot": Distance.DOT
        }
        self.distance = distance_map.get(distance_metric.lower(), Distance.COSINE)
        
        # Initialize collection
        self._initialize_collection()
    
    def _initialize_collection(self):
        """Create collection if it doesn't exist."""
        try:
            # Check if collection exists
            collections = self.client.get_collections().collections
            collection_names = [col.name for col in collections]
            
            if self.collection_name not in collection_names:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.dimension,
                        distance=self.distance
                    )
                )
                logger.info(f"Created collection '{self.collection_name}'")
            else:
                logger.info(f"Collection '{self.collection_name}' already exists")
                
        except Exception as e:
            logger.error(f"Failed to initialize collection: {e}")
            raise
    
    def add_documents(
        self,
        documents: List[Document],
        embeddings: List[List[float]],
        batch_size: int = 100
    ) -> int:
        """
        Add documents with embeddings to the vector store.
        
        Args:
            documents: List of Document objects
            embeddings: List of embedding vectors
            batch_size: Batch size for uploads
            
        Returns:
            Number of documents added
        """
        if len(documents) != len(embeddings):
            raise ValueError("Number of documents must match number of embeddings")
        
        if not documents:
            logger.warning("No documents to add")
            return 0
        
        try:
            # Get current max ID
            collection_info = self.client.get_collection(self.collection_name)
            start_id = collection_info.points_count
            
            # Create points in batches
            total_added = 0
            
            for i in range(0, len(documents), batch_size):
                batch_docs = documents[i:i + batch_size]
                batch_embeddings = embeddings[i:i + batch_size]
                
                points = []
                for idx, (doc, embedding) in enumerate(zip(batch_docs, batch_embeddings)):
                    point_id = start_id + total_added + idx
                    
                    # Prepare payload with metadata
                    payload = {
                        "text": doc.page_content,
                        "source": doc.metadata.get("source", "unknown"),
                        "page": doc.metadata.get("page", 0),
                        "chunk_index": doc.metadata.get("chunk_index", 0),
                        "doc_id": doc.metadata.get("doc_id", f"doc_{point_id}")
                    }
                    
                    # Add any additional metadata
                    for key, value in doc.metadata.items():
                        if key not in payload:
                            payload[key] = value
                    
                    points.append(
                        PointStruct(
                            id=point_id,
                            vector=embedding,
                            payload=payload
                        )
                    )
                
                # Upload batch
                self.client.upsert(
                    collection_name=self.collection_name,
                    points=points
                )
                
                total_added += len(points)
                logger.debug(f"Added batch {i // batch_size + 1}: {len(points)} documents")
            
            logger.info(f"Successfully added {total_added} documents to '{self.collection_name}'")
            return total_added
            
        except Exception as e:
            logger.error(f"Failed to add documents: {e}")
            raise
    
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        score_threshold: Optional[float] = None,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Tuple[Document, float]]:
        """
        Search for similar documents.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            score_threshold: Minimum score threshold
            filter_dict: Optional metadata filters
            
        Returns:
            List of (Document, score) tuples
        """
        try:
            # Build filter if provided
            query_filter = None
            if filter_dict:
                conditions = []
                for key, value in filter_dict.items():
                    conditions.append(
                        FieldCondition(
                            key=key,
                            match=MatchValue(value=value)
                        )
                    )
                query_filter = Filter(must=conditions)
            
            # Perform search
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=top_k,
                query_filter=query_filter,
                score_threshold=score_threshold
            )
            
            # Convert to Document objects
            documents_with_scores = []
            for result in results:
                doc = Document(
                    page_content=result.payload.get("text", ""),
                    metadata={
                        "source": result.payload.get("source", "unknown"),
                        "page": result.payload.get("page", 0),
                        "chunk_index": result.payload.get("chunk_index", 0),
                        "doc_id": result.payload.get("doc_id", ""),
                        "score": result.score
                    }
                )
                documents_with_scores.append((doc, result.score))
            
            logger.info(
                f"Search returned {len(documents_with_scores)} results "
                f"(top_k={top_k}, threshold={score_threshold})"
            )
            
            return documents_with_scores
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise
    
    def delete_by_source(self, source: str) -> int:
        """
        Delete all documents from a specific source.
        
        Args:
            source: Source filename
            
        Returns:
            Number of documents deleted
        """
        try:
            # Search for points with matching source
            filter_condition = Filter(
                must=[
                    FieldCondition(
                        key="source",
                        match=MatchValue(value=source)
                    )
                ]
            )
            
            # Get points to delete
            scroll_result = self.client.scroll(
                collection_name=self.collection_name,
                scroll_filter=filter_condition,
                limit=10000,
                with_payload=False,
                with_vectors=False
            )
            
            point_ids = [point.id for point in scroll_result[0]]
            
            if point_ids:
                self.client.delete(
                    collection_name=self.collection_name,
                    points_selector=point_ids
                )
                logger.info(f"Deleted {len(point_ids)} documents from source '{source}'")
            else:
                logger.info(f"No documents found for source '{source}'")
            
            return len(point_ids)
            
        except Exception as e:
            logger.error(f"Failed to delete documents: {e}")
            raise
    
    def clear_collection(self):
        """Clear all documents from the collection."""
        try:
            self.client.delete_collection(collection_name=self.collection_name)
            self._initialize_collection()
            logger.info(f"Cleared collection '{self.collection_name}'")
        except Exception as e:
            logger.error(f"Failed to clear collection: {e}")
            raise
    
    def get_collection_info(self) -> Dict[str, Any]:
        """
        Get information about the collection.
        
        Returns:
            Dictionary with collection statistics
        """
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                "collection_name": self.collection_name,
                "points_count": info.points_count,
                "dimension": self.dimension,
                "distance_metric": self.distance,
                "indexed": info.status
            }
        except Exception as e:
            logger.error(f"Failed to get collection info: {e}")
            raise
    
    def list_sources(self) -> List[str]:
        """
        List all unique sources in the collection.
        
        Returns:
            List of source names
        """
        try:
            # Scroll through all points to get unique sources
            scroll_result = self.client.scroll(
                collection_name=self.collection_name,
                limit=10000,
                with_payload=True,
                with_vectors=False
            )
            
            sources = set()
            for point in scroll_result[0]:
                source = point.payload.get("source", "unknown")
                sources.add(source)
            
            return sorted(list(sources))
            
        except Exception as e:
            logger.error(f"Failed to list sources: {e}")
            return []
