"""Input validation utilities."""

import re
import os
from typing import Optional, Tuple
from pathlib import Path


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class InputValidator:
    """Validates user inputs and configuration."""
    
    # Weather-related keywords for intent detection
    WEATHER_KEYWORDS = {
        'weather', 'temperature', 'temp', 'forecast', 'climate',
        'rain', 'raining', 'snow', 'snowing', 'sunny', 'cloudy',
        'hot', 'cold', 'humid', 'humidity', 'wind', 'windy',
        'celsius', 'fahrenheit', 'degrees', 'atmospheric',
        'conditions', 'meteorological'
    }
    
    @staticmethod
    def validate_query(query: str) -> Tuple[bool, Optional[str]]:
        """
        Validate user query.
        
        Args:
            query: User input query
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not query or not query.strip():
            return False, "Query cannot be empty"
        
        if len(query.strip()) < 2:
            return False, "Query is too short"
        
        if len(query) > 1000:
            return False, "Query is too long (max 1000 characters)"
        
        return True, None
    
    @staticmethod
    def validate_pdf_file(file_path: str) -> Tuple[bool, Optional[str]]:
        """
        Validate PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        path = Path(file_path)
        
        if not path.exists():
            return False, f"File does not exist: {file_path}"
        
        if not path.is_file():
            return False, f"Path is not a file: {file_path}"
        
        if path.suffix.lower() != '.pdf':
            return False, "File must be a PDF"
        
        # Check file size (max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB in bytes
        if path.stat().st_size > max_size:
            return False, "PDF file is too large (max 10MB)"
        
        if path.stat().st_size == 0:
            return False, "PDF file is empty"
        
        return True, None
    
    @staticmethod
    def validate_api_key(api_key: str, service_name: str) -> Tuple[bool, Optional[str]]:
        """
        Validate API key format.
        
        Args:
            api_key: API key string
            service_name: Name of the service for error messages
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not api_key or not api_key.strip():
            return False, f"{service_name} API key is missing"
        
        if api_key.strip().startswith('your_') or api_key.strip().endswith('_here'):
            return False, f"{service_name} API key appears to be a placeholder"
        
        if len(api_key.strip()) < 10:
            return False, f"{service_name} API key seems too short"
        
        return True, None
    
    @staticmethod
    def is_weather_query(query: str) -> bool:
        """
        Quick check if query might be weather-related.
        
        Args:
            query: User query
            
        Returns:
            True if query likely relates to weather
        """
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in InputValidator.WEATHER_KEYWORDS)
    
    @staticmethod
    def sanitize_location(location: str) -> str:
        """
        Sanitize location string.
        
        Args:
            location: Raw location string
            
        Returns:
            Sanitized location string
        """
        # Remove special characters except spaces, commas, and hyphens
        sanitized = re.sub(r'[^\w\s,\-]', '', location)
        # Remove extra whitespace
        sanitized = ' '.join(sanitized.split())
        return sanitized.strip()
    
    @staticmethod
    def validate_config(config: dict) -> Tuple[bool, Optional[str]]:
        """
        Validate configuration dictionary.
        
        Args:
            config: Configuration dictionary
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        required_keys = ['llm', 'embeddings', 'vector_store', 'rag']
        
        for key in required_keys:
            if key not in config:
                return False, f"Missing required configuration key: {key}"
        
        # Validate LLM config
        if 'model' not in config['llm']:
            return False, "Missing LLM model in configuration"
        
        # Validate embeddings config
        if 'model' not in config['embeddings']:
            return False, "Missing embeddings model in configuration"
        
        # Validate RAG config
        if 'chunk_size' not in config['rag'] or config['rag']['chunk_size'] <= 0:
            return False, "Invalid or missing chunk_size in RAG configuration"
        
        return True, None
    
    @staticmethod
    def validate_environment() -> Tuple[bool, list]:
        """
        Validate required environment variables.
        
        Returns:
            Tuple of (all_valid, list_of_missing_vars)
        """
        required_vars = [
            'OPENAI_API_KEY',
            'LANGSMITH_API_KEY'
        ]
        
        optional_vars = [
            'OPENWEATHER_API_KEY'
        ]
        
        missing = []
        for var in required_vars:
            if not os.getenv(var):
                missing.append(var)
        
        return len(missing) == 0, missing
