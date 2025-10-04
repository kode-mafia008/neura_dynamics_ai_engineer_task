"""Prompt templates for various agents."""

from typing import Dict, Any


class PromptTemplates:
    """Collection of prompt templates for the AI pipeline."""
    
    DECISION_CLASSIFIER = """You are a query classifier. Analyze the user's query and determine their intent.

Query: {query}

Classify the query into one of these categories:
1. "weather" - If the user is asking about weather, temperature, climate, forecast, or atmospheric conditions for any location
2. "document" - If the user is asking questions about documents, information retrieval, or general knowledge questions
3. "unknown" - If the intent is unclear or ambiguous

Consider these examples:
- "What's the weather in Paris?" -> weather
- "How hot is it in Dubai?" -> weather
- "Tell me about machine learning" -> document
- "What does the document say about AI?" -> document
- "Hello" -> unknown

Respond with ONLY one word: weather, document, or unknown.

Classification:"""

    LOCATION_EXTRACTOR = """Extract the location/city name from the following weather-related query.
If no specific location is mentioned, respond with "unknown".

Query: {query}

Examples:
- "What's the weather in Paris?" -> Paris
- "Temperature in New York City" -> New York City
- "Is it raining in London?" -> London
- "What's the weather like?" -> unknown
- "How's the weather in San Francisco, CA?" -> San Francisco

Location:"""

    RAG_SYSTEM = """You are a helpful AI assistant that answers questions based on the provided context.

Instructions:
1. Use ONLY the information from the context below to answer the question
2. If the context doesn't contain enough information, say "I don't have enough information in the provided documents to answer that question."
3. Be specific and cite relevant details from the context
4. If you mention specific facts, indicate which source they came from
5. Keep your answer concise but complete

Context:
{context}

Question: {question}

Answer:"""

    WEATHER_RESPONSE = """Format this weather data into a friendly, conversational response.

Location: {location}
Temperature: {temperature}°C
Feels Like: {feels_like}°C
Conditions: {conditions}
Humidity: {humidity}%
Wind Speed: {wind_speed} m/s
Description: {description}

Create a natural, friendly response with appropriate emoji. Keep it concise but informative.

Response:"""

    FOLLOWUP_CLARIFICATION = """The user's query is ambiguous. Generate a helpful clarifying question.

User Query: {query}

Generate a friendly question to understand what the user is looking for.

Clarifying Question:"""

    @staticmethod
    def get_decision_prompt(query: str) -> str:
        """Get formatted decision classifier prompt."""
        return PromptTemplates.DECISION_CLASSIFIER.format(query=query)
    
    @staticmethod
    def get_location_prompt(query: str) -> str:
        """Get formatted location extraction prompt."""
        return PromptTemplates.LOCATION_EXTRACTOR.format(query=query)
    
    @staticmethod
    def get_rag_prompt(context: str, question: str) -> str:
        """Get formatted RAG prompt."""
        return PromptTemplates.RAG_SYSTEM.format(context=context, question=question)
    
    @staticmethod
    def get_weather_response_prompt(weather_data: Dict[str, Any]) -> str:
        """Get formatted weather response prompt."""
        return PromptTemplates.WEATHER_RESPONSE.format(**weather_data)
    
    @staticmethod
    def get_clarification_prompt(query: str) -> str:
        """Get formatted clarification prompt."""
        return PromptTemplates.FOLLOWUP_CLARIFICATION.format(query=query)
