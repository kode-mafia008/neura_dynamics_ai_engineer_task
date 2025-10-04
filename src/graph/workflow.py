"""LangGraph workflow for agentic RAG pipeline."""

import logging
from typing import TypedDict, Literal, Optional, Dict, Any, List
from typing_extensions import Annotated

from langgraph.graph import StateGraph, END
from langchain.docstore.document import Document

from ..agents.decision_agent import DecisionAgent
from ..agents.weather_agent import WeatherAgent
from ..agents.rag_agent import RAGAgent


logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """State for the agentic workflow."""
    query: str
    intent: Literal["weather", "document", "unknown"]
    confidence: float
    weather_data: Optional[Dict[str, Any]]
    retrieved_docs: Optional[List[tuple]]
    final_response: str
    error: Optional[str]
    metadata: Dict[str, Any]


class AgenticWorkflow:
    """LangGraph workflow orchestrating decision, weather, and RAG agents."""
    
    def __init__(
        self,
        decision_agent: DecisionAgent,
        weather_agent: WeatherAgent,
        rag_agent: RAGAgent
    ):
        """
        Initialize agentic workflow.
        
        Args:
            decision_agent: Decision agent instance
            weather_agent: Weather agent instance
            rag_agent: RAG agent instance
        """
        self.decision_agent = decision_agent
        self.weather_agent = weather_agent
        self.rag_agent = rag_agent
        
        # Build the workflow graph
        self.workflow = self._build_workflow()
        self.app = self.workflow.compile()
        
        logger.info("AgenticWorkflow initialized and compiled")
    
    def _build_workflow(self) -> StateGraph:
        """
        Build the LangGraph workflow.
        
        Returns:
            StateGraph workflow
        """
        # Create state graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("decision", self._decision_node)
        workflow.add_node("weather", self._weather_node)
        workflow.add_node("rag", self._rag_node)
        workflow.add_node("clarification", self._clarification_node)
        
        # Set entry point
        workflow.set_entry_point("decision")
        
        # Add conditional edges from decision node
        workflow.add_conditional_edges(
            "decision",
            self._route_query,
            {
                "weather": "weather",
                "document": "rag",
                "unknown": "clarification"
            }
        )
        
        # Add edges to END
        workflow.add_edge("weather", END)
        workflow.add_edge("rag", END)
        workflow.add_edge("clarification", END)
        
        return workflow
    
    def _decision_node(self, state: AgentState) -> AgentState:
        """
        Decision node: Classify query intent.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state
        """
        try:
            query = state["query"]
            logger.info(f"Decision node processing query: {query[:50]}...")
            
            # Classify query
            intent, confidence = self.decision_agent.classify_query(query)
            
            state["intent"] = intent
            state["confidence"] = confidence
            state["metadata"]["classification_time"] = "completed"
            
            logger.info(f"Query classified as '{intent}' with confidence {confidence:.2f}")
            
        except Exception as e:
            logger.error(f"Decision node failed: {e}")
            state["error"] = str(e)
            state["intent"] = "unknown"
            state["confidence"] = 0.0
        
        return state
    
    def _route_query(self, state: AgentState) -> Literal["weather", "document", "unknown"]:
        """
        Route query based on intent and confidence.
        
        Args:
            state: Current agent state
            
        Returns:
            Next node to route to
        """
        intent = state["intent"]
        confidence = state["confidence"]
        
        # Route based on confidence threshold
        if confidence < 0.8:
            logger.info("Low confidence, routing to clarification")
            return "unknown"
        
        if intent == "weather":
            logger.info("Routing to weather agent")
            return "weather"
        elif intent == "document":
            logger.info("Routing to RAG agent")
            return "document"
        else:
            logger.info("Routing to clarification")
            return "unknown"
    
    def _weather_node(self, state: AgentState) -> AgentState:
        """
        Weather node: Process weather queries.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state
        """
        try:
            query = state["query"]
            logger.info("Weather node processing query")
            
            # Process weather query
            response = self.weather_agent.process_query(query)
            
            state["final_response"] = response
            state["metadata"]["agent_used"] = "weather"
            
            logger.info("Weather node completed successfully")
            
        except Exception as e:
            logger.error(f"Weather node failed: {e}")
            state["error"] = str(e)
            state["final_response"] = "I encountered an error while fetching weather data. Please try again."
        
        return state
    
    def _rag_node(self, state: AgentState) -> AgentState:
        """
        RAG node: Process document queries.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state
        """
        try:
            query = state["query"]
            logger.info("RAG node processing query")
            
            # Process RAG query
            result = self.rag_agent.process_query(query)
            
            state["final_response"] = result["answer"]
            state["retrieved_docs"] = result["retrieved_docs"]
            state["metadata"]["agent_used"] = "rag"
            state["metadata"]["num_sources"] = result.get("num_sources", 0)
            
            logger.info("RAG node completed successfully")
            
        except Exception as e:
            logger.error(f"RAG node failed: {e}")
            state["error"] = str(e)
            state["final_response"] = "I encountered an error while searching documents. Please try again."
        
        return state
    
    def _clarification_node(self, state: AgentState) -> AgentState:
        """
        Clarification node: Handle ambiguous queries.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state
        """
        try:
            query = state["query"]
            logger.info("Clarification node processing query")
            
            # Generate clarification
            clarification = self.decision_agent.get_clarification(query)
            
            state["final_response"] = clarification
            state["metadata"]["agent_used"] = "clarification"
            
            logger.info("Clarification node completed successfully")
            
        except Exception as e:
            logger.error(f"Clarification node failed: {e}")
            state["error"] = str(e)
            state["final_response"] = "I'm not sure what you're asking. Could you please rephrase your question?"
        
        return state
    
    def process_query(self, query: str) -> AgentState:
        """
        Process a query through the workflow.
        
        Args:
            query: User query string
            
        Returns:
            Final agent state
        """
        # Initialize state
        initial_state: AgentState = {
            "query": query,
            "intent": "unknown",
            "confidence": 0.0,
            "weather_data": None,
            "retrieved_docs": None,
            "final_response": "",
            "error": None,
            "metadata": {}
        }
        
        logger.info(f"Processing query through workflow: {query[:50]}...")
        
        try:
            # Run workflow
            final_state = self.app.invoke(initial_state)
            
            logger.info(
                f"Workflow completed. Agent used: {final_state['metadata'].get('agent_used', 'unknown')}"
            )
            
            return final_state
            
        except Exception as e:
            logger.error(f"Workflow execution failed: {e}")
            initial_state["error"] = str(e)
            initial_state["final_response"] = "An unexpected error occurred. Please try again."
            return initial_state


def create_workflow(
    decision_agent: DecisionAgent,
    weather_agent: WeatherAgent,
    rag_agent: RAGAgent
) -> AgenticWorkflow:
    """
    Create and return agentic workflow.
    
    Args:
        decision_agent: Decision agent instance
        weather_agent: Weather agent instance
        rag_agent: RAG agent instance
        
    Returns:
        AgenticWorkflow instance
    """
    return AgenticWorkflow(decision_agent, weather_agent, rag_agent)
