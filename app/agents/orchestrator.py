"""
AI Agent Orchestrator - Coordinates all AI agents for customer service
"""
import asyncio
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

from app.core.config import settings

logger = logging.getLogger(__name__)


class AgentType(Enum):
    """Types of AI agents"""
    CUSTOMER_SERVICE = "customer_service"
    POLICY_EXPERT = "policy_expert"
    COMPLIANCE = "compliance"
    PERSONALIZATION = "personalization"
    DATA_MANAGER = "data_manager"


class MessageType(Enum):
    """Types of messages between agents"""
    QUERY = "query"
    RESPONSE = "response"
    ESCALATION = "escalation"
    INFORMATION_REQUEST = "information_request"
    TASK_COMPLETION = "task_completion"


@dataclass
class AgentMessage:
    """Message structure for agent communication"""
    sender: AgentType
    receiver: AgentType
    message_type: MessageType
    content: Dict[str, Any]
    timestamp: str
    session_id: str
    priority: int = 1  # 1=low, 2=medium, 3=high


@dataclass
class CustomerContext:
    """Customer context for agent processing"""
    customer_id: Optional[str] = None
    session_id: str = ""
    conversation_history: List[Dict] = None
    customer_profile: Dict[str, Any] = None
    active_policies: List[Dict] = None
    preferences: Dict[str, Any] = None
    risk_level: str = "low"  # low, medium, high
    
    def __post_init__(self):
        if self.conversation_history is None:
            self.conversation_history = []
        if self.customer_profile is None:
            self.customer_profile = {}
        if self.active_policies is None:
            self.active_policies = []
        if self.preferences is None:
            self.preferences = {}


