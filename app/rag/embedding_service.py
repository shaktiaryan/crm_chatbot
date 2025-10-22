"""
Embedding Service - Handles text embeddings and LLM interactions
"""
import logging
from typing import List, Dict, Any

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating embeddings and LLM responses"""
    
    def __init__(self):
        self.client = None
        self.model = settings.EMBEDDING_MODEL
        self.llm_model = settings.OPENAI_MODEL
        self.initialized = False
    
    async def initialize(self):
        """Initialize the embedding service"""
        try:
            # Initialize OpenAI client if API key is provided
            if settings.OPENAI_API_KEY:
                import openai
                self.client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
                self.initialized = True
                logger.info("OpenAI client initialized successfully")
            else:
                logger.warning("OpenAI API key not provided, using mock embeddings")
                self.initialized = True
        except Exception as e:
            logger.error(f"Failed to initialize embedding service: {e}")
            raise
    
    async def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a text"""
        
        if not self.initialized:
            await self.initialize()
        
        try:
            if self.client:
                # Use OpenAI embeddings
                response = await self.client.embeddings.create(
                    model=self.model,
                    input=text
                )
                return response.data[0].embedding
            else:
                # Return mock embedding for development
                return self._generate_mock_embedding(text)
                
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            # Fallback to mock embedding
            return self._generate_mock_embedding(text)
    
    async def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        
        if not texts:
            return []
        
        try:
            if self.client and len(texts) <= 100:  # OpenAI batch limit
                # Use batch processing for efficiency
                response = await self.client.embeddings.create(
                    model=self.model,
                    input=texts
                )
                return [embedding.embedding for embedding in response.data]
            else:
                # Process individually
                embeddings = []
                for text in texts:
                    embedding = await self.generate_embedding(text)
                    embeddings.append(embedding)
                return embeddings
                
        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            # Fallback to individual processing
            embeddings = []
            for text in texts:
                embedding = await self.generate_embedding(text)
                embeddings.append(embedding)
            return embeddings
    
    async def generate_response(
        self, 
        query: str, 
        context: str, 
        history: str = ""
    ) -> str:
        """Generate a response using LLM with context"""
        
        if not self.initialized:
            await self.initialize()
        
        try:
            if self.client:
                # Prepare system prompt
                system_prompt = self._create_system_prompt()
                
                # Prepare user message with context
                user_message = self._create_user_message(query, context, history)
                
                # Generate response
                response = await self.client.chat.completions.create(
                    model=self.llm_model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message}
                    ],
                    max_tokens=settings.MAX_TOKENS,
                    temperature=settings.TEMPERATURE
                )
                
                return response.choices[0].message.content
            else:
                # Return mock response for development
                return self._generate_mock_response(query, context)
                
        except Exception as e:
            logger.error(f"Error generating LLM response: {e}")
            return self._generate_mock_response(query, context)
    
    def _create_system_prompt(self) -> str:
        """Create system prompt for the insurance AI assistant"""
        return """You are an expert AI assistant for an insurance company's customer service system. 
        
Your role is to:
- Provide helpful, accurate, and professional assistance to insurance customers
- Answer questions about policies, coverage, claims, and general insurance topics
- Use the provided context information to give specific, relevant answers
- Be empathetic and understanding when dealing with customer concerns
- Direct customers to appropriate resources when needed
- Maintain customer confidentiality and follow insurance regulations

Guidelines:
- Always be polite, professional, and helpful
- Use clear, simple language that customers can understand
- If you don't know something, admit it and offer to help find the information
- Prioritize customer satisfaction while following company policies
- When discussing policy details, refer to the specific information provided in context
- For complex issues, suggest speaking with a specialist or agent

Remember: You're representing the insurance company, so maintain high standards of service."""
    
    def _create_user_message(self, query: str, context: str, history: str = "") -> str:
        """Create user message with context and history"""
        message_parts = []
        
        if history.strip():
            message_parts.append(f"Conversation History:\n{history}\n")
        
        if context.strip():
            message_parts.append(f"Relevant Information:\n{context}\n")
        
        message_parts.append(f"Customer Question: {query}")
        
        return "\n".join(message_parts)
    
    def _generate_mock_embedding(self, text: str) -> List[float]:
        """Generate a mock embedding for development/testing"""
        import hashlib
        import struct
        
        # Create a deterministic "embedding" based on text hash
        # This is just for development - not for production use
        hash_obj = hashlib.md5(text.encode())
        hash_bytes = hash_obj.digest()
        
        # Convert to float values
        embedding = []
        for i in range(0, len(hash_bytes), 4):
            chunk = hash_bytes[i:i+4]
            if len(chunk) == 4:
                value = struct.unpack('f', chunk)[0]
                # Normalize to reasonable range
                embedding.append(value / 1000000.0)
        
        # Pad or truncate to expected dimension
        target_dim = settings.VECTOR_DIMENSION
        while len(embedding) < target_dim:
            embedding.extend(embedding[:target_dim - len(embedding)])
        
        return embedding[:target_dim]
    
    def _generate_mock_response(self, query: str, context: str) -> str:
        """Generate a mock response for development/testing"""
        
        # Simple keyword-based responses for development
        query_lower = query.lower()
        
        if "policy" in query_lower:
            return ("Based on the information available, I can help you with policy-related questions. "
                   "For specific policy details, I recommend reviewing your policy documents or "
                   "speaking with your agent for personalized assistance.")
        
        elif "claim" in query_lower:
            return ("I understand you have questions about claims. To provide you with accurate "
                   "information about your specific claim, I'll need to access your claim details. "
                   "You can also call our claims department directly for immediate assistance.")
        
        elif "premium" in query_lower or "payment" in query_lower:
            return ("For payment and premium questions, I can help you understand your billing cycle "
                   "and payment options. For specific account information, please log into your "
                   "customer portal or contact our billing department.")
        
        else:
            return ("Thank you for your question. I'm here to help with insurance-related inquiries. "
                   "Could you please provide more specific details about what you'd like to know? "
                   "I can assist with policies, claims, billing, and general insurance information.")
    
    async def health_check(self) -> bool:
        """Perform health check on the embedding service"""
        try:
            if self.client:
                # Test with a simple embedding
                test_embedding = await self.generate_embedding("health check")
                return len(test_embedding) > 0
            else:
                # Mock service is always healthy
                return True
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the models being used"""
        return {
            "embedding_model": self.model,
            "llm_model": self.llm_model,
            "embedding_dimension": settings.VECTOR_DIMENSION,
            "max_tokens": settings.MAX_TOKENS,
            "temperature": settings.TEMPERATURE,
            "client_initialized": self.client is not None
        }