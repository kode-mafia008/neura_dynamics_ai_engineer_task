"""Embedding generation utilities."""

import logging
from typing import List, Optional
import os

from langchain_openai import OpenAIEmbeddings


logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """Handles embedding generation for documents and queries."""
    
    def __init__(
        self,
        model: str = "text-embedding-3-small",
        dimension: Optional[int] = None,
        batch_size: int = 100
    ):
        """
        Initialize embedding generator.
        
        Args:
            model: OpenAI embedding model name
            dimension: Optional dimension for embedding (for 3-small/large models)
            batch_size: Batch size for processing multiple texts
        """
        self.model = model
        self.dimension = dimension
        self.batch_size = batch_size
        
        # Initialize OpenAI embeddings
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        
        # Create embeddings with optional dimension parameter
        if dimension and 'text-embedding-3' in model:
            self.embeddings = OpenAIEmbeddings(
                model=model,
                dimensions=dimension,
                openai_api_key=api_key
            )
        else:
            self.embeddings = OpenAIEmbeddings(
                model=model,
                openai_api_key=api_key
            )
        
        # Get actual dimension
        self.actual_dimension = self._get_dimension()
        
        logger.info(
            f"EmbeddingGenerator initialized with model={model}, "
            f"dimension={self.actual_dimension}"
        )
    
    def _get_dimension(self) -> int:
        """
        Get embedding dimension by generating a test embedding.
        
        Returns:
            Embedding dimension
        """
        try:
            test_embedding = self.embeddings.embed_query("test")
            return len(test_embedding)
        except Exception as e:
            logger.error(f"Failed to determine embedding dimension: {e}")
            # Return default based on model
            if "text-embedding-3-small" in self.model:
                return self.dimension if self.dimension else 1536
            elif "text-embedding-3-large" in self.model:
                return self.dimension if self.dimension else 3072
            elif "text-embedding-ada-002" in self.model:
                return 1536
            return 1536  # Default fallback
    
    def embed_query(self, query: str) -> List[float]:
        """
        Generate embedding for a single query.
        
        Args:
            query: Query text
            
        Returns:
            Embedding vector
        """
        try:
            embedding = self.embeddings.embed_query(query)
            logger.debug(f"Generated query embedding with dimension {len(embedding)}")
            return embedding
        except Exception as e:
            logger.error(f"Failed to generate query embedding: {e}")
            raise
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple documents.
        
        Args:
            texts: List of document texts
            
        Returns:
            List of embedding vectors
        """
        if not texts:
            return []
        
        try:
            # Process in batches if needed
            all_embeddings = []
            
            for i in range(0, len(texts), self.batch_size):
                batch = texts[i:i + self.batch_size]
                batch_embeddings = self.embeddings.embed_documents(batch)
                all_embeddings.extend(batch_embeddings)
                
                logger.debug(
                    f"Generated embeddings for batch {i // self.batch_size + 1}: "
                    f"{len(batch)} documents"
                )
            
            logger.info(f"Generated embeddings for {len(texts)} documents")
            return all_embeddings
            
        except Exception as e:
            logger.error(f"Failed to generate document embeddings: {e}")
            raise
    
    def get_dimension(self) -> int:
        """
        Get the dimension of embeddings.
        
        Returns:
            Embedding dimension
        """
        return self.actual_dimension
    
    def test_connection(self) -> bool:
        """
        Test if embedding generation works.
        
        Returns:
            True if test successful
        """
        try:
            _ = self.embed_query("test connection")
            logger.info("Embedding generation test successful")
            return True
        except Exception as e:
            logger.error(f"Embedding generation test failed: {e}")
            return False
