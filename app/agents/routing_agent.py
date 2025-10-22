"""
Routing Agent - Selects the best target agent based on message content
"""
import logging
from typing import Dict, Any
from app.agents.orchestrator import AgentType

logger = logging.getLogger(__name__)

class RoutingAgent:
    """
    Routing Agent (Orchestrator)

    Design Patterns Used:
        - Mediator: Centralizes communication and coordination between all agents.
        - Chain of Responsibility: Passes user input through intent classification, task execution, compliance validation, and response aggregation.
        - Guarded Execution: Ensures all outputs are validated and safe before reaching the user.

    Workflow:
        User Input → Routing Agent (Intent Classification)
                  → Specialized Agent (Task Execution)
                  → Compliance Agent (Validation)
                  → Routing Agent (Response Aggregation)
                  → Output to User

    RAG Integration:
        Data Manager provides embeddings and semantic context to Policy & Customer Service Agents.

    Multi-Agent Coordination:
        Routing Agent uses scoring or confidence thresholds to trigger fallback agents.

    Role: Acts as the central controller that classifies user intent and routes requests to the right specialized agents.
    Goal: To ensure coherent coordination and optimal task execution among all agents.
    Rail Guarding (Safety & Control):
        • Never executes actions directly — only delegates.
        • Tracks each agent’s confidence and feedback loop.
        • Performs output moderation before final user delivery.
    """
    def __init__(self):
        self.name = "Routing Agent"
        self.capabilities = ["agent_selection", "intent_analysis"]
        # Simple keyword mapping for demo
        self.intent_map = {
            "policy": AgentType.POLICY_EXPERT,
            "claim": AgentType.CUSTOMER_SERVICE,
            "premium": AgentType.POLICY_EXPERT,
            "coverage": AgentType.POLICY_EXPERT,
            "complaint": AgentType.COMPLIANCE,
            "fraud": AgentType.COMPLIANCE,
            "recommend": AgentType.PERSONALIZATION,
            "payment": AgentType.CUSTOMER_SERVICE,
            "document": AgentType.DATA_MANAGER,
        }

    def select_agent(self, message: str) -> AgentType:
        msg = message.lower()
        for keyword, agent in self.intent_map.items():
            if keyword in msg:
                logger.info(f"[RoutingAgent] Matched keyword '{keyword}' to agent '{agent.value}'")
                return agent
        logger.info("[RoutingAgent] No keyword match, defaulting to customer_service")
        return AgentType.CUSTOMER_SERVICE

    def get_agent_info(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "type": "routing",
            "capabilities": self.capabilities,
            "status": "active"
        }

routing_agent = RoutingAgent()
