"""Streamlit application for AI Assistant."""

import streamlit as st
import logging
import os
import sys
from pathlib import Path
from datetime import datetime
import yaml
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.agents.decision_agent import DecisionAgent
from src.agents.weather_agent import WeatherAgent
from src.agents.rag_agent import RAGAgent
from src.vector_store.qdrant_client import QdrantVectorStore
from src.vector_store.embeddings import EmbeddingGenerator
from src.utils.pdf_processor import PDFProcessor
from src.utils.validators import InputValidator
from src.graph.workflow import create_workflow


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Load configuration
CONFIG_PATH = Path(__file__).parent / "config" / "config.yaml"
with open(CONFIG_PATH, 'r') as f:
    config = yaml.safe_load(f)


def initialize_session_state():
    """Initialize Streamlit session state."""
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'workflow' not in st.session_state:
        st.session_state.workflow = None
    
    if 'vector_store' not in st.session_state:
        st.session_state.vector_store = None
    
    if 'embedding_generator' not in st.session_state:
        st.session_state.embedding_generator = None
    
    if 'pdf_processor' not in st.session_state:
        st.session_state.pdf_processor = None
    
    if 'uploaded_documents' not in st.session_state:
        st.session_state.uploaded_documents = []
    
    if 'initialized' not in st.session_state:
        st.session_state.initialized = False


def initialize_components():
    """Initialize all components."""
    if st.session_state.initialized:
        return
    
    try:
        with st.spinner("Initializing AI components..."):
            # Validate environment
            is_valid, missing_vars = InputValidator.validate_environment()
            if not is_valid:
                st.error(f"Missing environment variables: {', '.join(missing_vars)}")
                st.info("Please copy .env.example to .env and fill in your API keys")
                st.stop()
            
            # Initialize embedding generator
            st.session_state.embedding_generator = EmbeddingGenerator(
                model=config['embeddings']['model'],
                dimension=config['embeddings']['dimension'],
                batch_size=config['embeddings']['batch_size']
            )
            
            # Initialize vector store
            st.session_state.vector_store = QdrantVectorStore(
                collection_name=config['vector_store']['collection_name'],
                dimension=st.session_state.embedding_generator.get_dimension(),
                use_memory=config['vector_store']['use_memory'],
                host=config['vector_store']['host'],
                port=config['vector_store']['port'],
                distance_metric=config['vector_store']['distance_metric']
            )
            
            # Initialize PDF processor
            st.session_state.pdf_processor = PDFProcessor(
                chunk_size=config['rag']['chunk_size'],
                chunk_overlap=config['rag']['chunk_overlap'],
                min_chunk_length=config['rag'].get('min_chunk_length', 50)
            )
            
            # Initialize agents
            decision_agent = DecisionAgent(
                model=config['llm']['model'],
                temperature=config['llm']['temperature'],
                confidence_threshold=config['agents']['decision']['confidence_threshold']
            )
            
            weather_agent = WeatherAgent(
                model=config['llm']['model'],
                temperature=config['llm']['temperature'],
                cache_duration=config['weather']['cache_duration'],
                retry_attempts=config['agents']['weather']['retry_attempts']
            )
            
            rag_agent = RAGAgent(
                vector_store=st.session_state.vector_store,
                embedding_generator=st.session_state.embedding_generator,
                model=config['llm']['model'],
                temperature=config['llm']['temperature'],
                top_k=config['rag']['top_k'],
                score_threshold=config['rag']['score_threshold'],
                max_chunks_per_query=config['agents']['rag']['max_chunks_per_query']
            )
            
            # Create workflow
            st.session_state.workflow = create_workflow(
                decision_agent=decision_agent,
                weather_agent=weather_agent,
                rag_agent=rag_agent
            )
            
            st.session_state.initialized = True
            logger.info("All components initialized successfully")
    
    except Exception as e:
        logger.error(f"Initialization failed: {e}")
        st.error(f"Failed to initialize components: {e}")
        st.stop()


def process_pdf_upload(uploaded_file):
    """Process uploaded PDF file."""
    try:
        # Save uploaded file temporarily
        temp_path = Path(f"/tmp/{uploaded_file.name}")
        with open(temp_path, 'wb') as f:
            f.write(uploaded_file.getbuffer())
        
        # Validate PDF
        is_valid, error_msg = InputValidator.validate_pdf_file(str(temp_path))
        if not is_valid:
            st.error(f"Invalid PDF: {error_msg}")
            return False
        
        with st.spinner(f"Processing {uploaded_file.name}..."):
            # Process PDF
            documents = st.session_state.pdf_processor.process_pdf(str(temp_path))
            
            if not documents:
                st.warning("No text could be extracted from the PDF")
                return False
            
            # Generate embeddings
            texts = [doc.page_content for doc in documents]
            embeddings = st.session_state.embedding_generator.embed_documents(texts)
            
            # Add to vector store
            num_added = st.session_state.vector_store.add_documents(documents, embeddings)
            
            # Update uploaded documents list
            st.session_state.uploaded_documents.append({
                'name': uploaded_file.name,
                'chunks': num_added,
                'timestamp': datetime.now()
            })
            
            st.success(f"✅ Processed {uploaded_file.name}: {num_added} chunks indexed")
            logger.info(f"Successfully processed {uploaded_file.name}")
            
            return True
    
    except Exception as e:
        logger.error(f"Failed to process PDF: {e}")
        st.error(f"Failed to process PDF: {e}")
        return False
    finally:
        # Clean up temp file
        if temp_path.exists():
            temp_path.unlink()


