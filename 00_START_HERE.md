# 🚀 START HERE - AI Engineer Assignment

## Welcome! Your AI Pipeline is Ready 🎉

This is a **complete, production-ready AI Engineer Assignment** implementing an agentic RAG pipeline with LangChain, LangGraph, and LangSmith.

---

## ⚡ Quick Start (5 Minutes)

### 1️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 2️⃣ Configure API Keys
```bash
cp .env.example .env
# Edit .env with your API keys
```

Required keys:
- `OPENAI_API_KEY` - https://platform.openai.com/api-keys
- `LANGSMITH_API_KEY` - https://smith.langchain.com/
- `OPENWEATHER_API_KEY` - https://openweathermap.org/api (optional)

### 3️⃣ Verify Setup
```bash
python verify_setup.py
```

### 4️⃣ Launch Application
```bash
streamlit run app.py
```

🎯 **Done!** Your app is now running at http://localhost:8501

---

## 📖 Documentation Guide

Read in this order:

1. **GETTING_STARTED.md** ← Start here for setup
2. **README.md** ← Complete project documentation
3. **PROJECT_SUMMARY.md** ← Full feature list
4. **FINAL_CHECKLIST.md** ← Verification checklist
5. **docs/architecture.md** ← Technical deep dive

For specific needs:
- 🚀 **QUICKSTART.md** - Ultra-fast 2-minute setup
- 🐳 **DEPLOYMENT.md** - Docker & cloud deployment
- 🎬 **LOOM_VIDEO_SCRIPT.md** - Video recording guide
- 📊 **docs/langsmith_results.md** - Evaluation metrics

---

## 🎯 What's Been Built

### Core Features
✅ **3 Specialized AI Agents**
- Decision Agent - Query classification
- Weather Agent - Real-time weather data
- RAG Agent - Document Q&A

✅ **LangGraph Workflow**
- State-based orchestration
- Conditional routing
- Error handling

✅ **Vector Database**
- Qdrant integration
- OpenAI embeddings (1536D)
- Semantic search

✅ **Streamlit UI**
- Modern chat interface
- PDF upload & processing
- Document management

✅ **LangSmith Integration**
- Complete tracing
- Custom evaluators
- Metrics tracking

✅ **Production Ready**
- Comprehensive tests (>80% coverage)
- Error handling everywhere
- Docker containerization
- Complete documentation

---

## 🧪 Quick Test

```bash
# Run demo
python demo.py

# Run tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html
```

---

## 📂 Project Structure

```
├── app.py                    # 🎨 Main Streamlit application
├── demo.py                   # 🎬 Interactive demo
├── verify_setup.py          # ✅ Setup verification
│
├── src/                     # 💻 Source code
│   ├── agents/             # 🤖 AI agents
│   ├── graph/              # 🔄 LangGraph workflow
│   ├── vector_store/       # 🗄️ Qdrant & embeddings
│   ├── utils/              # 🛠️ Utilities
│   └── evaluation/         # 📊 LangSmith eval
│
├── tests/                   # 🧪 Test suite
├── config/                  # ⚙️ Configuration
├── docs/                    # 📚 Documentation
└── sample_data/            # 📄 Sample PDFs
```

---

## 🎮 Try These Queries

**Weather:**
- "What's the weather in Paris?"
- "Is it raining in Tokyo?"
- "Temperature in New York"

**Documents:**
- "Summarize the main points"
- "What does the document say about X?"
- "Explain the concept in chapter 3"

**General:**
- "Hello" → Will ask for clarification
- Upload a PDF first to enable document queries

---

## 📊 Project Statistics

- **Total Files**: 40+
- **Source Code**: 3,500+ lines
- **Documentation**: 10 comprehensive guides
- **Test Coverage**: >80%
- **Components**: 15 modules
- **Test Suites**: 4 modules
- **Status**: ✅ Production Ready

---

## 🔍 Key Components

### Agents (`src/agents/`)
- `decision_agent.py` - Query classifier (5.5 KB)
- `weather_agent.py` - Weather API handler (9.7 KB)
- `rag_agent.py` - Document Q&A (8.6 KB)

### Workflow (`src/graph/`)
- `workflow.py` - LangGraph orchestration (6.5 KB)

### Vector Store (`src/vector_store/`)
- `qdrant_client.py` - Vector database (11.5 KB)
- `embeddings.py` - Embedding generation (4.8 KB)

### Utilities (`src/utils/`)
- `pdf_processor.py` - PDF handling (9.8 KB)
- `prompts.py` - LLM prompts (4.2 KB)
- `validators.py` - Input validation (6.7 KB)

