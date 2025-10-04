"""Tests for agent modules."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import os

from src.agents.decision_agent import DecisionAgent
from src.agents.weather_agent import WeatherAgent
from src.agents.rag_agent import RAGAgent
from langchain.docstore.document import Document


class TestDecisionAgent:
    """Tests for DecisionAgent."""
    
    @pytest.fixture
    def decision_agent(self):
        """Create DecisionAgent instance for testing."""
        os.environ['OPENAI_API_KEY'] = 'test-key'
        return DecisionAgent(model="gpt-4o-mini", temperature=0.3)
    
    def test_initialization(self, decision_agent):
        """Test agent initialization."""
        assert decision_agent.model == "gpt-4o-mini"
        assert decision_agent.temperature == 0.3
        assert decision_agent.llm is not None
    
    @patch('src.agents.decision_agent.ChatOpenAI')
    def test_classify_weather_query(self, mock_llm, decision_agent):
        """Test classification of weather queries."""
        mock_response = Mock()
        mock_response.content = "weather"
        decision_agent.llm.invoke = Mock(return_value=mock_response)
        
        intent, confidence = decision_agent.classify_query("What's the weather in Paris?")
        
        assert intent == "weather"
        assert confidence > 0.8
    
    @patch('src.agents.decision_agent.ChatOpenAI')
    def test_classify_document_query(self, mock_llm, decision_agent):
        """Test classification of document queries."""
        mock_response = Mock()
        mock_response.content = "document"
        decision_agent.llm.invoke = Mock(return_value=mock_response)
        
        intent, confidence = decision_agent.classify_query("What is machine learning?")
        
        assert intent == "document"
        assert confidence > 0.7


class TestWeatherAgent:
    """Tests for WeatherAgent."""
    
    @pytest.fixture
    def weather_agent(self):
        """Create WeatherAgent instance for testing."""
        os.environ['OPENAI_API_KEY'] = 'test-key'
        os.environ['OPENWEATHER_API_KEY'] = 'test-weather-key'
        return WeatherAgent(model="gpt-4o-mini")
    
    def test_initialization(self, weather_agent):
        """Test agent initialization."""
        assert weather_agent.model == "gpt-4o-mini"
        assert weather_agent.weather_api_key is not None
    
    @patch('src.agents.weather_agent.ChatOpenAI')
    def test_extract_location(self, mock_llm, weather_agent):
        """Test location extraction."""
        mock_response = Mock()
        mock_response.content = "Paris"
        weather_agent.llm.invoke = Mock(return_value=mock_response)
        
        location = weather_agent.extract_location("What's the weather in Paris?")
        
        assert location == "Paris"
    
    @patch('src.agents.weather_agent.requests.get')
    def test_get_weather_data_success(self, mock_get, weather_agent):
        """Test successful weather data retrieval."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'name': 'Paris',
            'sys': {'country': 'FR'},
            'main': {
                'temp': 20.5,
                'feels_like': 19.0,
                'humidity': 65
            },
            'wind': {'speed': 3.5},
            'weather': [{
                'main': 'Clear',
                'description': 'clear sky',
                'icon': '01d'
            }]
        }
        mock_get.return_value = mock_response
        
        weather_data = weather_agent.get_weather_data("Paris")
        
        assert weather_data is not None
        assert weather_data['location'] == 'Paris'
        assert weather_data['temperature'] == 20.5
    
    @patch('src.agents.weather_agent.requests.get')
    def test_get_weather_data_not_found(self, mock_get, weather_agent):
        """Test weather data retrieval for non-existent location."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        weather_data = weather_agent.get_weather_data("NonExistentCity")
        
        assert weather_data is None


class TestRAGAgent:
    """Tests for RAGAgent."""
    
    @pytest.fixture
    def mock_vector_store(self):
        """Create mock vector store."""
        mock_store = Mock()
        mock_store.search.return_value = [
            (Document(page_content="Test content", metadata={'source': 'test.pdf', 'page': 1}), 0.9)
        ]
        mock_store.get_collection_info.return_value = {'points_count': 10}
        mock_store.list_sources.return_value = ['test.pdf']
        return mock_store
    
    @pytest.fixture
    def mock_embedding_generator(self):
        """Create mock embedding generator."""
        mock_gen = Mock()
        mock_gen.embed_query.return_value = [0.1] * 1536
        return mock_gen
    
    @pytest.fixture
    def rag_agent(self, mock_vector_store, mock_embedding_generator):
        """Create RAGAgent instance for testing."""
        os.environ['OPENAI_API_KEY'] = 'test-key'
        return RAGAgent(
            vector_store=mock_vector_store,
            embedding_generator=mock_embedding_generator,
            model="gpt-4o-mini"
        )
    
    def test_initialization(self, rag_agent):
        """Test agent initialization."""
        assert rag_agent.model == "gpt-4o-mini"
        assert rag_agent.top_k == 5
    
    def test_retrieve_relevant_docs(self, rag_agent):
        """Test document retrieval."""
        results = rag_agent.retrieve_relevant_docs("test query")
        
        assert len(results) > 0
        assert isinstance(results[0][0], Document)
        assert isinstance(results[0][1], float)
    
    @patch('src.agents.rag_agent.ChatOpenAI')
    def test_generate_answer(self, mock_llm, rag_agent):
        """Test answer generation."""
        mock_response = Mock()
        mock_response.content = "This is a test answer"
        rag_agent.llm.invoke = Mock(return_value=mock_response)
        
        retrieved_docs = [
            (Document(page_content="Test content", metadata={'source': 'test.pdf', 'page': 1}), 0.9)
        ]
        
        answer = rag_agent.generate_answer("test query", retrieved_docs)
        
        assert "test answer" in answer.lower()
    
    def test_process_query_no_documents(self, rag_agent):
        """Test processing query with no documents in vector store."""
        rag_agent.vector_store.get_collection_info.return_value = {'points_count': 0}
        
        result = rag_agent.process_query("test query")
        
        assert "no documents" in result['answer'].lower()
