"""PDF processing and text extraction utilities."""

import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import hashlib

try:
    from PyPDF2 import PdfReader
except ImportError:
    PdfReader = None

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document


logger = logging.getLogger(__name__)


class PDFProcessor:
    """Handles PDF document processing and text chunking."""
    
    def __init__(
        self,
        chunk_size: int = 800,
        chunk_overlap: int = 150,
        min_chunk_length: int = 50
    ):
        """
        Initialize PDF processor.
        
        Args:
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
            min_chunk_length: Minimum length for a chunk to be valid
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_length = min_chunk_length
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        logger.info(
            f"PDFProcessor initialized with chunk_size={chunk_size}, "
            f"chunk_overlap={chunk_overlap}"
        )
    
    def extract_text_pypdf2(self, pdf_path: str) -> List[Dict[str, Any]]:
        """
        Extract text from PDF using PyPDF2.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of dictionaries containing page text and metadata
        """
        if PdfReader is None:
            raise ImportError("PyPDF2 is not installed")
        
        pages_data = []
        
        try:
            reader = PdfReader(pdf_path)
            num_pages = len(reader.pages)
            
            for page_num, page in enumerate(reader.pages, start=1):
                text = page.extract_text()
                
                if text and text.strip():
                    pages_data.append({
                        'page_number': page_num,
                        'text': text.strip(),
                        'total_pages': num_pages
                    })
            
            logger.info(f"Extracted {len(pages_data)} pages from {pdf_path} using PyPDF2")
            
        except Exception as e:
            logger.error(f"Error extracting text with PyPDF2: {e}")
            raise
        
        return pages_data
    
    def extract_text_pdfplumber(self, pdf_path: str) -> List[Dict[str, Any]]:
        """
        Extract text from PDF using pdfplumber (better quality).
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of dictionaries containing page text and metadata
        """
        if pdfplumber is None:
            raise ImportError("pdfplumber is not installed")
        
        pages_data = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                num_pages = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages, start=1):
                    text = page.extract_text()
                    
                    if text and text.strip():
                        pages_data.append({
                            'page_number': page_num,
                            'text': text.strip(),
                            'total_pages': num_pages
                        })
                
                logger.info(
                    f"Extracted {len(pages_data)} pages from {pdf_path} using pdfplumber"
                )
        
        except Exception as e:
            logger.error(f"Error extracting text with pdfplumber: {e}")
            raise
        
        return pages_data
    
    def extract_text(self, pdf_path: str, use_pdfplumber: bool = True) -> List[Dict[str, Any]]:
        """
        Extract text from PDF using available library.
        
        Args:
            pdf_path: Path to PDF file
            use_pdfplumber: Prefer pdfplumber if available
            
        Returns:
            List of dictionaries containing page text and metadata
        """
        if use_pdfplumber and pdfplumber is not None:
            try:
                return self.extract_text_pdfplumber(pdf_path)
            except Exception as e:
                logger.warning(f"pdfplumber failed, falling back to PyPDF2: {e}")
        
        return self.extract_text_pypdf2(pdf_path)
    
    def chunk_documents(
        self,
        pages_data: List[Dict[str, Any]],
        source_file: str
    ) -> List[Document]:
        """
        Split extracted text into chunks.
        
        Args:
            pages_data: List of page data from extract_text
            source_file: Source PDF filename
            
        Returns:
            List of LangChain Document objects
        """
        documents = []
        
        for page_data in pages_data:
            # Create initial document for the page
            page_doc = Document(
                page_content=page_data['text'],
                metadata={
                    'source': source_file,
                    'page': page_data['page_number'],
                    'total_pages': page_data['total_pages']
                }
            )
            
            # Split the page into chunks
            chunks = self.text_splitter.split_documents([page_doc])
            
            # Filter out chunks that are too small
            valid_chunks = [
                chunk for chunk in chunks
                if len(chunk.page_content.strip()) >= self.min_chunk_length
            ]
            
            # Add chunk index to metadata
            for idx, chunk in enumerate(valid_chunks):
                chunk.metadata['chunk_index'] = idx
                chunk.metadata['doc_id'] = self._generate_doc_id(
                    source_file,
                    page_data['page_number'],
                    idx
                )
            
            documents.extend(valid_chunks)
        
        logger.info(
            f"Created {len(documents)} chunks from {len(pages_data)} pages "
            f"of {source_file}"
        )
        
        return documents
    
    def process_pdf(
        self,
        pdf_path: str,
        use_pdfplumber: bool = True
    ) -> List[Document]:
        """
        Complete PDF processing pipeline: extract and chunk.
        
        Args:
            pdf_path: Path to PDF file
            use_pdfplumber: Prefer pdfplumber for extraction
            
        Returns:
            List of chunked Document objects
        """
        logger.info(f"Processing PDF: {pdf_path}")
        
        # Extract text from PDF
        pages_data = self.extract_text(pdf_path, use_pdfplumber)
        
        if not pages_data:
            logger.warning(f"No text extracted from {pdf_path}")
            return []
        
        # Get filename for metadata
        source_file = Path(pdf_path).name
        
        # Chunk the documents
        documents = self.chunk_documents(pages_data, source_file)
        
        logger.info(f"Successfully processed {pdf_path}: {len(documents)} chunks created")
        
        return documents
    
    @staticmethod
    def _generate_doc_id(source: str, page: int, chunk_idx: int) -> str:
        """
        Generate unique document ID.
        
        Args:
            source: Source filename
            page: Page number
            chunk_idx: Chunk index
            
        Returns:
            Unique document ID
        """
        unique_string = f"{source}_{page}_{chunk_idx}"
        return hashlib.md5(unique_string.encode()).hexdigest()[:16]
    
    def get_stats(self, documents: List[Document]) -> Dict[str, Any]:
        """
        Get statistics about processed documents.
        
        Args:
            documents: List of processed documents
            
        Returns:
            Dictionary with statistics
        """
        if not documents:
            return {
                'total_chunks': 0,
                'total_characters': 0,
                'avg_chunk_size': 0,
                'sources': []
            }
        
        total_chars = sum(len(doc.page_content) for doc in documents)
        sources = list(set(doc.metadata.get('source', 'unknown') for doc in documents))
        
        return {
            'total_chunks': len(documents),
            'total_characters': total_chars,
            'avg_chunk_size': total_chars / len(documents),
            'sources': sources,
            'pages': len(set(doc.metadata.get('page', 0) for doc in documents))
        }
