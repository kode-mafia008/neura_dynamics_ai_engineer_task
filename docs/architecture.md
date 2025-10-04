# System Architecture

## Overview

This document describes the technical architecture of the AI Engineer Assignment - an agentic RAG pipeline that intelligently routes queries between weather data retrieval and document-based question answering.

## High-Level Architecture

### Components

1. **User Interface Layer**
   - Streamlit web application
   - Chat interface with message history
   - PDF upload and management
   - Real-time status indicators

2. **Orchestration Layer**
   - LangGraph workflow engine
   - State management
   - Agent coordination
   - Error handling and recovery

3. **Agent Layer**
   - Decision Agent (query classification)
   - Weather Agent (API integration)
   - RAG Agent (document retrieval & generation)

4. **Data Layer**
   - Qdrant vector database
   - OpenAI embeddings
   - PDF document storage
   - Weather data cache

5. **Observability Layer**
   - LangSmith tracing
   - Logging infrastructure
   - Metrics collection
   - Evaluation framework

## Data Flow

### Query Processing Pipeline

```
1. User submits query
2. Input validation
3. Decision Agent classifies intent
4. Route to appropriate handler:
   - Weather Agent → OpenWeatherMap API → Format response
   - RAG Agent → Vector search → Retrieve docs → Generate answer
   - Clarification → Generate follow-up question
5. Return formatted response
6. Log trace to LangSmith
```

### Document Ingestion Pipeline

```
1. User uploads PDF
2. Validate file (type, size, integrity)
3. Extract text (pdfplumber/PyPDF2)
4. Split into chunks (RecursiveCharacterTextSplitter)
5. Generate embeddings (OpenAI)
6. Store in Qdrant vector database
7. Update document registry
```

## Agent Architecture

### Decision Agent

**Purpose**: Classify user queries and route to appropriate handler

**Input**: Raw user query string

**Output**: (intent, confidence) tuple

**Process**:
1. Keyword-based quick detection
2. LLM-based classification using few-shot prompting
3. Confidence scoring
4. Routing decision

**Prompts**:
- Classification prompt with examples
- Intent categories: weather, document, unknown

### Weather Agent

**Purpose**: Fetch and format weather data

**Input**: User query with location

**Output**: Formatted weather response

**Process**:
1. Extract location using LLM
2. Query OpenWeatherMap API
3. Parse and cache response
4. Format using LLM for natural language
5. Add emoji and user-friendly presentation

**Features**:
- Retry logic with exponential backoff
- Response caching (30 minutes)
- Error handling for invalid locations
- Rate limit management

### RAG Agent

**Purpose**: Answer questions from documents

**Input**: User query

**Output**: Generated answer with citations

**Process**:
1. Generate query embedding
2. Search vector store (top-k similarity)
3. Filter by score threshold
4. Prepare context from retrieved chunks
5. Generate answer using LLM
6. Add source citations

**Features**:
- Hybrid search capability
- Source attribution with page numbers
- Configurable retrieval parameters
- Multi-document support

## LangGraph Workflow

### State Definition

```python
class AgentState(TypedDict):
    query: str
    intent: Literal["weather", "document", "unknown"]
    confidence: float
    weather_data: Optional[Dict[str, Any]]
    retrieved_docs: Optional[List[tuple]]
    final_response: str
    error: Optional[str]
    metadata: Dict[str, Any]
```

### Graph Structure

```
START → Decision Node → Route
                        ├─→ Weather Node → END
                        ├─→ RAG Node → END
                        └─→ Clarification Node → END
```

### Node Functions

1. **Decision Node**: Classifies query and updates state
2. **Weather Node**: Processes weather queries
3. **RAG Node**: Processes document queries
4. **Clarification Node**: Handles ambiguous queries

### Routing Logic

```python
def route_query(state):
    if state['confidence'] < 0.8:
        return "unknown"
    return state['intent']  # "weather" or "document"
```

## Vector Store Architecture

### Qdrant Configuration

- **Collection**: Single collection for all documents
- **Dimension**: 1536 (OpenAI text-embedding-3-small)
- **Distance Metric**: Cosine similarity
- **Storage**: In-memory (development) or persistent (production)

### Document Schema

```python
{
    "id": int,
    "vector": List[float],  # 1536-dimensional
    "payload": {
        "text": str,
        "source": str,
        "page": int,
        "chunk_index": int,
        "doc_id": str
    }
}
```

### Search Strategy

1. Convert query to embedding
2. Cosine similarity search
3. Filter by threshold (default: 0.7)
4. Return top-k results (default: 5)
5. Include metadata for citations

## PDF Processing

### Text Extraction

- **Primary**: pdfplumber (better quality)
- **Fallback**: PyPDF2 (wider compatibility)

### Chunking Strategy

- **Algorithm**: RecursiveCharacterTextSplitter
- **Chunk Size**: 800 tokens
- **Overlap**: 150 tokens
- **Separators**: `["\n\n", "\n", ". ", " ", ""]`

