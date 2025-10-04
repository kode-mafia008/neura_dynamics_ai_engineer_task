"""Weather agent for fetching and formatting weather data."""

import logging
import os
import requests
import time
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage

from ..utils.prompts import PromptTemplates
from ..utils.validators import InputValidator


logger = logging.getLogger(__name__)


class WeatherAgent:
    """Handles weather data retrieval and response generation."""
    
    def __init__(
        self,
        model: str = "gpt-4o-mini",
        temperature: float = 0.7,
        cache_duration: int = 1800,
        retry_attempts: int = 3,
        backoff_factor: int = 2
    ):
        """
        Initialize weather agent.
        
        Args:
            model: LLM model for response formatting
            temperature: Temperature for generation
            cache_duration: Cache duration in seconds
            retry_attempts: Number of retry attempts for API calls
            backoff_factor: Exponential backoff factor
        """
        self.model = model
        self.temperature = temperature
        self.cache_duration = cache_duration
        self.retry_attempts = retry_attempts
        self.backoff_factor = backoff_factor
        
        # Initialize LLM for response formatting
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        
        self.llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            openai_api_key=api_key
        )
        
        # Get weather API key
        self.weather_api_key = os.getenv('OPENWEATHER_API_KEY')
        if not self.weather_api_key:
            logger.warning("OPENWEATHER_API_KEY not set - weather functionality will be limited")
        
        # Cache for weather data
        self._cache: Dict[str, Dict[str, Any]] = {}
        
        logger.info(
            f"WeatherAgent initialized with model={model}, "
            f"cache_duration={cache_duration}s"
        )
    
    def extract_location(self, query: str) -> Optional[str]:
        """
        Extract location from user query.
        
        Args:
            query: User query
            
        Returns:
            Location name or None
        """
        try:
            prompt = PromptTemplates.get_location_prompt(query)
            response = self.llm.invoke([HumanMessage(content=prompt)])
            location = response.content.strip()
            
            if location.lower() in ['unknown', 'none', 'not found', '']:
                return None
            
            # Sanitize location
            location = InputValidator.sanitize_location(location)
            logger.info(f"Extracted location: {location}")
            return location
            
        except Exception as e:
            logger.error(f"Failed to extract location: {e}")
            return None
    
    def get_weather_data(
        self,
        location: str
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch weather data from OpenWeatherMap API.
        
        Args:
            location: Location name
            
        Returns:
            Weather data dictionary or None
        """
        if not self.weather_api_key:
            logger.error("Weather API key not configured")
            return None
        
        # Check cache first
        cache_key = location.lower()
        if cache_key in self._cache:
            cached_data = self._cache[cache_key]
            if datetime.now() - cached_data['timestamp'] < timedelta(seconds=self.cache_duration):
                logger.info(f"Using cached weather data for {location}")
                return cached_data['data']
        
        # Fetch from API with retry logic
        url = "http://api.openweathermap.org/data/2.5/weather"
        params = {
            'q': location,
            'appid': self.weather_api_key,
            'units': 'metric'
        }
        
        for attempt in range(self.retry_attempts):
            try:
                response = requests.get(url, params=params, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    weather_data = self._parse_weather_response(data)
                    
                    # Cache the result
                    self._cache[cache_key] = {
                        'data': weather_data,
                        'timestamp': datetime.now()
                    }
                    
                    logger.info(f"Successfully fetched weather data for {location}")
                    return weather_data
                    
                elif response.status_code == 404:
                    logger.warning(f"Location not found: {location}")
                    return None
                    
                elif response.status_code == 401:
                    logger.error("Invalid API key")
                    return None
                    
                else:
                    logger.warning(
                        f"Weather API returned status {response.status_code}, "
                        f"attempt {attempt + 1}/{self.retry_attempts}"
                    )
                    
            except requests.exceptions.Timeout:
                logger.warning(f"Request timeout, attempt {attempt + 1}/{self.retry_attempts}")
                
            except requests.exceptions.RequestException as e:
                logger.warning(f"Request failed: {e}, attempt {attempt + 1}/{self.retry_attempts}")
            
            # Exponential backoff
            if attempt < self.retry_attempts - 1:
                sleep_time = self.backoff_factor ** attempt
                time.sleep(sleep_time)
        
        logger.error(f"Failed to fetch weather data after {self.retry_attempts} attempts")
        return None
    
    def _parse_weather_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse OpenWeatherMap API response.
        
        Args:
            data: Raw API response
            
        Returns:
            Parsed weather data
        """
        try:
            return {
                'location': data['name'],
                'country': data['sys']['country'],
                'temperature': round(data['main']['temp'], 1),
                'feels_like': round(data['main']['feels_like'], 1),
                'humidity': data['main']['humidity'],
                'wind_speed': round(data['wind']['speed'], 1),
                'conditions': data['weather'][0]['main'],
                'description': data['weather'][0]['description'],
                'icon': data['weather'][0]['icon']
            }
        except KeyError as e:
            logger.error(f"Failed to parse weather response: {e}")
            raise
    
    def format_weather_response(
        self,
        weather_data: Dict[str, Any]
    ) -> str:
        """
        Format weather data into user-friendly response.
        
        Args:
            weather_data: Parsed weather data
            
        Returns:
            Formatted response string
        """
        try:
            prompt = PromptTemplates.get_weather_response_prompt(weather_data)
            response = self.llm.invoke([HumanMessage(content=prompt)])
            return response.content.strip()
            
        except Exception as e:
            logger.error(f"Failed to format weather response: {e}")
            # Fallback to basic formatting
            return self._basic_weather_format(weather_data)
    
    def _basic_weather_format(self, weather_data: Dict[str, Any]) -> str:
        """
        Basic weather formatting fallback.
        
        Args:
            weather_data: Parsed weather data
            
        Returns:
            Formatted string
        """
        emoji_map = {
            'Clear': '☀️',
            'Clouds': '☁️',
            'Rain': '🌧️',
            'Drizzle': '🌦️',
            'Thunderstorm': '⛈️',
            'Snow': '❄️',
            'Mist': '🌫️',
            'Fog': '🌫️'
        }
        
        emoji = emoji_map.get(weather_data['conditions'], '🌤️')
        
        return f"""{emoji} Weather in {weather_data['location']}, {weather_data['country']}:

🌡️ Temperature: {weather_data['temperature']}°C (feels like {weather_data['feels_like']}°C)
🌤️ Conditions: {weather_data['description'].capitalize()}
💧 Humidity: {weather_data['humidity']}%
💨 Wind Speed: {weather_data['wind_speed']} m/s"""
    
    def process_query(self, query: str) -> str:
        """
        Process weather query end-to-end.
        
        Args:
            query: User query
            
        Returns:
            Weather response
        """
        # Extract location
        location = self.extract_location(query)
        
        if not location:
            return "I couldn't identify a location in your query. Please specify a city name, e.g., 'What's the weather in Paris?'"
        
        # Get weather data
        weather_data = self.get_weather_data(location)
        
        if not weather_data:
            return f"I couldn't find weather information for '{location}'. Please check the city name and try again."
        
        # Format response
        response = self.format_weather_response(weather_data)
        return response
    
    def clear_cache(self):
        """Clear the weather data cache."""
        self._cache.clear()
        logger.info("Weather cache cleared")
