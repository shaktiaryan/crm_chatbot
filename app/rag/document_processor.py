"""
Document Processor - Handles document parsing and chunking for RAG
"""
import logging
from typing import List, Dict, Any
from pathlib import Path

from app.core.config import settings

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process documents for RAG ingestion"""
    
    def __init__(self):
        self.supported_formats = [".txt", ".pdf", ".docx", ".csv", ".md"]
        self.chunk_size = settings.CHUNK_SIZE
        self.chunk_overlap = settings.CHUNK_OVERLAP
    
    async def process_document(
        self, 
        document_path: str, 
        document_type: str = "auto"
    ) -> List[Dict[str, Any]]:
        """Process a document and return chunks"""
        
        path = Path(document_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Document not found: {document_path}")
        
        # Determine document type
        if document_type == "auto":
            document_type = path.suffix.lower()
        
        if document_type not in self.supported_formats:
            raise ValueError(f"Unsupported document type: {document_type}")
        
        # Extract text based on document type
        text_content = await self._extract_text(path, document_type)
        
        # Create chunks
        chunks = self._create_chunks(text_content, path)
        
        logger.info(f"Processed document {document_path}: {len(chunks)} chunks created")
        
        return chunks
    
    async def _extract_text(self, path: Path, document_type: str) -> str:
        """Extract text from different document types"""
        
        try:
            if document_type == ".txt" or document_type == ".md":
                return await self._extract_text_file(path)
            elif document_type == ".pdf":
                return await self._extract_pdf(path)
            elif document_type == ".docx":
                return await self._extract_docx(path)
            elif document_type == ".csv":
                return await self._extract_csv(path)
            else:
                raise ValueError(f"Extraction not implemented for {document_type}")
                
        except Exception as e:
            logger.error(f"Error extracting text from {path}: {e}")
            raise
    
    async def _extract_text_file(self, path: Path) -> str:
        """Extract text from plain text files"""
        try:
            with open(path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # Try with different encoding
            with open(path, 'r', encoding='latin-1') as file:
                return file.read()
    
    async def _extract_pdf(self, path: Path) -> str:
        """Extract text from PDF files"""
        try:
            # Using PyPDF2 for basic PDF text extraction
            import PyPDF2
            
            with open(path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text_content = []
                
                for page in pdf_reader.pages:
                    text_content.append(page.extract_text())
                
                return "\n\n".join(text_content)
        except ImportError:
            logger.warning("PyPDF2 not installed, using fallback text extraction")
            return f"[PDF Content from {path.name} - Text extraction requires PyPDF2]"
        except Exception as e:
            logger.error(f"Error extracting PDF text: {e}")
            return f"[PDF Content from {path.name} - Extraction failed: {str(e)}]"
    
    async def _extract_docx(self, path: Path) -> str:
        """Extract text from DOCX files"""
        try:
            # Using python-docx for DOCX text extraction
            from docx import Document
            
            doc = Document(path)
            text_content = []
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text)
            
            return "\n\n".join(text_content)
        except ImportError:
            logger.warning("python-docx not installed, using fallback text extraction")
            return f"[DOCX Content from {path.name} - Text extraction requires python-docx]"
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {e}")
            return f"[DOCX Content from {path.name} - Extraction failed: {str(e)}]"
    
    async def _extract_csv(self, path: Path) -> str:
        """Extract text from CSV files"""
        try:
            import csv
            
            text_content = []
            
            with open(path, 'r', encoding='utf-8') as file:
                csv_reader = csv.reader(file)
                
                # Read header
                header = next(csv_reader, None)
                if header:
                    text_content.append("Columns: " + ", ".join(header))
                
                # Read rows (limit to first 100 for processing)
                for i, row in enumerate(csv_reader):
                    if i >= 100:  # Limit rows for processing
                        text_content.append("... (truncated for processing)")
                        break
                    
                    row_text = " | ".join(str(cell) for cell in row)
                    text_content.append(row_text)
            
            return "\n".join(text_content)
        except Exception as e:
            logger.error(f"Error extracting CSV text: {e}")
            return f"[CSV Content from {path.name} - Extraction failed: {str(e)}]"
    
    def _create_chunks(
        self, 
        text: str, 
        source_path: Path
    ) -> List[Dict[str, Any]]:
        """Create chunks from text content"""
        
        if not text.strip():
            return []
        
        chunks = []
        
        # Simple sentence-based chunking
        sentences = self._split_into_sentences(text)
        
        current_chunk = ""
        current_size = 0
        chunk_index = 0
        
        for sentence in sentences:
            sentence_size = len(sentence)
            
            # If adding this sentence would exceed chunk size
            if current_size + sentence_size > self.chunk_size and current_chunk:
                # Save current chunk
                chunks.append(self._create_chunk_dict(
                    current_chunk.strip(), 
                    source_path, 
                    chunk_index
                ))
                
                # Start new chunk with overlap
                overlap_text = self._get_overlap_text(current_chunk)
                current_chunk = overlap_text + " " + sentence if overlap_text else sentence
                current_size = len(current_chunk)
                chunk_index += 1
            else:
                # Add sentence to current chunk
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence
                current_size += sentence_size
        
        # Add final chunk if there's content
        if current_chunk.strip():
            chunks.append(self._create_chunk_dict(
                current_chunk.strip(), 
                source_path, 
                chunk_index
            ))
        
        return chunks
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        import re
        
        # Simple sentence splitting on periods, exclamation marks, and question marks
        sentences = re.split(r'[.!?]+', text)
        
        # Clean up sentences
        cleaned_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            if sentence and len(sentence) > 10:  # Ignore very short fragments
                cleaned_sentences.append(sentence)
        
        return cleaned_sentences
    
    def _get_overlap_text(self, chunk: str) -> str:
        """Get overlap text from the end of a chunk"""
        words = chunk.split()
        overlap_words = words[-self.chunk_overlap//10:]  # Rough word-based overlap
        return " ".join(overlap_words)
    
    def _create_chunk_dict(
        self, 
        content: str, 
        source_path: Path, 
        chunk_index: int
    ) -> Dict[str, Any]:
        """Create a chunk dictionary"""
        return {
            "content": content,
            "metadata": {
                "source": str(source_path),
                "filename": source_path.name,
                "chunk_index": chunk_index,
                "chunk_size": len(content),
                "file_type": source_path.suffix.lower(),
                "created_at": self._get_timestamp()
            }
        }
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.utcnow().isoformat()
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported document formats"""
        return self.supported_formats.copy()
    
    async def validate_document(self, document_path: str) -> Dict[str, Any]:
        """Validate if a document can be processed"""
        path = Path(document_path)
        
        validation_result = {
            "valid": False,
            "file_exists": path.exists(),
            "file_size": 0,
            "file_type": path.suffix.lower(),
            "supported_format": False,
            "errors": []
        }
        
        if not path.exists():
            validation_result["errors"].append("File does not exist")
            return validation_result
        
        # Check file size
        try:
            file_size = path.stat().st_size
            validation_result["file_size"] = file_size
            
            if file_size > settings.MAX_FILE_SIZE:
                validation_result["errors"].append(
                    f"File too large: {file_size} bytes (max: {settings.MAX_FILE_SIZE})"
                )
        except Exception as e:
            validation_result["errors"].append(f"Cannot read file size: {e}")
        
        # Check format support
        if path.suffix.lower() in self.supported_formats:
            validation_result["supported_format"] = True
        else:
            validation_result["errors"].append(
                f"Unsupported format: {path.suffix.lower()}"
            )
        
        # Overall validation
        validation_result["valid"] = (
            validation_result["file_exists"] and
            validation_result["supported_format"] and
            not validation_result["errors"]
        )
        
        return validation_result