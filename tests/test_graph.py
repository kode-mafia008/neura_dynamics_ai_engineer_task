"""Tests for LangGraph workflow."""

import pytest
from unittest.mock import Mock, patch
import os

from src.graph.workflow import AgenticWorkflow, create_workflow, AgentState
from src.agents.decision_agent import DecisionAgent
from src.agents.weather_agent import WeatherAgent
from src.agents.rag_agent import RAGAgent


class TestAgenticWorkflow:
    """Tests for AgenticWorkflow."""
    
    @pytest.fixture
    def mock_decision_agent(self):
        """Create mock decision agent."""
        agent = Mock()
        agent.classify_query.return_value = ("weather", 0.9)
        agent.get_clarification.return_value = "Could you clarify?"
        return agent
    
    @pytest.fixture
    def mock_weather_agent(self):
        """Create mock weather agent."""
        agent = Mock()
        agent.process_query.return_value = "Weather: 20°C, Sunny"
        return agent
    
    @pytest.fixture
    def mock_rag_agent(self):
        """Create mock RAG agent."""
        agent = Mock()
        agent.process_query.return_value = {
            'answer': 'Test answer from documents',
            'retrieved_docs': [],
            'query': 'test',
            'num_sources': 1
        }
        return agent
    
    @pytest.fixture
    def workflow(self, mock_decision_agent, mock_weather_agent, mock_rag_agent):
        """Create AgenticWorkflow instance for testing."""
        return AgenticWorkflow(
            decision_agent=mock_decision_agent,
            weather_agent=mock_weather_agent,
            rag_agent=mock_rag_agent
        )
    
    def test_initialization(self, workflow):
        """Test workflow initialization."""
        assert workflow.decision_agent is not None
        assert workflow.weather_agent is not None
        assert workflow.rag_agent is not None
        assert workflow.app is not None
    
    def test_process_weather_query(self, workflow, mock_decision_agent):
        """Test processing weather query."""
        mock_decision_agent.classify_query.return_value = ("weather", 0.95)
        
        result = workflow.process_query("What's the weather in Paris?")
        
        assert result is not None
        assert result['intent'] == 'weather'
        assert 'final_response' in result
    
    def test_process_document_query(self, workflow, mock_decision_agent):
        """Test processing document query."""
        mock_decision_agent.classify_query.return_value = ("document", 0.9)
        
        result = workflow.process_query("What is machine learning?")
        
        assert result is not None
        assert result['intent'] == 'document'
        assert 'final_response' in result
    
    def test_process_ambiguous_query(self, workflow, mock_decision_agent):
        """Test processing ambiguous query."""
        mock_decision_agent.classify_query.return_value = ("unknown", 0.5)
        
        result = workflow.process_query("Hello")
        
        assert result is not None
        assert result['intent'] == 'unknown'
        assert 'final_response' in result
    
    def test_create_workflow_function(self, mock_decision_agent, mock_weather_agent, mock_rag_agent):
        """Test create_workflow helper function."""
        workflow = create_workflow(
            mock_decision_agent,
            mock_weather_agent,
            mock_rag_agent
        )
        
        assert isinstance(workflow, AgenticWorkflow)
    
    def test_decision_node(self, workflow):
        """Test decision node processing."""
        state: AgentState = {
            'query': 'test query',
            'intent': 'unknown',
            'confidence': 0.0,
            'weather_data': None,
            'retrieved_docs': None,
            'final_response': '',
            'error': None,
            'metadata': {}
        }
        
        result_state = workflow._decision_node(state)
        
        assert 'intent' in result_state
        assert 'confidence' in result_state
    
    def test_route_query_weather(self, workflow, mock_decision_agent):
        """Test routing to weather agent."""
        state: AgentState = {
            'query': 'weather query',
            'intent': 'weather',
            'confidence': 0.9,
            'weather_data': None,
            'retrieved_docs': None,
            'final_response': '',
            'error': None,
            'metadata': {}
        }
        
        route = workflow._route_query(state)
        
        assert route == 'weather'
    
    def test_route_query_document(self, workflow):
        """Test routing to RAG agent."""
        state: AgentState = {
            'query': 'document query',
            'intent': 'document',
            'confidence': 0.9,
            'weather_data': None,
            'retrieved_docs': None,
            'final_response': '',
            'error': None,
            'metadata': {}
        }
        
        route = workflow._route_query(state)
        
        assert route == 'document'
    
    def test_route_query_low_confidence(self, workflow):
        """Test routing with low confidence."""
        state: AgentState = {
            'query': 'ambiguous query',
            'intent': 'weather',
            'confidence': 0.5,
            'weather_data': None,
            'retrieved_docs': None,
            'final_response': '',
            'error': None,
            'metadata': {}
        }
        
        route = workflow._route_query(state)
        
        assert route == 'unknown'
