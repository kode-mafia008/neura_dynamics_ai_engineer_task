# Loom Video Recording Script

## Total Duration: 15-20 minutes

---

## Part 1: Introduction & Demo (3-4 minutes)

### Opening (30 seconds)
"Hi! I'm presenting my solution for the AI Engineer Assignment - a production-ready agentic RAG pipeline using LangChain, LangGraph, and LangSmith."

### Quick Overview (1 minute)
"This system intelligently routes user queries between two capabilities:
1. Real-time weather data from OpenWeatherMap
2. Document-based Q&A using RAG from uploaded PDFs

The architecture uses three specialized agents orchestrated by LangGraph, with complete observability through LangSmith."

### Live Demo (2-3 minutes)

**Start Streamlit App**
```bash
streamlit run app.py
```

**Show UI Features:**
1. "Here's the Streamlit interface with a clean chat design"
2. "Let me upload a PDF document first..."
   - Click upload, select a PDF
   - Show processing indicator
   - Show success message with chunk count

3. "Now let's try different types of queries..."

**Weather Query:**
- Type: "What's the weather in Paris?"
- Point out:
  - Quick response
  - Natural formatting with emojis
  - Temperature, humidity, conditions

**Document Query:**
- Type: "What are the main topics in this document?"
- Point out:
  - Retrieved documents section (expand it)
  - Source citations with page numbers
  - Relevance scores
  - Generated answer

**Ambiguous Query:**
- Type: "Hello"
- Show clarification response

**Sidebar Features:**
- Point out uploaded documents list
- Total chunks in database
- Clear chat / Clear documents buttons

---

## Part 2: Code Walkthrough (5-7 minutes)

### Architecture Overview (1 minute)
"Let me show you the project structure..."

**Show directory tree:**
```bash
tree -L 2 -I '__pycache__|*.pyc'
```

"The code is organized into clear modules:
- `src/agents/` - Three specialized agents
- `src/graph/` - LangGraph workflow
- `src/vector_store/` - Qdrant and embeddings
- `src/utils/` - Supporting utilities
- Tests, docs, and config"

### Decision Agent (1.5 minutes)

**Open: `src/agents/decision_agent.py`**

"The Decision Agent classifies queries using a hybrid approach..."

**Show key parts:**
```python
def classify_query(self, query: str):
    # 1. Quick keyword detection
    if InputValidator.is_weather_query(query):
        # Verify with LLM
    
    # 2. LLM-based classification
    intent = self._llm_classify(query)
    
    # 3. Confidence scoring
    return intent, confidence
```

"It uses few-shot prompting with clear examples for accurate classification."

### Weather Agent (1 minute)

**Open: `src/agents/weather_agent.py`**

"The Weather Agent handles location extraction and API integration..."

**Highlight:**
- Location extraction with LLM
- OpenWeatherMap API calls
- Caching mechanism (30 minutes)
- Retry logic with exponential backoff
- Natural language formatting

### RAG Agent (1.5 minutes)

**Open: `src/agents/rag_agent.py`**

"The RAG Agent implements semantic search and answer generation..."

**Show workflow:**
```python
def process_query(self, query: str):
    # 1. Generate query embedding
    # 2. Search vector store (top-k)
    # 3. Prepare context from chunks
    # 4. Generate answer with LLM
    # 5. Add source citations
```

"It retrieves top-5 most relevant chunks, prepares context, and generates answers with proper citations."

### LangGraph Workflow (1.5 minutes)

**Open: `src/graph/workflow.py`**

"Here's where everything comes together with LangGraph..."

**Show state definition:**
```python
class AgentState(TypedDict):
    query: str
    intent: Literal["weather", "document", "unknown"]
    confidence: float
    # ... other fields
```

**Show graph structure:**
```python
workflow.add_node("decision", self._decision_node)
workflow.add_node("weather", self._weather_node)
workflow.add_node("rag", self._rag_node)

workflow.add_conditional_edges(
    "decision",
    self._route_query,
    {
        "weather": "weather",
        "document": "rag",
        "unknown": "clarification"
    }
)
```

"The workflow maintains state across nodes and routes based on the decision agent's classification."

### Vector Store (1 minute)

**Open: `src/vector_store/qdrant_client.py`**

"For vector storage, I'm using Qdrant with OpenAI embeddings..."

**Highlight:**
- In-memory mode for development
- Persistent mode for production
- Cosine similarity search
- Metadata filtering
- CRUD operations

---

## Part 3: LangSmith Dashboard (3-4 minutes)

### Navigate to LangSmith (30 seconds)
"Now let's look at observability with LangSmith..."

**Open browser:**
- Go to https://smith.langchain.com/
- Navigate to project: "ai-engineer-assignment"

### Show Traces (2 minutes)

**Select recent traces:**

"Here you can see all the traces from our queries..."

**Click on a weather query trace:**
- Show the full execution flow
- Point out: Decision → Weather Agent → Response
- Show latency for each step
- Show token usage
- Show input/output at each step

