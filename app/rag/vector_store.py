"""
Vector Store - Handles vector storage and similarity search
"""
import logging
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime

from app.core.config import settings

logger = logging.getLogger(__name__)


class VectorStore:
    """Vector storage and similarity search using ChromaDB or fallback in-memory store"""
    
    def __init__(self):
        self.client = None
        self.collection = None
        self.store_type = settings.VECTOR_DB_TYPE
        self.initialized = False
        
        # Fallback in-memory store for development
        self.memory_store = {
            "vectors": [],
            "metadata": [],
            "documents": {}
        }
    
    async def initialize(self):
        """Initialize the vector store"""
        try:
            if self.store_type == "chroma":
                await self._initialize_chroma()
            elif self.store_type == "pinecone":
                await self._initialize_pinecone()
            elif self.store_type == "weaviate":
                await self._initialize_weaviate()
            else:
                # Use in-memory store
                logger.info("Using in-memory vector store for development")
                self.initialized = True
                
        except Exception as e:
            logger.warning(f"Failed to initialize {self.store_type}, using in-memory store: {e}")
            self.initialized = True
    
    async def _initialize_chroma(self):
        """Initialize ChromaDB client"""
        try:
            import chromadb
            
            # Create persistent client
            self.client = chromadb.PersistentClient(path="./chroma_db")
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name="insurance_knowledge",
                metadata={"description": "Insurance knowledge base for RAG"}
            )
            
            self.initialized = True
            logger.info("ChromaDB initialized successfully")
            
        except ImportError:
            logger.warning("ChromaDB not installed, using in-memory store")
            self.initialized = True
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise
    
    async def _initialize_pinecone(self):
        """Initialize Pinecone client"""
        try:
            import pinecone
            
            if not settings.VECTOR_DB_API_KEY:
                raise ValueError("Pinecone API key not provided")
            
            pinecone.init(
                api_key=settings.VECTOR_DB_API_KEY,
                environment=settings.VECTOR_DB_URL or "us-west1-gcp"
            )
            
            index_name = "insurance-knowledge"
            
            # Create index if it doesn't exist
            if index_name not in pinecone.list_indexes():
                pinecone.create_index(
                    index_name,
                    dimension=settings.VECTOR_DIMENSION,
                    metric="cosine"
                )
            
            self.client = pinecone.Index(index_name)
            self.initialized = True
            logger.info("Pinecone initialized successfully")
            
        except ImportError:
            logger.warning("Pinecone client not installed, using in-memory store")
            self.initialized = True
        except Exception as e:
            logger.error(f"Failed to initialize Pinecone: {e}")
            raise
    
    async def _initialize_weaviate(self):
        """Initialize Weaviate client"""
        try:
            import weaviate
            
            config = weaviate.Config(
                host=settings.VECTOR_DB_URL or "localhost:8080"
            )
            
            if settings.VECTOR_DB_API_KEY:
                config.header = {"X-OpenAI-Api-Key": settings.VECTOR_DB_API_KEY}
            
            self.client = weaviate.Client(config=config)
            self.initialized = True
            logger.info("Weaviate initialized successfully")
            
        except ImportError:
            logger.warning("Weaviate client not installed, using in-memory store")
            self.initialized = True
        except Exception as e:
            logger.error(f"Failed to initialize Weaviate: {e}")
            raise
    
    async def store_chunks(
        self, 
        chunks: List[Dict[str, Any]], 
        embeddings: List[List[float]], 
        document_metadata: Dict[str, Any]
    ) -> str:
        """Store document chunks with their embeddings"""
        
        if not self.initialized:
            await self.initialize()
        
        document_id = str(uuid.uuid4())
        
        try:
            if self.store_type == "chroma" and self.collection:
                await self._store_chunks_chroma(chunks, embeddings, document_id, document_metadata)
            elif self.store_type == "pinecone" and self.client:
                await self._store_chunks_pinecone(chunks, embeddings, document_id, document_metadata)
            elif self.store_type == "weaviate" and self.client:
                await self._store_chunks_weaviate(chunks, embeddings, document_id, document_metadata)
            else:
                await self._store_chunks_memory(chunks, embeddings, document_id, document_metadata)
            
            logger.info(f"Stored {len(chunks)} chunks for document {document_id}")
            return document_id
            
        except Exception as e:
            logger.error(f"Error storing chunks: {e}")
            raise
    
    async def _store_chunks_chroma(
        self, 
        chunks: List[Dict[str, Any]], 
        embeddings: List[List[float]], 
        document_id: str,
        document_metadata: Dict[str, Any]
    ):
        """Store chunks in ChromaDB"""
        
        ids = []
        documents = []
        metadatas = []
        
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            chunk_id = f"{document_id}_{i}"
            ids.append(chunk_id)
            documents.append(chunk["content"])
            
            # Combine chunk metadata with document metadata
            metadata = {**chunk["metadata"], **document_metadata}
            metadata["document_id"] = document_id
            metadata["chunk_id"] = chunk_id
            metadatas.append(metadata)
        
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )
    
    async def _store_chunks_memory(
        self, 
        chunks: List[Dict[str, Any]], 
        embeddings: List[List[float]], 
        document_id: str,
        document_metadata: Dict[str, Any]
    ):
        """Store chunks in in-memory store"""
        
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            chunk_id = f"{document_id}_{i}"
            
            # Store vector and metadata
            self.memory_store["vectors"].append({
                "id": chunk_id,
                "embedding": embedding,
                "content": chunk["content"]
            })
            
            metadata = {**chunk["metadata"], **document_metadata}
            metadata["document_id"] = document_id
            metadata["chunk_id"] = chunk_id
            
            self.memory_store["metadata"].append(metadata)
        
        # Store document info
        self.memory_store["documents"][document_id] = {
            "document_id": document_id,
            "chunk_count": len(chunks),
            "metadata": document_metadata,
            "created_at": datetime.utcnow().isoformat()
        }
    
    async def search(
        self, 
        query_embedding: List[float], 
        max_results: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Search for similar vectors"""
        
        if not self.initialized:
            await self.initialize()
        
        try:
            if self.store_type == "chroma" and self.collection:
                return await self._search_chroma(query_embedding, max_results, filter_metadata)
            else:
                return await self._search_memory(query_embedding, max_results, filter_metadata)
                
        except Exception as e:
            logger.error(f"Error searching vectors: {e}")
            return []
    
    async def _search_chroma(
        self, 
        query_embedding: List[float], 
        max_results: int,
        filter_metadata: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Search using ChromaDB"""
        
        # Prepare where clause for filtering
        where_clause = filter_metadata if filter_metadata else None
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=max_results,
            where=where_clause
        )
        
        # Format results
        formatted_results = []
        
        if results["documents"] and results["documents"][0]:
            for i, (doc, metadata, distance) in enumerate(zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0]
            )):
                formatted_results.append({
                    "content": doc,
                    "metadata": metadata,
                    "similarity_score": 1 - distance  # Convert distance to similarity
                })
        
        return formatted_results
    
    async def _search_memory(
        self, 
        query_embedding: List[float], 
        max_results: int,
        filter_metadata: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Search using in-memory store"""
        
        if not self.memory_store["vectors"]:
            return []
        
        # Calculate similarities
        similarities = []
        
        for i, vector_data in enumerate(self.memory_store["vectors"]):
            # Apply metadata filter if provided
            if filter_metadata:
                metadata = self.memory_store["metadata"][i]
                if not self._matches_filter(metadata, filter_metadata):
                    continue
            
            # Calculate cosine similarity (simplified)
            similarity = self._calculate_similarity(query_embedding, vector_data["embedding"])
            
            similarities.append({
                "index": i,
                "similarity": similarity,
                "content": vector_data["content"],
                "metadata": self.memory_store["metadata"][i]
            })
        
        # Sort by similarity and return top results
        similarities.sort(key=lambda x: x["similarity"], reverse=True)
        
        results = []
        for item in similarities[:max_results]:
            results.append({
                "content": item["content"],
                "metadata": item["metadata"],
                "similarity_score": item["similarity"]
            })
        
        return results
    
    def _matches_filter(self, metadata: Dict[str, Any], filter_dict: Dict[str, Any]) -> bool:
        """Check if metadata matches filter criteria"""
        for key, value in filter_dict.items():
            if key not in metadata or metadata[key] != value:
                return False
        return True
    
    def _calculate_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            # Simple dot product similarity (not true cosine)
            if len(vec1) != len(vec2):
                return 0.0
            
            dot_product = sum(a * b for a, b in zip(vec1, vec2))
            magnitude1 = sum(a * a for a in vec1) ** 0.5
            magnitude2 = sum(b * b for b in vec2) ** 0.5
            
            if magnitude1 == 0 or magnitude2 == 0:
                return 0.0
            
            return dot_product / (magnitude1 * magnitude2)
        except Exception:
            return 0.0
    
    async def get_document_info(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Get information about a stored document"""
        
        if self.store_type == "memory":
            return self.memory_store["documents"].get(document_id)
        
        # For other stores, would need to implement specific logic
        return None
    
    async def delete_document(self, document_id: str) -> bool:
        """Delete a document and all its chunks"""
        
        try:
            if self.store_type == "chroma" and self.collection:
                # Get all chunk IDs for this document
                results = self.collection.get(where={"document_id": document_id})
                if results["ids"]:
                    self.collection.delete(ids=results["ids"])
                return True
            
            elif self.store_type == "memory":
                # Remove from memory store
                new_vectors = []
                new_metadata = []
                
                for i, metadata in enumerate(self.memory_store["metadata"]):
                    if metadata.get("document_id") != document_id:
                        new_vectors.append(self.memory_store["vectors"][i])
                        new_metadata.append(metadata)
                
                self.memory_store["vectors"] = new_vectors
                self.memory_store["metadata"] = new_metadata
                
                if document_id in self.memory_store["documents"]:
                    del self.memory_store["documents"][document_id]
                
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error deleting document {document_id}: {e}")
            return False
    
    async def list_documents(self) -> List[Dict[str, Any]]:
        """List all documents in the vector store"""
        
        if self.store_type == "memory":
            return list(self.memory_store["documents"].values())
        
        # For other stores, would need to implement specific logic
        return []
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics"""
        
        stats = {
            "store_type": self.store_type,
            "initialized": self.initialized,
            "total_vectors": 0,
            "total_documents": 0
        }
        
        if self.store_type == "memory":
            stats["total_vectors"] = len(self.memory_store["vectors"])
            stats["total_documents"] = len(self.memory_store["documents"])
        elif self.store_type == "chroma" and self.collection:
            try:
                count = self.collection.count()
                stats["total_vectors"] = count
                # Estimate documents (rough calculation)
                stats["total_documents"] = len(set(
                    metadata.get("document_id", "") 
                    for metadata in self.collection.get()["metadatas"] or []
                ))
            except Exception as e:
                logger.error(f"Error getting ChromaDB stats: {e}")
        
        return stats
    
    async def health_check(self) -> bool:
        """Perform health check on the vector store"""
        try:
            if self.store_type == "chroma" and self.collection:
                # Test ChromaDB connection
                self.collection.count()
                return True
            elif self.store_type == "memory":
                # Memory store is always healthy
                return True
            else:
                # Other stores would need specific health checks
                return self.initialized
        except Exception as e:
            logger.error(f"Vector store health check failed: {e}")
            return False