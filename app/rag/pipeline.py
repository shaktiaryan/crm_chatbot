"""
RAG Pipeline - Retrieval-Augmented Generation for Insurance Knowledge Management
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from app.core.config import settings
from app.rag.document_processor import DocumentProcessor
from app.rag.embedding_service import EmbeddingService
from app.rag.vector_store import VectorStore

logger = logging.getLogger(__name__)


class RAGPipeline:
    """Main RAG pipeline for document ingestion, retrieval, and generation"""
    
    def __init__(self):
        self.document_processor = DocumentProcessor()
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
        self.initialized = False
    
    async def initialize(self):
        """Initialize the RAG pipeline components"""
        try:
            await self.embedding_service.initialize()
            await self.vector_store.initialize()
            self.initialized = True
            logger.info("RAG Pipeline initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize RAG Pipeline: {e}")
            raise
    
    async def ingest_document(
        self, 
        document_path: str, 
        document_type: str = "auto",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Ingest a document into the knowledge base"""
        
        if not self.initialized:
            await self.initialize()
        
        try:
            # Process document
            chunks = await self.document_processor.process_document(
                document_path, document_type
            )
            
            # Generate embeddings
            embeddings = []
            for chunk in chunks:
                embedding = await self.embedding_service.generate_embedding(
                    chunk["content"]
                )
                embeddings.append(embedding)
            
            # Store in vector database
            document_id = await self.vector_store.store_chunks(
                chunks, embeddings, metadata or {}
            )
            
            logger.info(f"Successfully ingested document: {document_path}")
            
            return {
                "status": "success",
                "document_id": document_id,
                "chunks_processed": len(chunks),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error ingesting document {document_path}: {e}")
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def search_knowledge_base(
        self, 
        query: str, 
        max_results: int = None,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Search the knowledge base for relevant information"""
        
        if not self.initialized:
            await self.initialize()
        
        max_results = max_results or settings.MAX_CHUNKS_PER_QUERY
        
        try:
            # Generate embedding for query
            query_embedding = await self.embedding_service.generate_embedding(query)
            
            # Search vector store
            results = await self.vector_store.search(
                query_embedding, 
                max_results=max_results,
                filter_metadata=filter_metadata
            )
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching knowledge base: {e}")
            return []
    
    async def generate_response(
        self, 
        query: str, 
        context_chunks: List[Dict[str, Any]],
        conversation_history: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """Generate a response using retrieved context"""
        
        try:
            # Prepare context from retrieved chunks
            context_text = self._prepare_context(context_chunks)
            
            # Prepare conversation history
            history_text = self._prepare_history(conversation_history or [])
            
            # Generate response using the embedding service (which includes LLM capabilities)
            response = await self.embedding_service.generate_response(
                query=query,
                context=context_text,
                history=history_text
            )
            
            return {
                "status": "success",
                "response": response,
                "sources": [chunk.get("metadata", {}) for chunk in context_chunks],
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return {
                "status": "error",
                "response": "I apologize, but I'm having trouble generating a response right now.",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def query_knowledge_base(
        self, 
        query: str,
        conversation_history: Optional[List[Dict]] = None,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Complete RAG query: search + generate response"""
        
        # Search for relevant chunks
        relevant_chunks = await self.search_knowledge_base(
            query, 
            filter_metadata=filter_metadata
        )
        
        if not relevant_chunks:
            return {
                "status": "no_results",
                "response": "I couldn't find relevant information in our knowledge base for your query.",
                "sources": [],
                "timestamp": datetime.utcnow().isoformat()
            }
        
        # Generate response with context
        response_data = await self.generate_response(
            query, 
            relevant_chunks, 
            conversation_history
        )
        
        return response_data
    
    def _prepare_context(self, chunks: List[Dict[str, Any]]) -> str:
        """Prepare context text from retrieved chunks"""
        context_parts = []
        
        for i, chunk in enumerate(chunks):
            content = chunk.get("content", "")
            metadata = chunk.get("metadata", {})
            source = metadata.get("source", f"Document {i+1}")
            
            context_parts.append(f"[Source: {source}]\n{content}")
        
        return "\n\n".join(context_parts)
    
    def _prepare_history(self, history: List[Dict]) -> str:
        """Prepare conversation history text"""
        history_parts = []
        
        for turn in history[-5:]:  # Use last 5 turns
            role = turn.get("role", "user")
            content = turn.get("content", "")
            history_parts.append(f"{role.title()}: {content}")
        
        return "\n".join(history_parts)
    
    async def get_document_info(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Get information about a stored document"""
        return await self.vector_store.get_document_info(document_id)
    
    async def delete_document(self, document_id: str) -> bool:
        """Delete a document from the knowledge base"""
        return await self.vector_store.delete_document(document_id)
    
    async def list_documents(self) -> List[Dict[str, Any]]:
        """List all documents in the knowledge base"""
        return await self.vector_store.list_documents()
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get knowledge base statistics"""
        return await self.vector_store.get_stats()
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform health check on RAG components"""
        health_status = {
            "timestamp": datetime.utcnow().isoformat(),
            "overall_status": "healthy",
            "components": {}
        }
        
        # Check document processor
        try:
            self.document_processor.get_supported_formats()
            health_status["components"]["document_processor"] = "healthy"
        except Exception as e:
            health_status["components"]["document_processor"] = f"error: {e}"
            health_status["overall_status"] = "degraded"
        
        # Check embedding service
        try:
            await self.embedding_service.health_check()
            health_status["components"]["embedding_service"] = "healthy"
        except Exception as e:
            health_status["components"]["embedding_service"] = f"error: {e}"
            health_status["overall_status"] = "degraded"
        
        # Check vector store
        try:
            await self.vector_store.health_check()
            health_status["components"]["vector_store"] = "healthy"
        except Exception as e:
            health_status["components"]["vector_store"] = f"error: {e}"
            health_status["overall_status"] = "degraded"
        
        return health_status


# Global RAG pipeline instance
rag_pipeline = RAGPipeline()