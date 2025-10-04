"""Decision agent for query classification and routing."""

import logging
from typing import Literal, Tuple
import os

from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage

from ..utils.prompts import PromptTemplates
from ..utils.validators import InputValidator


logger = logging.getLogger(__name__)


class DecisionAgent:
    """Classifies user queries and routes to appropriate handlers."""
    
    def __init__(
        self,
        model: str = "gpt-4o-mini",
        temperature: float = 0.3,
        confidence_threshold: float = 0.8
    ):
        """
        Initialize decision agent.
        
        Args:
            model: LLM model to use
            temperature: Temperature for generation
            confidence_threshold: Confidence threshold for routing
        """
        self.model = model
        self.temperature = temperature
        self.confidence_threshold = confidence_threshold
        
        # Initialize LLM
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        
        self.llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            openai_api_key=api_key
        )
        
        logger.info(
            f"DecisionAgent initialized with model={model}, "
            f"temperature={temperature}"
        )
    
    def classify_query(
        self,
        query: str
    ) -> Tuple[Literal["weather", "document", "unknown"], float]:
        """
        Classify user query into intent categories.
        
        Args:
            query: User query string
            
        Returns:
            Tuple of (intent, confidence_score)
        """
        try:
            # First, use keyword-based detection for quick decisions
            if InputValidator.is_weather_query(query):
                # Use LLM to confirm
                intent = self._llm_classify(query)
                if intent == "weather":
                    logger.info(f"Query classified as 'weather' with high confidence")
                    return "weather", 0.95
            
            # Use LLM for classification
            intent = self._llm_classify(query)
            
            # Assign confidence based on clarity
            if intent == "unknown":
                confidence = 0.3
            elif intent in ["weather", "document"]:
                # Higher confidence if keywords match
                if intent == "weather" and InputValidator.is_weather_query(query):
                    confidence = 0.95
                elif intent == "document":
                    confidence = 0.85
                else:
                    confidence = 0.75
            else:
                confidence = 0.5
            
            logger.info(f"Query classified as '{intent}' with confidence {confidence:.2f}")
            return intent, confidence
            
        except Exception as e:
            logger.error(f"Classification failed: {e}")
            return "unknown", 0.0
    
    def _llm_classify(self, query: str) -> Literal["weather", "document", "unknown"]:
        """
        Use LLM to classify query.
        
        Args:
            query: User query
            
        Returns:
            Intent classification
        """
        try:
            prompt = PromptTemplates.get_decision_prompt(query)
            
            response = self.llm.invoke([HumanMessage(content=prompt)])
            result = response.content.strip().lower()
            
            # Parse response
            if "weather" in result:
                return "weather"
            elif "document" in result:
                return "document"
            else:
                return "unknown"
                
        except Exception as e:
            logger.error(f"LLM classification failed: {e}")
            return "unknown"
    
    def should_route_to_weather(
        self,
        query: str
    ) -> bool:
        """
        Determine if query should be routed to weather agent.
        
        Args:
            query: User query
            
        Returns:
            True if should route to weather agent
        """
        intent, confidence = self.classify_query(query)
        return intent == "weather" and confidence >= self.confidence_threshold
    
    def should_route_to_rag(
        self,
        query: str
    ) -> bool:
        """
        Determine if query should be routed to RAG agent.
        
        Args:
            query: User query
            
        Returns:
            True if should route to RAG agent
        """
        intent, confidence = self.classify_query(query)
        return intent == "document" and confidence >= self.confidence_threshold
    
    def get_clarification(self, query: str) -> str:
        """
        Generate clarification question for ambiguous queries.
        
        Args:
            query: User query
            
        Returns:
            Clarification question
        """
        try:
            prompt = PromptTemplates.get_clarification_prompt(query)
            response = self.llm.invoke([HumanMessage(content=prompt)])
            return response.content.strip()
        except Exception as e:
            logger.error(f"Failed to generate clarification: {e}")
            return "I'm not sure what you're asking about. Could you please clarify your question?"