**Click on a RAG query trace:**
- Show: Decision → RAG Agent → Vector Search → LLM Generation
- Point out the embedding generation step
- Show retrieved documents
- Show context preparation
- Show final answer generation

### Metrics & Evaluation (1-1.5 minutes)

**Show evaluation metrics:**
"I've implemented custom evaluators for:
1. Classification accuracy
2. Retrieval relevance
3. Answer quality
4. Latency tracking"

**Show the evaluation dataset:**
```python
# Show code or results
evaluator.get_sample_evaluation_dataset()
```

"These metrics help monitor system performance and identify areas for improvement."

---

## Part 4: Testing & Code Quality (2-3 minutes)

### Run Tests (1.5 minutes)

**Terminal:**
```bash
pytest -v
```

"I've written comprehensive tests covering:
- Unit tests for each agent
- Vector store operations
- Workflow execution
- Integration tests"

**Show test coverage:**
```bash
pytest --cov=src --cov-report=term-missing
```

"The test suite achieves over 80% code coverage with mocked external dependencies."

### Code Quality (1 minute)

**Show examples:**

"The codebase follows best practices:
- Type hints throughout
- Comprehensive docstrings
- PEP 8 compliance
- Structured logging
- Error handling"

**Show example:**
```python
def retrieve_relevant_docs(
    self,
    query: str,
    filter_source: Optional[str] = None
) -> List[Tuple[Document, float]]:
    """
    Retrieve relevant documents for a query.
    
    Args:
        query: User query
        filter_source: Optional source filename to filter by
        
    Returns:
        List of (Document, score) tuples
    """
```

---

## Part 5: Architecture & Design Decisions (2-3 minutes)

### Key Design Decisions (2 minutes)

"Let me explain some key architectural decisions..."

**1. Hybrid Classification (30 seconds)**
"I use both keyword detection and LLM classification. Keywords give instant results for obvious weather queries, while LLM handles ambiguous cases."

**2. Chunking Strategy (30 seconds)**
"I chose 800-token chunks with 150-token overlap. This balances:
- Enough context per chunk
- Prevents information loss at boundaries
- Optimal for embedding size"

**3. Caching Strategy (30 seconds)**
"Weather data is cached for 30 minutes to:
- Reduce API calls
- Improve response time
- Stay within rate limits
- Still provide fresh data"

**4. Error Handling (30 seconds)**
"Every component has:
- Input validation
- Retry logic for APIs
- Graceful degradation
- User-friendly error messages"

### Production Readiness (1 minute)

"The system is production-ready with:
- Docker containerization
- Environment-based configuration
- Comprehensive logging
- Health checks
- Scalability considerations"

**Show briefly:**
- `Dockerfile`
- `docker-compose.yml`
- `config/config.yaml`

---

## Part 6: Additional Features & Conclusion (1-2 minutes)

### Bonus Features (1 minute)

"I've added several bonus features:
1. **Verification script** - Checks setup before running
2. **Demo script** - Interactive command-line demo
3. **Docker support** - One-command deployment
4. **Comprehensive docs** - README, architecture guide, deployment guide
5. **Multiple test suites** - Unit, integration, end-to-end"

**Quick demo:**
```bash
python verify_setup.py
```

### Conclusion (30 seconds)

"To summarize, this project delivers:
- ✅ Intelligent query routing with three specialized agents
- ✅ Complete RAG pipeline with semantic search
- ✅ Real-time weather integration
- ✅ Full LangSmith observability
- ✅ Production-ready code with tests and documentation
- ✅ Modern Streamlit UI
- ✅ Docker deployment ready"

"Thank you for watching! All code and documentation are in the repository, including setup guides and deployment instructions."

---

## Recording Tips

### Before Recording:
1. ✅ Set up environment with valid API keys
2. ✅ Have a sample PDF ready to upload
3. ✅ Clear browser cache/history for clean demo
4. ✅ Close unnecessary applications
5. ✅ Test run the entire flow once
6. ✅ Prepare LangSmith dashboard with some traces
7. ✅ Have code editor ready with files open

### During Recording:
- Speak clearly and at moderate pace
- Use Cmd+Shift+4 for screenshots if needed
- Pause briefly between sections
- Show cursor movements clearly
- Zoom in on important code sections
- Keep browser tabs organized

### Camera/Screen Settings:
- 1080p resolution minimum
- Show full screen for demos
- Show specific files for code walkthrough
- Use split screen for side-by-side comparisons

### Sections Timing:
- Part 1 (Demo): 3-4 min
- Part 2 (Code): 5-7 min
- Part 3 (LangSmith): 3-4 min
- Part 4 (Tests): 2-3 min
- Part 5 (Architecture): 2-3 min
- Part 6 (Conclusion): 1-2 min
- **Total: 16-23 min** (aim for 15-20)

---

## Quick Commands Reference

```bash
# Start app
streamlit run app.py

# Run tests
pytest -v
pytest --cov=src

# Run demo
python demo.py

# Verify setup
python verify_setup.py

# Docker
docker-compose up -d

# Directory tree
tree -L 2 -I '__pycache__'
```

---

Good luck with your recording!
