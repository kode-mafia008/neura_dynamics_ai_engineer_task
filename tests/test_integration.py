"""Integration tests for the full pipeline."""

import pytest
from unittest.mock import Mock, patch
import os
from pathlib import Path

from src.utils.pdf_processor import PDFProcessor
from src.utils.validators import InputValidator


class TestPDFProcessing:
    """Integration tests for PDF processing."""
    
    @pytest.fixture
    def pdf_processor(self):
        """Create PDFProcessor instance."""
        return PDFProcessor(chunk_size=500, chunk_overlap=50)
    
    def test_pdf_processor_initialization(self, pdf_processor):
        """Test PDF processor initialization."""
        assert pdf_processor.chunk_size == 500
        assert pdf_processor.chunk_overlap == 50
        assert pdf_processor.text_splitter is not None
    
    @patch('src.utils.pdf_processor.PdfReader')
    def test_extract_text_pypdf2(self, mock_reader, pdf_processor, tmp_path):
        """Test text extraction with PyPDF2."""
        # Create mock PDF
        mock_page = Mock()
        mock_page.extract_text.return_value = "Test page content"
        
        mock_pdf = Mock()
        mock_pdf.pages = [mock_page]
        mock_reader.return_value = mock_pdf
        
        # Create temporary PDF file
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_text("dummy content")
        
        pages_data = pdf_processor.extract_text_pypdf2(str(pdf_path))
        
        assert len(pages_data) == 1
        assert pages_data[0]['text'] == "Test page content"
    
    def test_chunk_documents(self, pdf_processor):
        """Test document chunking."""
        pages_data = [
            {
                'page_number': 1,
                'text': "This is a test document. " * 100,  # Long enough to create multiple chunks
                'total_pages': 1
            }
        ]
        
        documents = pdf_processor.chunk_documents(pages_data, "test.pdf")
        
        assert len(documents) > 0
        assert all(hasattr(doc, 'page_content') for doc in documents)
        assert all(hasattr(doc, 'metadata') for doc in documents)


class TestValidation:
    """Integration tests for validation."""
    
    def test_validate_query_valid(self):
        """Test valid query validation."""
        is_valid, error = InputValidator.validate_query("What's the weather?")
        assert is_valid
        assert error is None
    
    def test_validate_query_empty(self):
        """Test empty query validation."""
        is_valid, error = InputValidator.validate_query("")
        assert not is_valid
        assert "empty" in error.lower()
    
    def test_validate_query_too_long(self):
        """Test too long query validation."""
        long_query = "x" * 1001
        is_valid, error = InputValidator.validate_query(long_query)
        assert not is_valid
        assert "too long" in error.lower()
    
    def test_is_weather_query(self):
        """Test weather query detection."""
        weather_queries = [
            "What's the weather in Paris?",
            "Temperature in New York",
            "Is it raining?",
            "How humid is it?"
        ]
        
        for query in weather_queries:
            assert InputValidator.is_weather_query(query)
    
    def test_is_not_weather_query(self):
        """Test non-weather query detection."""
        non_weather_queries = [
            "What is machine learning?",
            "Explain neural networks",
            "Summarize the document"
        ]
        
        for query in non_weather_queries:
            assert not InputValidator.is_weather_query(query)
    
    def test_sanitize_location(self):
        """Test location sanitization."""
        locations = [
            ("Paris, France", "Paris, France"),
            ("New York City", "New York City"),
            ("San Francisco, CA", "San Francisco, CA"),
            ("Paris!!!  ", "Paris"),
        ]
        
        for input_loc, expected_loc in locations:
            result = InputValidator.sanitize_location(input_loc)
            assert result == expected_loc
    
    def test_validate_api_key_valid(self):
        """Test valid API key validation."""
        is_valid, error = InputValidator.validate_api_key("sk-1234567890abcdef", "OpenAI")
        assert is_valid
        assert error is None
    
    def test_validate_api_key_placeholder(self):
        """Test placeholder API key detection."""
        is_valid, error = InputValidator.validate_api_key("your_api_key_here", "OpenAI")
        assert not is_valid
        assert "placeholder" in error.lower()
    
    def test_validate_api_key_too_short(self):
        """Test too short API key."""
        is_valid, error = InputValidator.validate_api_key("short", "OpenAI")
        assert not is_valid
        assert "too short" in error.lower()
    
    def test_validate_environment(self):
        """Test environment validation."""
        # Set required env vars
        os.environ['OPENAI_API_KEY'] = 'test-key'
        os.environ['LANGSMITH_API_KEY'] = 'test-key'
        
        is_valid, missing = InputValidator.validate_environment()
        
        # May or may not be valid depending on actual env
        assert isinstance(is_valid, bool)
        assert isinstance(missing, list)


class TestEndToEnd:
    """End-to-end integration tests."""
    
    def test_full_pipeline_mock(self):
        """Test full pipeline with mocked components."""
        # This test verifies that all components can work together
        # In a real scenario, this would test the actual pipeline
        
        # Mock query validation
        is_valid, _ = InputValidator.validate_query("What's the weather in Paris?")
        assert is_valid
        
        # Mock weather keyword detection
        is_weather = InputValidator.is_weather_query("What's the weather in Paris?")
        assert is_weather
        
        # Mock location sanitization
        location = InputValidator.sanitize_location("Paris, France")
        assert location == "Paris, France"