def display_chat_message(role: str, content: str, retrieved_docs=None):
    """Display a chat message."""
    with st.chat_message(role):
        st.markdown(content)
        
        # Display retrieved documents if available
        if retrieved_docs and len(retrieved_docs) > 0:
            with st.expander(f"📄 View Retrieved Documents ({len(retrieved_docs)})"):
                for idx, (doc, score) in enumerate(retrieved_docs, start=1):
                    st.markdown(f"**Document {idx}** (Score: {score:.3f})")
                    st.markdown(f"*Source: {doc.metadata.get('source', 'unknown')}, Page: {doc.metadata.get('page', '?')}*")
                    st.text(doc.page_content[:300] + "..." if len(doc.page_content) > 300 else doc.page_content)
                    st.markdown("---")


def main():
    """Main Streamlit application."""
    # Page configuration
    st.set_page_config(
        page_title=config['ui']['page_title'],
        page_icon=config['ui']['page_icon'],
        layout=config['ui']['layout']
    )
    
    # Initialize session state
    initialize_session_state()
    
    # Sidebar
    with st.sidebar:
        st.title("🤖 AI Assistant")
        st.markdown("---")
        
        # Document management
        st.subheader("📚 Document Management")
        
        # PDF Upload
        uploaded_file = st.file_uploader(
            "Upload PDF Document",
            type=['pdf'],
            help="Upload a PDF to enable document Q&A"
        )
        
        if uploaded_file is not None:
            if st.button("Process PDF"):
                process_pdf_upload(uploaded_file)
        
        # Display uploaded documents
        if st.session_state.uploaded_documents:
            st.markdown("**Uploaded Documents:**")
            for doc in st.session_state.uploaded_documents:
                st.markdown(f"- {doc['name']} ({doc['chunks']} chunks)")
        
        # Collection info
        if st.session_state.vector_store:
            info = st.session_state.vector_store.get_collection_info()
            st.info(f"📊 Total chunks in database: {info['points_count']}")
        
        st.markdown("---")
        
        # Settings
        st.subheader("⚙️ Settings")
        
        # Clear chat button
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.rerun()
        
        # Clear vector store button
        if st.button("🗑️ Clear All Documents"):
            if st.session_state.vector_store:
                st.session_state.vector_store.clear_collection()
                st.session_state.uploaded_documents = []
                st.success("All documents cleared")
                st.rerun()
        
        st.markdown("---")
        
        # Example queries
        st.subheader("💡 Example Queries")
        st.markdown("""
        **Weather queries:**
        - What's the weather in Paris?
        - Temperature in Tokyo
        - Is it raining in London?
        
        **Document queries:**
        - Summarize the main points
        - What does the document say about...?
        - Explain the concept of...
        """)
    
    # Main content
    st.title(config['ui']['page_title'])
    st.markdown("Ask me about weather or your documents!")
    
    # Initialize components
    initialize_components()
    
    # Display chat history
    for message in st.session_state.messages:
        display_chat_message(
            message["role"],
            message["content"],
            message.get("retrieved_docs")
        )
    
    # Chat input
    if prompt := st.chat_input("Ask me anything..."):
        # Validate query
        is_valid, error_msg = InputValidator.validate_query(prompt)
        if not is_valid:
            st.error(error_msg)
            return
        
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        display_chat_message("user", prompt)
        
        # Process query
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    # Run workflow
                    result = st.session_state.workflow.process_query(prompt)
                    
                    # Get response
                    response = result.get("final_response", "I couldn't process your query.")
                    retrieved_docs = result.get("retrieved_docs")
                    
                    # Display response
                    st.markdown(response)
                    
                    # Display retrieved documents if available
                    if retrieved_docs and len(retrieved_docs) > 0:
                        with st.expander(f"📄 View Retrieved Documents ({len(retrieved_docs)})"):
                            for idx, (doc, score) in enumerate(retrieved_docs, start=1):
                                st.markdown(f"**Document {idx}** (Score: {score:.3f})")
                                st.markdown(f"*Source: {doc.metadata.get('source', 'unknown')}, Page: {doc.metadata.get('page', '?')}*")
                                st.text(doc.page_content[:300] + "..." if len(doc.page_content) > 300 else doc.page_content)
                                st.markdown("---")
                    
                    # Add assistant message
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response,
                        "retrieved_docs": retrieved_docs
                    })
                    
                except Exception as e:
                    logger.error(f"Query processing failed: {e}")
                    error_msg = "I encountered an error while processing your query. Please try again."
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg
                    })


if __name__ == "__main__":
    main()