### Rationale

- 800 tokens balances context vs granularity
- 150 token overlap prevents information loss at boundaries
- Hierarchical separators respect document structure

## Embedding Strategy

### Model Selection

**OpenAI text-embedding-3-small**:
- Dimension: 1536 (configurable)
- Cost-effective
- High quality for semantic search
- Fast generation

### Batch Processing

- Process in batches of 100
- Reduces API calls
- Better throughput
- Error isolation

## Prompt Engineering

### Classification Prompt

Uses few-shot learning with clear examples:
```
- "What's the weather in Paris?" → weather
- "Tell me about machine learning" → document
- "Hello" → unknown
```

### RAG Prompt

Structured prompt with:
1. System instructions
2. Context from retrieved documents
3. User question
4. Output format guidance

### Response Formatting

Templates for consistent, user-friendly responses with emoji and structure.

## Error Handling

### Levels

1. **Input Validation**: Catch bad inputs early
2. **API Errors**: Retry with backoff
3. **Processing Errors**: Graceful degradation
4. **User Feedback**: Clear error messages

### Recovery Strategies

- Retry logic for transient failures
- Fallback to alternative methods
- Cached data when available
- User-friendly error messages

## Caching Strategy

### Weather Data Cache

- **Duration**: 30 minutes
- **Key**: Lowercase location name
- **Invalidation**: Time-based

### Benefits

- Reduces API calls
- Faster responses
- Cost savings
- Rate limit management

## Observability

### LangSmith Integration

**Traced Operations**:
- All LLM calls
- Agent decisions
- Retrieval operations
- Full workflow execution

**Metrics**:
- Latency per component
- Token usage and costs
- Classification accuracy
- Retrieval relevance
- Answer quality

### Logging

**Levels**:
- DEBUG: Detailed traces
- INFO: Key operations
- WARNING: Recoverable issues
- ERROR: Failures requiring attention

**Structured Logging**:
```python
logger.info(
    f"Query classified as '{intent}' with confidence {confidence:.2f}"
)
```

## Security Considerations

### API Key Management

- Environment variables only
- Never commit to version control
- Validate on startup

### Input Sanitization

- Validate all user inputs
- Sanitize location queries
- Check file types and sizes
- Limit query length

### Rate Limiting

- Implement request throttling
- Monitor API usage
- Circuit breaker pattern

## Performance Optimization

### Response Time Targets

- Query classification: <500ms
- Weather retrieval: <2s
- RAG retrieval: <1s
- Answer generation: <3s
- **Total**: <5s end-to-end

### Optimization Techniques

1. **Caching**: Weather data, embeddings
2. **Batching**: Embedding generation
3. **Async Processing**: I/O operations
4. **Score Thresholding**: Filter irrelevant results
5. **Connection Pooling**: Reuse connections

## Scalability Considerations

### Current Limitations

- In-memory vector store
- Single-instance Streamlit
- Synchronous processing

### Production Scaling

1. **Horizontal Scaling**:
   - Deploy Qdrant cluster
   - Load balance Streamlit instances
   - Redis for distributed cache

2. **Vertical Scaling**:
   - Increase vector store capacity
   - Optimize chunk processing
   - GPU acceleration for embeddings

3. **Async Architecture**:
   - Message queue for PDF processing
   - Background workers
   - WebSocket for real-time updates

## Testing Strategy

### Unit Tests

- Test individual agent functions
- Mock external dependencies
- Assert expected outputs

### Integration Tests

- Test agent interactions
- Test workflow execution
- Test database operations

### End-to-End Tests

- Test full pipeline
- Test UI interactions
- Test error scenarios

### Coverage Goals

- Minimum: 80%
- Target: 90%
- Critical paths: 100%

## Deployment Architecture

### Development

```
Local Machine
├── Streamlit (localhost:8501)
├── Qdrant (in-memory)
└── Python 3.10+
```

### Production (Recommended)

```
Cloud Infrastructure
├── Application Tier
│   ├── Streamlit (containerized)
│   ├── Load Balancer
│   └── Auto-scaling
├── Data Tier
│   ├── Qdrant (persistent)
│   ├── Redis Cache
│   └── PostgreSQL (metadata)
└── Monitoring
    ├── LangSmith
    ├── Prometheus
    └── Grafana
```

## Technology Stack

- **Framework**: LangChain, LangGraph
- **LLM**: OpenAI GPT-4-mini
- **Embeddings**: OpenAI text-embedding-3-small
- **Vector DB**: Qdrant
- **UI**: Streamlit
- **Testing**: pytest
- **Observability**: LangSmith
- **APIs**: OpenWeatherMap

## References

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Qdrant Guide](https://qdrant.tech/documentation/)
- [RAG Best Practices](https://www.pinecone.io/learn/retrieval-augmented-generation/)
