"""RAG agent for document-based question answering."""

import logging
from typing import List, Dict, Any, Optional, Tuple
import os

from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage
from langchain.docstore.document import Document

from ..vector_store.qdrant_client import QdrantVectorStore
from ..vector_store.embeddings import EmbeddingGenerator
from ..utils.prompts import PromptTemplates


logger = logging.getLogger(__name__)


class RAGAgent:
    """Handles document-based question answering using RAG."""
    
    def __init__(
        self,
        vector_store: QdrantVectorStore,
        embedding_generator: EmbeddingGenerator,
        model: str = "gpt-4o-mini",
        temperature: float = 0.7,
        top_k: int = 5,
        score_threshold: float = 0.7,
        max_chunks_per_query: int = 10
    ):
        """
        Initialize RAG agent.
        
        Args:
            vector_store: Qdrant vector store instance
            embedding_generator: Embedding generator instance
            model: LLM model for answer generation
            temperature: Temperature for generation
            top_k: Number of documents to retrieve
            score_threshold: Minimum similarity score
            max_chunks_per_query: Maximum chunks to use for context
        """
        self.vector_store = vector_store
        self.embedding_generator = embedding_generator
        self.model = model
        self.temperature = temperature
        self.top_k = top_k
        self.score_threshold = score_threshold
        self.max_chunks_per_query = max_chunks_per_query
        
        # Initialize LLM
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        
        self.llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            openai_api_key=api_key
        )
        
        logger.info(
            f"RAGAgent initialized with model={model}, "
            f"top_k={top_k}, score_threshold={score_threshold}"
        )
    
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
        try:
            # Generate query embedding
            query_embedding = self.embedding_generator.embed_query(query)
            
            # Build filter if source specified
            filter_dict = None
            if filter_source:
                filter_dict = {"source": filter_source}
            
            # Search vector store
            results = self.vector_store.search(
                query_embedding=query_embedding,
                top_k=self.top_k,
                score_threshold=self.score_threshold,
                filter_dict=filter_dict
            )
            
            logger.info(
                f"Retrieved {len(results)} relevant documents for query "
                f"(filter_source={filter_source})"
            )
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to retrieve documents: {e}")
            return []
    
    def generate_answer(
        self,
        query: str,
        retrieved_docs: List[Tuple[Document, float]]
    ) -> str:
        """
        Generate answer using retrieved documents.
        
        Args:
            query: User query
            retrieved_docs: List of (Document, score) tuples
            
        Returns:
            Generated answer
        """
        if not retrieved_docs:
            return "I don't have any relevant documents to answer your question. Please upload some documents first."
        
        try:
            # Prepare context from retrieved documents
            context = self._prepare_context(retrieved_docs)
            
            # Generate answer using LLM
            prompt = PromptTemplates.get_rag_prompt(context, query)
            response = self.llm.invoke([HumanMessage(content=prompt)])
            
            answer = response.content.strip()
            
            # Add source citations
            answer_with_citations = self._add_citations(answer, retrieved_docs)
            
            logger.info("Successfully generated answer from retrieved documents")
            return answer_with_citations
            
        except Exception as e:
            logger.error(f"Failed to generate answer: {e}")
            return "I encountered an error while generating the answer. Please try again."
    
    def _prepare_context(
        self,
        retrieved_docs: List[Tuple[Document, float]]
    ) -> str:
        """
        Prepare context string from retrieved documents.
        
        Args:
            retrieved_docs: List of (Document, score) tuples
            
        Returns:
            Formatted context string
        """
        # Limit number of chunks
        docs_to_use = retrieved_docs[:self.max_chunks_per_query]
        
        context_parts = []
        for idx, (doc, score) in enumerate(docs_to_use, start=1):
            source = doc.metadata.get('source', 'unknown')
            page = doc.metadata.get('page', '?')
            
            context_parts.append(
                f"[Source {idx}: {source}, Page {page}, Relevance: {score:.2f}]\n"
                f"{doc.page_content}\n"
            )
        
        return "\n---\n".join(context_parts)
    
    def _add_citations(
        self,
        answer: str,
        retrieved_docs: List[Tuple[Document, float]]
    ) -> str:
        """
        Add source citations to the answer.
        
        Args:
            answer: Generated answer
            retrieved_docs: List of (Document, score) tuples
            
        Returns:
            Answer with citations
        """
        if not retrieved_docs:
            return answer
        
        # Get unique sources
        sources = {}
        for doc, score in retrieved_docs:
            source = doc.metadata.get('source', 'unknown')
            page = doc.metadata.get('page', '?')
            
            if source not in sources:
                sources[source] = set()
            sources[source].add(page)
        
        # Format citations
        citations = []
        for source, pages in sources.items():
            sorted_pages = sorted(list(pages))
            if len(sorted_pages) > 3:
                page_str = f"pages {sorted_pages[0]}-{sorted_pages[-1]}"
            else:
                page_str = f"page(s) {', '.join(map(str, sorted_pages))}"
            citations.append(f"• {source} ({page_str})")
        
        # Append citations
        if citations:
            citation_text = "\n\n📚 **Sources:**\n" + "\n".join(citations)
            return answer + citation_text
        
        return answer
    
    def process_query(
        self,
        query: str,
        filter_source: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process query end-to-end and return results.
        
        Args:
            query: User query
            filter_source: Optional source filename to filter by
            
        Returns:
            Dictionary with answer and retrieved documents
        """
        # Check if vector store has documents
        collection_info = self.vector_store.get_collection_info()
        if collection_info['points_count'] == 0:
            return {
                'answer': "No documents have been uploaded yet. Please upload some PDF documents first.",
                'retrieved_docs': [],
                'query': query
            }
        
        # Retrieve relevant documents
        retrieved_docs = self.retrieve_relevant_docs(query, filter_source)
        
        # Generate answer
        answer = self.generate_answer(query, retrieved_docs)
        
        return {
            'answer': answer,
            'retrieved_docs': retrieved_docs,
            'query': query,
            'num_sources': len(set(doc.metadata.get('source') for doc, _ in retrieved_docs))
        }
    
    def get_available_sources(self) -> List[str]:
        """
        Get list of available document sources.
        
        Returns:
            List of source filenames
        """
        return self.vector_store.list_sources()