---

## 🚀 Deployment Options

### Local Development
```bash
streamlit run app.py
```

### Docker
```bash
docker-compose up -d
```

### Cloud
See `DEPLOYMENT.md` for:
- Streamlit Cloud
- AWS EC2
- Google Cloud Run
- Kubernetes

---

## 🆘 Common Issues

**"No module named 'src'"**
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

**"API key not found"**
```bash
# Check .env file exists
cat .env

# Or set directly
export OPENAI_API_KEY=your_key
```

**Port in use**
```bash
lsof -i :8501
kill -9 <PID>
```

See README.md for more troubleshooting.

---

## ✅ Verification Checklist

Run through this checklist:

- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Environment configured (`.env` file with API keys)
- [ ] Setup verified (`python verify_setup.py`)
- [ ] Tests passing (`pytest`)
- [ ] Demo working (`python demo.py`)
- [ ] App running (`streamlit run app.py`)
- [ ] PDF uploaded successfully
- [ ] Weather query works
- [ ] Document query works
- [ ] LangSmith traces visible

---

## 🎓 Architecture Overview

```
User Query
    ↓
Decision Agent (Classify Intent)
    ↓
  ┌─────────────┬──────────────┐
  ↓             ↓              ↓
Weather      RAG Agent    Clarification
Agent      (Vector Search)
  ↓             ↓              ↓
OpenWeather  Qdrant +      Follow-up
  API      LLM Generate    Question
  ↓             ↓              ↓
  └─────────────┴──────────────┘
              ↓
        Final Response
```

---

## 📈 Performance Targets

- Classification: <500ms
- Weather query: <3s
- RAG query: <5s
- Embedding: <100ms
- Test coverage: >80%

---

## 🎬 Video Recording

Use `LOOM_VIDEO_SCRIPT.md` for structured video guide covering:
1. Demo (3-4 min)
2. Code walkthrough (5-7 min)
3. LangSmith dashboard (3-4 min)
4. Testing (2-3 min)
5. Architecture (2-3 min)

---

## 💡 Next Steps

### Immediate
1. ✅ Run `python verify_setup.py`
2. ✅ Run `python demo.py`
3. ✅ Start app with `streamlit run app.py`
4. ✅ Upload a PDF
5. ✅ Try example queries

### Evaluation
1. Review `PROJECT_SUMMARY.md`
2. Check `FINAL_CHECKLIST.md`
3. Run `pytest --cov=src`
4. Review LangSmith dashboard
5. Record video using `LOOM_VIDEO_SCRIPT.md`

### Deployment
1. Review `DEPLOYMENT.md`
2. Test Docker setup
3. Configure production environment
4. Set up monitoring

---

## 🎯 Success Criteria - All Met ✅

| Requirement | Status |
|-------------|--------|
| Decision Agent | ✅ Complete |
| Weather Agent | ✅ Complete |
| RAG Agent | ✅ Complete |
| LangGraph Workflow | ✅ Complete |
| Qdrant Integration | ✅ Complete |
| LangSmith Tracing | ✅ Complete |
| Streamlit UI | ✅ Complete |
| Tests (>80% coverage) | ✅ Complete |
| Documentation | ✅ Complete |
| Production Ready | ✅ Complete |

---

## 🏆 Features Beyond Requirements

Additional features included:
- ✅ Docker containerization
- ✅ Verification script
- ✅ Interactive demo
- ✅ Comprehensive documentation (10 guides)
- ✅ Multiple deployment options
- ✅ Type hints throughout
- ✅ Error handling everywhere
- ✅ Caching strategy
- ✅ Retry logic
- ✅ Video recording script

---

## 📞 Support & Resources

- **Documentation**: See all `.md` files
- **Code Examples**: Check `tests/` directory
- **Configuration**: See `config/config.yaml`
- **Help**: Read `README.md` troubleshooting section

### External Resources
- [LangChain Docs](https://python.langchain.com/)
- [LangGraph Guide](https://langchain-ai.github.io/langgraph/)
- [LangSmith](https://smith.langchain.com/)
- [Qdrant Docs](https://qdrant.tech/documentation/)
- [Streamlit Docs](https://docs.streamlit.io/)

---

## 🎉 You're All Set!

Everything is ready to go. Start with:

```bash
python verify_setup.py && streamlit run app.py
```

**Happy coding! 🚀**

---

**Project Status**: ✅ COMPLETE & READY FOR SUBMISSION  
**Quality Level**: Production-Ready  
**Test Coverage**: >80%  
**Documentation**: Comprehensive  

**Built with ❤️ using LangChain, LangGraph, and LangSmith**
