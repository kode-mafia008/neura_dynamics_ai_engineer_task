# AI Engineer Assignment - Agentic RAG Pipeline

A production-ready AI pipeline demonstrating agentic RAG capabilities using LangChain, LangGraph, and LangSmith. The system intelligently routes user queries to either fetch real-time weather data or answer questions from PDF documents.

## 🎯 Features

- **🤖 Intelligent Query Routing**: Automatically classifies queries as weather-related or document-based
- **🌤️ Real-Time Weather Data**: Fetches current weather information using OpenWeatherMap API
- **📚 Document Q&A**: RAG-based question answering from uploaded PDF documents
- **🔍 Vector Search**: Qdrant vector database for efficient semantic search
- **📊 LangSmith Integration**: Complete observability and evaluation metrics
- **🎨 Modern UI**: Beautiful Streamlit interface with chat history and document management
- **✅ Comprehensive Testing**: Full test suite with >80% code coverage
- **🔄 Production Ready**: Error handling, logging, caching, and retry logic

## 🏗️ Architecture

```mermaid
graph TD
    A[User Query] --> B[Decision Agent]
    B -->|Weather Intent| C[Weather Agent]
    B -->|Document Intent| D[RAG Agent]
    B -->|Unclear| E[Clarification]
    
    C --> F[OpenWeatherMap API]
    F --> G[Format Response]
    
    D --> H[Vector Store Query]
    H --> I[Qdrant Database]
    I --> J[Retrieve Docs]
    J --> K[LLM Generation]
    
    G --> L[Final Response]
    K --> L
    E --> L
    
    style B fill:#e1f5ff
    style C fill:#fff4e6
    style D fill:#f3e5f5
    style I fill:#e8f5e9
```

### Component Overview

- **Decision Agent**: LLM-based classifier for intent detection
- **Weather Agent**: Handles weather queries with location extraction and API integration
- **RAG Agent**: Document retrieval and answer generation
- **Vector Store**: Qdrant for semantic search
- **LangGraph Workflow**: Orchestrates agent collaboration
- **LangSmith**: Tracing, evaluation, and monitoring

## 📋 Prerequisites

- Python 3.10 or higher
- OpenAI API key
- OpenWeatherMap API key (for weather functionality)
- LangSmith API key (for observability)

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd ai-engineer-assignment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENWEATHER_API_KEY=your_openweather_api_key_here
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT=ai-engineer-assignment
LANGSMITH_TRACING=true
```

### 3. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

## 📖 Usage Guide

### Uploading Documents

1. Click on the **"Upload PDF Document"** button in the sidebar
2. Select a PDF file (max 10MB)
3. Click **"Process PDF"** to index the document
4. Wait for confirmation that the document has been processed

### Asking Questions

**Weather Queries:**
```
- What's the weather in Paris?
- How hot is it in Dubai?
- Is it raining in London?
- Temperature in Tokyo
```

**Document Queries:**
```
- What is the main concept discussed?
- Summarize chapter 3
- Explain the methodology
- What does the document say about [topic]?
```

### Chat Management

- **Clear Chat**: Removes conversation history
- **Clear All Documents**: Deletes all indexed documents from vector store
- **View Retrieved Documents**: Expand to see source documents for RAG answers

## 🧪 Running Tests

### Run All Tests

```bash
pytest
```

### Run with Coverage

```bash
pytest --cov=src --cov-report=html
```

View coverage report: `open htmlcov/index.html`

### Run Specific Test Categories

```bash
# Unit tests only
pytest tests/test_agents.py

# Integration tests
pytest tests/test_integration.py

# Verbose output
pytest -v
```

## 📊 LangSmith Evaluation

### View Traces

1. Go to [LangSmith Dashboard](https://smith.langchain.com/)
2. Select your project: `ai-engineer-assignment`
3. View traces for each query execution

### Key Metrics Tracked

- **Query Classification Accuracy**: Intent detection correctness
- **Retrieval Relevance**: Quality of retrieved documents
- **Answer Quality**: Completeness and accuracy of generated answers
- **Latency**: End-to-end response time
- **Token Usage**: Cost monitoring

### Running Evaluation

```python
from src.evaluation.langsmith_eval import LangSmithEvaluator