class AgentOrchestrator:
    """Orchestrates AI agents for customer service tasks"""
    
    def __init__(self):
        self.agents: Dict[AgentType, Any] = {}
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.active_sessions: Dict[str, CustomerContext] = {}
        self.agent_capabilities: Dict[AgentType, List[str]] = {
            AgentType.CUSTOMER_SERVICE: [
                "general_inquiry", "complaint_handling", "appointment_scheduling",
                "basic_policy_info", "claim_status", "payment_assistance"
            ],
            AgentType.POLICY_EXPERT: [
                "policy_recommendation", "coverage_analysis", "premium_calculation",
                "policy_comparison", "underwriting_guidance", "risk_assessment"
            ],
            AgentType.COMPLIANCE: [
                "regulatory_check", "fraud_detection", "audit_compliance",
                "legal_verification", "documentation_review"
            ],
            AgentType.PERSONALIZATION: [
                "preference_learning", "recommendation_engine", "behavioral_analysis",
                "content_personalization", "offer_optimization"
            ],
            AgentType.DATA_MANAGER: [
                "data_retrieval", "document_search", "information_synthesis",
                "knowledge_base_query", "analytics_reporting"
            ]
        }
    
    def register_agent(self, agent_type: AgentType, agent_instance):
        """Register an AI agent with the orchestrator"""
        self.agents[agent_type] = agent_instance
        logger.info(f"Registered agent: {agent_type.value}")
        # Debug log to confirm registration
        logger.debug(f"Agent {agent_type.value} capabilities: {agent_instance.capabilities}")
    
    async def process_customer_query(
        self, 
        query: str, 
        session_id: str,
        customer_context: Optional[CustomerContext] = None
    ) -> Dict[str, Any]:
        """Process a customer query through the agent system"""
        
        # Initialize or update customer context
        if session_id not in self.active_sessions:
            self.active_sessions[session_id] = customer_context or CustomerContext(session_id=session_id)
        
        context = self.active_sessions[session_id]
        context.conversation_history.append({
            "role": "user",
            "content": query,
            "timestamp": self._get_timestamp()
        })
        
        # Analyze query intent and determine required agents
        required_agents = await self._analyze_query_intent(query, context)
        
        # Route query to appropriate agents
        responses = await self._route_to_agents(query, required_agents, context)
        
        # Synthesize final response
        final_response = await self._synthesize_response(responses, context)
        
        # Update conversation history
        context.conversation_history.append({
            "role": "assistant",
            "content": final_response["content"],
            "timestamp": self._get_timestamp(),
            "agents_involved": [agent.value for agent in required_agents]
        })
        
        return final_response
    
    async def _analyze_query_intent(
        self, 
        query: str, 
        context: CustomerContext
    ) -> List[AgentType]:
        """Analyze query intent and determine which agents are needed"""
        
        # Intent keywords mapping
        intent_mapping = {
            "policy": [AgentType.POLICY_EXPERT, AgentType.DATA_MANAGER],
            "claim": [AgentType.CUSTOMER_SERVICE, AgentType.DATA_MANAGER],
            "premium": [AgentType.POLICY_EXPERT, AgentType.DATA_MANAGER],
            "coverage": [AgentType.POLICY_EXPERT],
            "complaint": [AgentType.CUSTOMER_SERVICE, AgentType.COMPLIANCE],
            "fraud": [AgentType.COMPLIANCE, AgentType.DATA_MANAGER],
            "recommendation": [AgentType.PERSONALIZATION, AgentType.POLICY_EXPERT],
            "payment": [AgentType.CUSTOMER_SERVICE, AgentType.DATA_MANAGER],
            "schedule": [AgentType.CUSTOMER_SERVICE],
            "document": [AgentType.DATA_MANAGER, AgentType.COMPLIANCE]
        }
        
        query_lower = query.lower()
        required_agents = set()
        
        # Always include customer service for initial triage
        required_agents.add(AgentType.CUSTOMER_SERVICE)
        
        # Check for specific intents
        for intent, agents in intent_mapping.items():
            if intent in query_lower:
                required_agents.update(agents)
        
        # Add personalization if customer has history
        if len(context.conversation_history) > 2:
            required_agents.add(AgentType.PERSONALIZATION)
        
        return list(required_agents)
    
    async def _route_to_agents(
        self, 
        query: str, 
        agents: List[AgentType], 
        context: CustomerContext
    ) -> Dict[AgentType, Dict[str, Any]]:
        """Route query to specified agents and collect responses"""
        
        responses = {}
        tasks = []
        
        for agent_type in agents:
            if agent_type in self.agents:
                task = asyncio.create_task(
                    self._call_agent(agent_type, query, context)
                )
                tasks.append((agent_type, task))
        
        # Wait for all agent responses
        for agent_type, task in tasks:
            try:
                response = await asyncio.wait_for(task, timeout=settings.AGENT_TIMEOUT)
                responses[agent_type] = response
            except asyncio.TimeoutError:
                logger.warning(f"Agent {agent_type.value} timed out")
                responses[agent_type] = {
                    "status": "timeout",
                    "content": "Agent response timed out"
                }
            except Exception as e:
                logger.error(f"Error calling agent {agent_type.value}: {e}")
                responses[agent_type] = {
                    "status": "error",
                    "content": f"Agent error: {str(e)}"
                }
        
        return responses
    
    async def _call_agent(
        self, 
        agent_type: AgentType, 
        query: str, 
        context: CustomerContext
    ) -> Dict[str, Any]:
        """Call a specific agent with retry logic"""
        
        agent = self.agents.get(agent_type)
        if not agent:
            return {
                "status": "not_available",
                "content": f"Agent {agent_type.value} not available"
            }
        
        for attempt in range(settings.MAX_AGENT_RETRIES):
            try:
                response = await agent.process_query(query, context)
                return {
                    "status": "success",
                    "content": response,
                    "agent": agent_type.value
                }
            except Exception as e:
                logger.warning(
                    f"Agent {agent_type.value} attempt {attempt + 1} failed: {e}"
                )
                if attempt == settings.MAX_AGENT_RETRIES - 1:
                    return {
                        "status": "failed",
                        "content": f"Agent failed after {settings.MAX_AGENT_RETRIES} attempts",
                        "error": str(e)
                    }
                await asyncio.sleep(1)  # Brief delay before retry
    
    async def _synthesize_response(
        self, 
        agent_responses: Dict[AgentType, Dict[str, Any]], 
        context: CustomerContext
    ) -> Dict[str, Any]:
        """Synthesize final response from multiple agent outputs"""
        
        successful_responses = {
            k: v for k, v in agent_responses.items() 
            if v.get("status") == "success"
        }
        
        if not successful_responses:
            return {
                "content": "I apologize, but I'm experiencing technical difficulties. Please try again or contact support.",
                "status": "error",
                "agents_involved": []
            }
        
        # If only customer service responded, use that directly
        if len(successful_responses) == 1 and AgentType.CUSTOMER_SERVICE in successful_responses:
            cs_response = successful_responses[AgentType.CUSTOMER_SERVICE]
            return {
                "content": cs_response["content"],
                "status": "success",
                "agents_involved": [AgentType.CUSTOMER_SERVICE.value]
            }
        
        # For multiple agents, synthesize responses
        response_parts = []
        for agent_type, response in successful_responses.items():
            if agent_type == AgentType.CUSTOMER_SERVICE:
                # Primary response from customer service
                response_parts.insert(0, response["content"])
            else:
                # Additional information from specialist agents
                response_parts.append(response["content"])
        
        synthesized_content = self._combine_responses(response_parts)
        
        return {
            "content": synthesized_content,
            "status": "success",
            "agents_involved": [agent.value for agent in successful_responses.keys()]
        }
    
    def _combine_responses(self, responses: List[str]) -> str:
        """Combine multiple agent responses into a coherent message"""
        if not responses:
            return "I apologize, but I couldn't process your request at this time."
        
        if len(responses) == 1:
            return responses[0]
        
        # Simple concatenation with logical flow
        # In a production system, this would use an LLM to create coherent synthesis
        main_response = responses[0]
        additional_info = responses[1:]
        
        if additional_info:
            additional_text = " ".join(additional_info)
            return f"{main_response}\n\nAdditional information: {additional_text}"
        
        return main_response
    
    def get_agent_status(self) -> Dict[str, Any]:
        """Get status of all registered agents"""
        return {
            "registered_agents": list(self.agents.keys()),
            "active_sessions": len(self.active_sessions),
            "capabilities": self.agent_capabilities
        }
    
    async def clear_session(self, session_id: str):
        """Clear a customer session"""
        if session_id in self.active_sessions:
            del self.active_sessions[session_id]
            logger.info(f"Cleared session: {session_id}")
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.utcnow().isoformat()

    async def process_message(self, message: str, session_id: str, customer_id: Optional[str] = None, context: Optional[CustomerContext] = None, agent_type: Optional[str] = None) -> Dict[str, Any]:
        """Compatibility wrapper for chat endpoint.

        The chat endpoint calls `process_message(...)`. The orchestrator's
        main API is `process_customer_query(...)`. Provide a small adapter
        so existing endpoints continue to work.
        """
        # Always use RoutingAgent for agent selection, ignore agent_type from frontend
        cust_context = context or CustomerContext(customer_id=customer_id, session_id=session_id)
        logger.info(f"[DEBUG] Registered agents: {list(self.agents.keys())}")
        logger.info(f"[DEBUG] RoutingAgent will select agent (frontend agent_type ignored)")
        if hasattr(self, "routing_agent"):
            selected_agent = self.routing_agent.select_agent(message)
            logger.info(f"[RoutingAgent] Selected agent: {selected_agent.value}")
            if selected_agent in self.agents:
                response = await self._call_agent(selected_agent, message, cust_context)
                logger.info(f"Agent {selected_agent.value} response: {response}")
                result = {
                    "content": response.get("content"),
                    "status": response.get("status", "success"),
                    "agents_involved": [selected_agent.value],
                }
            else:
                logger.warning(f"[RoutingAgent] Selected agent '{selected_agent.value}' not registered.")
                result = {
                    "content": f"Agent '{selected_agent.value}' not available.",
                    "status": "error",
                    "agents_involved": [],
                }
        else:
            result = await self.process_customer_query(message, session_id=session_id, customer_context=cust_context)

        # Normalize the returned structure expected by chat endpoint
        logger.info(f"Normalized response: {result}")
        return {
            "response": result.get("content"),
            "status": result.get("status", "success"),
            "agents_involved": result.get("agents_involved", []),
            "intent": result.get("intent"),
            "confidence": result.get("confidence"),
            "agent_type": ",".join(result.get("agents_involved", [])) if result.get("agents_involved") else "orchestrator"
        }


# Global orchestrator instance
orchestrator = AgentOrchestrator()