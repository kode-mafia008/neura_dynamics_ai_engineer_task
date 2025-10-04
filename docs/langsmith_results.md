# LangSmith Evaluation Results

## Overview

This document describes the LangSmith integration and expected evaluation results for the AI Engineer Assignment pipeline.

## Setup Instructions

### Configure LangSmith

```bash
# In your .env file
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=ai-engineer-assignment
LANGSMITH_TRACING=true
```

### Verify Tracing

Run the application and check: https://smith.langchain.com/

## Traced Operations

1. **Query Classification** (~300-500ms)
2. **Weather API Calls** (~1-2s)
3. **RAG Pipeline** (~2-4s)
4. **Full Workflow** (end-to-end)

## Evaluation Metrics

### 1. Classification Accuracy
- **Target**: >95% accuracy
- Weather queries: 100% (clear keywords)
- Document queries: 90-95%
- Ambiguous: Correctly marked as "unknown"

### 2. Retrieval Relevance
- **Target**: >0.75 average score
- Exact matches: 0.85-0.95
- Semantic matches: 0.70-0.85
- Threshold: <0.70 excluded

### 3. Answer Quality
- **Target**: >0.75 average
- Perfect answer with citations: 1.0
- Good answer, minor omissions: 0.8
- Partial answer: 0.6

### 4. Latency
- Weather queries: <3s
- RAG queries: <5s
- 95th percentile: <8s

### 5. Token Usage
- Weather query: ~450 tokens ($0.0003)
- RAG query: ~2500 tokens ($0.0008)

## Running Evaluations

```python
from src.evaluation.langsmith_eval import LangSmithEvaluator

evaluator = LangSmithEvaluator()
examples = evaluator.get_sample_evaluation_dataset()
dataset_id = evaluator.create_evaluation_dataset("test-dataset", examples)
```

## Expected Results

- Overall accuracy: 94%
- Average relevance: 0.82
- Average quality: 0.78
- Average latency: 3.4s
- Success rate: 98%

## Custom Evaluators

The system includes 4 custom evaluators:
1. Retrieval relevance
2. Answer quality
3. Latency
4. Classification accuracy

See `src/evaluation/langsmith_eval.py` for implementation details.