evaluator = LangSmithEvaluator()
examples = evaluator.get_sample_evaluation_dataset()
dataset_id = evaluator.create_evaluation_dataset("test-dataset", examples)
```

## 🏗️ Project Structure

```
ai-engineer-assignment/
├── config/
│   └── config.yaml              # Configuration settings
├── src/
│   ├── agents/
│   │   ├── decision_agent.py    # Query classification
│   │   ├── weather_agent.py     # Weather API integration
│   │   └── rag_agent.py         # Document Q&A
│   ├── graph/
│   │   └── workflow.py          # LangGraph workflow
│   ├── vector_store/
│   │   ├── qdrant_client.py     # Vector database
│   │   └── embeddings.py        # Embedding generation
│   ├── utils/
│   │   ├── pdf_processor.py     # PDF parsing & chunking
│   │   ├── prompts.py           # LLM prompts
│   │   └── validators.py        # Input validation
│   └── evaluation/
│       └── langsmith_eval.py    # Evaluation metrics
├── tests/                       # Comprehensive test suite
├── app.py                       # Streamlit application
├── requirements.txt             # Dependencies
└── README.md                    # This file
```

## 🔧 Configuration

Edit `config/config.yaml` to customize:

- **LLM Settings**: Model, temperature, max tokens
- **RAG Parameters**: Chunk size, overlap, top-k retrieval
- **Vector Store**: Distance metric, collection name
- **UI Settings**: Page title, layout, upload limits

## 🐛 Troubleshooting

### Common Issues

**"OPENAI_API_KEY not found"**
- Ensure `.env` file exists and contains valid API keys
- Run `source .env` or restart your terminal

**"No module named 'src'"**
- Make sure you're in the project root directory
- Try: `export PYTHONPATH="${PYTHONPATH}:$(pwd)"`

**"Failed to initialize Qdrant"**
- Using in-memory mode by default (no setup needed)
- For persistent storage, install Docker and run Qdrant container

**PDF Upload Fails**
- Check file size (max 10MB)
- Ensure PDF is not encrypted or corrupted
- Try a different PDF file

**Weather API Errors**
- Verify OpenWeatherMap API key is valid
- Check location spelling
- Free tier has rate limits (60 calls/minute)

## 📈 Performance Optimization

### Caching Strategy

- Weather data cached for 30 minutes
- Embedding generation batched (100 docs/batch)
- Vector search uses score thresholds to filter irrelevant results

### Scaling Considerations

- Use persistent Qdrant (Docker) for production
- Implement Redis for distributed caching
- Add rate limiting for API endpoints
- Consider async processing for large PDFs

## 🔐 Security Best Practices

- ✅ API keys stored in environment variables
- ✅ Input validation for all user inputs
- ✅ File size limits on uploads
- ✅ Sanitization of location queries
- ⚠️ Add authentication for production deployment
- ⚠️ Implement HTTPS for API communication

## 🚦 API Rate Limits

### OpenAI
- GPT-4: 10,000 tokens/min (tier 1)
- Embeddings: 3,000,000 tokens/min

### OpenWeatherMap
- Free tier: 60 calls/minute, 1,000,000 calls/month
- Consider upgrading for production use

## 📝 Code Quality

### Style Guide
- Follows PEP 8
- Type hints throughout
- Google-style docstrings
- Maximum line length: 100 characters

### Testing Standards
- >80% code coverage
- Unit tests for all agents
- Integration tests for workflows
- Mock external API calls

### Logging
- Structured logging with appropriate levels
- Log files: `app.log`
- Trace all LLM calls via LangSmith

## 🔄 CI/CD (Recommended)

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: pytest --cov=src
```

## 🎯 Future Enhancements

- [ ] Support for multiple LLM providers (Anthropic, Cohere)
- [ ] Conversation memory for follow-up questions
- [ ] Support for DOCX, TXT, CSV documents
- [ ] Multi-document comparison mode
- [ ] User feedback mechanism (thumbs up/down)
- [ ] Export vector database functionality
- [ ] CLI interface
- [ ] Docker containerization
- [ ] Kubernetes deployment configs
- [ ] Advanced reranking for retrieval

## 📚 Additional Resources

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Guide](https://langchain-ai.github.io/langgraph/)
- [LangSmith Platform](https://smith.langchain.com/)
- [Qdrant Documentation](https://qdrant.tech/documentation/)
- [Streamlit Docs](https://docs.streamlit.io/)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes with tests
4. Run tests: `pytest`
5. Commit: `git commit -am 'Add feature'`
6. Push: `git push origin feature-name`
7. Create Pull Request

## 📄 License

MIT License - see LICENSE file for details

## 👤 Author

AI Engineer Assignment - Neura Dynamics

## 🙏 Acknowledgments

- LangChain team for the excellent framework
- OpenAI for GPT and embedding models
- Qdrant team for the vector database
- Streamlit for the UI framework

---

**Built with ❤️ using LangChain, LangGraph, and LangSmith**
