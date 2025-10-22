"""
Agent registry: import agent instances and register them with the global orchestrator.
This module is safe to import multiple times; registration is idempotent.
"""
import logging

from app.agents.orchestrator import orchestrator, AgentType

logger = logging.getLogger(__name__)


try:
    # Import agent instances
    from app.agents.customer_service import customer_service_agent
    from app.agents.policy_expert import policy_expert_agent
    from app.agents.compliance import compliance_agent
    from app.agents.personalization import personalization_agent
    from app.agents.data_manager import data_manager_agent
    from app.agents.routing_agent import routing_agent
except Exception as e:
    # If imports fail, log and re-raise so startup will show the issue
    logger.debug(f"Agent imports deferred or failed: {e}")
    raise


def register_all_agents() -> None:
    """Register built-in agents with the global orchestrator.

    Calling this multiple times is harmless; register_agent simply overwrites
    the mapping for the given AgentType.
    """
    try:
        logger.debug(f"Registering customer_service_agent: {customer_service_agent}")
        orchestrator.register_agent(AgentType.CUSTOMER_SERVICE, customer_service_agent)

        logger.debug(f"Registering policy_expert_agent: {policy_expert_agent}")
        orchestrator.register_agent(AgentType.POLICY_EXPERT, policy_expert_agent)

        logger.debug(f"Registering compliance_agent: {compliance_agent}")
        orchestrator.register_agent(AgentType.COMPLIANCE, compliance_agent)

        logger.debug(f"Registering personalization_agent: {personalization_agent}")
        orchestrator.register_agent(AgentType.PERSONALIZATION, personalization_agent)

        logger.debug(f"Registering data_manager_agent: {data_manager_agent}")
        orchestrator.register_agent(AgentType.DATA_MANAGER, data_manager_agent)

        logger.debug(f"Registering routing_agent: {routing_agent}")
        # Not registered as a normal agent type, but available for orchestrator
        orchestrator.routing_agent = routing_agent

        logger.info("Registered all agents: customer_service, policy_expert, compliance, personalization, data_manager, routing_agent")
    except Exception as e:
        logger.error(f"Failed to register agents: {e}")


# Register at import time (safe for startup)
register_all_agents()
