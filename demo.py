"""Demo script for AI Engineer Assignment."""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import yaml

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.agents.decision_agent import DecisionAgent
from src.agents.weather_agent import WeatherAgent
from src.agents.rag_agent import RAGAgent
from src.vector_store.qdrant_client import QdrantVectorStore
from src.vector_store.embeddings import EmbeddingGenerator
from src.graph.workflow import create_workflow
from src.utils.validators import InputValidator

# Load environment
load_dotenv()

# Load config
with open("config/config.yaml", 'r') as f:
    config = yaml.safe_load(f)


def print_header(text):
    """Print formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")


def print_result(query, result):
    """Print formatted result."""
    print(f"Query: {query}")
    print(f"Intent: {result.get('intent', 'unknown')} (confidence: {result.get('confidence', 0):.2f})")
    print(f"Agent: {result.get('metadata', {}).get('agent_used', 'N/A')}")
    print(f"\nResponse:\n{result.get('final_response', 'No response')}")
    
    if result.get('retrieved_docs'):
        print(f"\n📚 Retrieved {len(result['retrieved_docs'])} documents")
    
    if result.get('error'):
        print(f"\n⚠️ Error: {result['error']}")
    
    print("\n" + "-" * 60)


def main():
    """Run demo."""
    print_header("AI Engineer Assignment - Demo")
    
    # Validate environment
    print("🔍 Validating environment...")
    is_valid, missing = InputValidator.validate_environment()
    
    if not is_valid:
        print(f"❌ Missing required environment variables: {', '.join(missing)}")
        print("\nPlease set up your .env file with required API keys:")
        print("  - OPENAI_API_KEY")
        print("  - LANGSMITH_API_KEY")
        print("  - OPENWEATHER_API_KEY (optional)")
        return
    
    print("✅ Environment validated\n")
    
    # Initialize components
    print("🚀 Initializing components...")
    
    try:
        # Embedding generator
        embedding_gen = EmbeddingGenerator(
            model=config['embeddings']['model'],
            dimension=config['embeddings']['dimension']
        )
        print(f"✅ Embedding generator initialized ({embedding_gen.get_dimension()}D)")
        
        # Vector store
        vector_store = QdrantVectorStore(
            collection_name=config['vector_store']['collection_name'],
            dimension=embedding_gen.get_dimension(),
            use_memory=True
        )
        print("✅ Vector store initialized (in-memory)")
        
        # Agents
        decision_agent = DecisionAgent(
            model=config['llm']['model'],
            temperature=config['llm']['temperature']
        )
        print("✅ Decision agent initialized")
        
        weather_agent = WeatherAgent(
            model=config['llm']['model'],
            temperature=config['llm']['temperature']
        )
        print("✅ Weather agent initialized")
        
        rag_agent = RAGAgent(
            vector_store=vector_store,
            embedding_generator=embedding_gen,
            model=config['llm']['model'],
            temperature=config['llm']['temperature']
        )
        print("✅ RAG agent initialized")
        
        # Workflow
        workflow = create_workflow(decision_agent, weather_agent, rag_agent)
        print("✅ Workflow created\n")
        
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        return
    
    # Demo queries
    print_header("Demo Queries")
    
    demo_queries = [
        "What's the weather in Paris?",
        "Is it raining in Tokyo?",
        "Tell me about machine learning",
        "Hello, how are you?"
    ]
    
    for query in demo_queries:
        print(f"\n🤔 Processing: {query}")
        
        try:
            result = workflow.process_query(query)
            print_result(query, result)
        except Exception as e:
            print(f"❌ Error: {e}\n")
    
    # Info
    print_header("Demo Complete")
    print("✨ The demo has completed successfully!")
    print("\nNext steps:")
    print("  1. Run the full application: streamlit run app.py")
    print("  2. Upload PDF documents for RAG functionality")
    print("  3. Check LangSmith dashboard for traces")
    print("  4. Run tests: pytest")
    print("\n📚 See README.md for more information\n")


if __name__ == "__main__":
    main()
