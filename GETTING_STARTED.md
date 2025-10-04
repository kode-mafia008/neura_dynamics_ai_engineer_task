# Getting Started with AI Engineer Assignment

## 🎉 Welcome!

Your complete AI Engineer Assignment is ready! This guide will help you get started in minutes.

## 📋 What's Been Built

A production-ready **Agentic RAG Pipeline** with:
- ✅ 3 Specialized AI Agents (Decision, Weather, RAG)
- ✅ LangGraph Workflow Orchestration
- ✅ Qdrant Vector Database
- ✅ OpenAI LLM & Embeddings
- ✅ Streamlit Web Interface
- ✅ LangSmith Observability
- ✅ Comprehensive Testing
- ✅ Complete Documentation
- ✅ Docker Support

## 🚀 Quick Start (5 Minutes)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy the example file
cp .env.example .env

# Edit .env with your API keys
nano .env  # or use your favorite editor
```

**Required API Keys:**
- `OPENAI_API_KEY` - Get from https://platform.openai.com/api-keys
- `LANGSMITH_API_KEY` - Get from https://smith.langchain.com/
- `OPENWEATHER_API_KEY` - (Optional) Get from https://openweathermap.org/api

### Step 3: Verify Setup

```bash
python verify_setup.py
```

This will check:
- ✅ Environment variables
- ✅ Dependencies installed
- ✅ Project structure
- ✅ Core imports

### Step 4: Run the Application

```bash
streamlit run app.py
```

The app will open at: http://localhost:8501

### Step 5: Try It Out!

**Upload a PDF:**
1. Click "Upload PDF Document" in sidebar
2. Select any PDF file
3. Click "Process PDF"
4. Wait for confirmation

**Ask Questions:**
- Weather: "What's the weather in Paris?"
- Document: "Summarize the main points"
- General: "Hello" (will ask for clarification)

## 🧪 Run Tests

```bash
# Run all tests
pytest

# With coverage report
pytest --cov=src --cov-report=html

# View coverage
open htmlcov/index.html
```

## 🎬 Demo Mode

Run the interactive demo:

```bash
python demo.py
```

This will:
- Validate your setup
- Initialize all components
- Run sample queries
- Show example outputs

## 📚 Documentation Index

| Document | Purpose |
|----------|---------|
| `README.md` | Main documentation with architecture |
| `QUICKSTART.md` | 5-minute setup guide |
| `GETTING_STARTED.md` | This file |
| `PROJECT_SUMMARY.md` | Complete feature list |
| `DEPLOYMENT.md` | Deployment instructions |
| `LOOM_VIDEO_SCRIPT.md` | Video recording guide |
| `docs/architecture.md` | Technical architecture |
| `docs/langsmith_results.md` | Evaluation guide |

## 🐳 Docker Option

If you prefer Docker:

```bash
# Using docker-compose (recommended)
docker-compose up -d

# Or build manually
docker build -t ai-assistant .
docker run -p 8501:8501 --env-file .env ai-assistant
```

## 📊 LangSmith Dashboard

View traces and metrics:
1. Go to https://smith.langchain.com/
2. Navigate to project: `ai-engineer-assignment`
3. View traces from your queries
4. Check evaluation metrics

## 🔧 Configuration

Customize settings in `config/config.yaml`:
- LLM model and temperature
- Chunk size and overlap
- Top-k retrieval
- Cache duration
- UI settings

## 📁 Project Structure

```
ai-engineer-assignment/
├── app.py                    # Streamlit application
├── demo.py                   # Interactive demo
├── verify_setup.py          # Setup verification
├── config/                  # Configuration files
├── src/                     # Source code
│   ├── agents/             # AI agents
│   ├── graph/              # LangGraph workflow
│   ├── vector_store/       # Qdrant & embeddings
│   ├── utils/              # Utilities
│   └── evaluation/         # LangSmith eval
├── tests/                   # Test suite
├── docs/                    # Documentation
└── sample_data/            # Sample PDFs
```

## 🎯 Next Steps

### For Development
1. Add your PDF documents to `sample_data/`
2. Experiment with different queries
3. Check LangSmith traces
4. Adjust configuration as needed
5. Run tests to verify changes

### For Evaluation
1. Review `PROJECT_SUMMARY.md` for feature checklist
2. Check `docs/architecture.md` for technical details
3. Review `docs/langsmith_results.md` for evaluation metrics
4. Run `pytest --cov=src` for test coverage
5. Use `LOOM_VIDEO_SCRIPT.md` for video recording

### For Deployment
1. Review `DEPLOYMENT.md`
2. Set up production environment
3. Configure persistent Qdrant
4. Enable authentication
5. Set up monitoring

## 🆘 Troubleshooting

### "No module named 'src'"
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### "OPENAI_API_KEY not found"
```bash
# Make sure .env file exists
cat .env

# Load environment
source .env

# Or set directly
export OPENAI_API_KEY=your_key_here
```

### "Port 8501 already in use"
```bash
# Find and kill the process
lsof -i :8501
kill -9 <PID>
```

### Tests Failing
```bash
# Install test dependencies
pip install pytest pytest-cov pytest-asyncio

# Run with verbose output
pytest -v
```

## 💡 Tips

1. **API Keys**: Use real keys for full functionality
2. **PDF Files**: Start with small PDFs (<5MB)
3. **Queries**: Be specific for better results
4. **Caching**: Weather data cached for 30 minutes
5. **Costs**: Monitor token usage in LangSmith

## 📞 Support

Check these resources:
- README.md - Full documentation
- docs/ - Detailed guides
- tests/ - Usage examples
- Comments in code

## 🎓 Learning Resources

- [LangChain Docs](https://python.langchain.com/)
- [LangGraph Guide](https://langchain-ai.github.io/langgraph/)
- [LangSmith](https://smith.langchain.com/)
- [Qdrant Docs](https://qdrant.tech/documentation/)
- [Streamlit Docs](https://docs.streamlit.io/)

## ✅ Success Checklist

- [ ] Dependencies installed
- [ ] Environment configured
- [ ] Setup verified
- [ ] Tests passing
- [ ] Application running
- [ ] PDF uploaded
- [ ] Queries working
- [ ] LangSmith traces visible
- [ ] Documentation reviewed

## 🎉 You're Ready!

Everything is set up and ready to use. Start by running:

```bash
python verify_setup.py && python demo.py
```

Then launch the full application:

```bash
streamlit run app.py
```

Happy coding! 🚀
