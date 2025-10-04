"""Tests for vector store modules."""

import pytest
from unittest.mock import Mock, patch
import os

from src.vector_store.embeddings import EmbeddingGenerator
from src.vector_store.qdrant_client import QdrantVectorStore
from langchain.docstore.document import Document


class TestEmbeddingGenerator:
    """Tests for EmbeddingGenerator."""
    
    @pytest.fixture
    def embedding_generator(self):
        """Create EmbeddingGenerator instance for testing."""
        os.environ['OPENAI_API_KEY'] = 'test-key'
        with patch('src.vector_store.embeddings.OpenAIEmbeddings'):
            gen = EmbeddingGenerator(model="text-embedding-3-small", dimension=1536)
            # Mock the embeddings
            gen.embeddings.embed_query = Mock(return_value=[0.1] * 1536)
            gen.embeddings.embed_documents = Mock(return_value=[[0.1] * 1536, [0.2] * 1536])
            gen.actual_dimension = 1536
            return gen
    
    def test_initialization(self, embedding_generator):
        """Test embedding generator initialization."""
        assert embedding_generator.model == "text-embedding-3-small"
        assert embedding_generator.dimension == 1536
    
    def test_embed_query(self, embedding_generator):
        """Test query embedding generation."""
        embedding = embedding_generator.embed_query("test query")
        
        assert isinstance(embedding, list)
        assert len(embedding) == 1536
    
    def test_embed_documents(self, embedding_generator):
        """Test document embedding generation."""
        texts = ["doc 1", "doc 2"]
        embeddings = embedding_generator.embed_documents(texts)
        
        assert isinstance(embeddings, list)
        assert len(embeddings) == 2
    
    def test_get_dimension(self, embedding_generator):
        """Test getting embedding dimension."""
        dim = embedding_generator.get_dimension()
        assert dim == 1536


class TestQdrantVectorStore:
    """Tests for QdrantVectorStore."""
    
    @pytest.fixture
    def vector_store(self):
        """Create QdrantVectorStore instance for testing."""
        with patch('src.vector_store.qdrant_client.QdrantClient'):
            store = QdrantVectorStore(
                collection_name="test_collection",
                dimension=1536,
                use_memory=True
            )
            # Mock client methods
            store.client.get_collections.return_value = Mock(collections=[])
            store.client.get_collection.return_value = Mock(
                points_count=0,
                status='green'
            )
            return store
    
    def test_initialization(self, vector_store):
        """Test vector store initialization."""
        assert vector_store.collection_name == "test_collection"
        assert vector_store.dimension == 1536
    
    def test_add_documents(self, vector_store):
        """Test adding documents to vector store."""
        documents = [
            Document(page_content="Test 1", metadata={'source': 'test.pdf', 'page': 1}),
            Document(page_content="Test 2", metadata={'source': 'test.pdf', 'page': 2})
        ]
        embeddings = [[0.1] * 1536, [0.2] * 1536]
        
        vector_store.client.upsert = Mock()
        vector_store.client.get_collection.return_value = Mock(points_count=0)
        
        num_added = vector_store.add_documents(documents, embeddings)
        
        assert num_added == 2
    
    def test_search(self, vector_store):
        """Test searching vector store."""
        mock_result = Mock()
        mock_result.score = 0.95
        mock_result.payload = {
            'text': 'Test content',
            'source': 'test.pdf',
            'page': 1,
            'chunk_index': 0,
            'doc_id': 'test123'
        }
        
        vector_store.client.search.return_value = [mock_result]
        
        query_embedding = [0.1] * 1536
        results = vector_store.search(query_embedding, top_k=5)
        
        assert len(results) == 1
        assert isinstance(results[0][0], Document)
        assert results[0][1] == 0.95
    
    def test_get_collection_info(self, vector_store):
        """Test getting collection info."""
        vector_store.client.get_collection.return_value = Mock(
            points_count=42,
            status='green'
        )
        
        info = vector_store.get_collection_info()
        
        assert info['collection_name'] == "test_collection"
        assert info['points_count'] == 42
    
    def test_clear_collection(self, vector_store):
        """Test clearing collection."""
        vector_store.client.delete_collection = Mock()
        vector_store.client.create_collection = Mock()
        
        vector_store.clear_collection()
        
        vector_store.client.delete_collection.assert_called_once()
