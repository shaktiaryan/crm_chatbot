"""
Policy Expert AI Agent - Specialized in insurance policy analysis and recommendations
"""
import logging
from typing import Dict, Any, List


from app.agents.orchestrator import CustomerContext
from app.rag.pipeline import RAGPipeline

logger = logging.getLogger(__name__)


class PolicyExpertAgent:
    """AI Agent specialized in insurance policy expertise"""

    def __init__(self, rag_pipeline: RAGPipeline = None):
        self.name = "Policy Expert Agent"
        self.capabilities = [
            "policy_recommendation", "coverage_analysis", "premium_calculation",
            "policy_comparison", "underwriting_guidance", "risk_assessment",
            "policy_optimization", "coverage_gaps"
        ]

        # Policy type configurations
        self.policy_types = {
            "auto": {
                "required_coverage": ["liability", "collision", "comprehensive"],
                "optional_coverage": ["rental", "roadside", "gap"],
                "factors": ["age", "driving_record", "vehicle_type", "location"]
            },
            "home": {
                "required_coverage": ["dwelling", "personal_property", "liability"],
                "optional_coverage": ["flood", "earthquake", "jewelry"],
                "factors": ["home_value", "location", "age_of_home", "safety_features"]
            },
            "life": {
                "required_coverage": ["death_benefit"],
                "optional_coverage": ["accidental_death", "disability", "critical_illness"],
                "factors": ["age", "health", "lifestyle", "dependents"]
            },
            "health": {
                "required_coverage": ["medical", "prescription", "emergency"],
                "optional_coverage": ["dental", "vision", "mental_health"],
                "factors": ["age", "pre_existing_conditions", "family_history"]
            }
        }

        # Injected RAG pipeline for document search/retrieval
        self.rag_pipeline = rag_pipeline

    def set_rag_pipeline(self, rag_pipeline: RAGPipeline):
        """Set or update the RAGPipeline instance for this agent."""
        self.rag_pipeline = rag_pipeline
    
    async def process_query(self, query: str, context: CustomerContext) -> str:
        """Process policy-related queries"""
        
        query_lower = query.lower()
        
        if "recommend" in query_lower or "suggest" in query_lower:
            return await self._handle_policy_recommendation(query, context)
        
        elif "compare" in query_lower or "comparison" in query_lower:
            return await self._handle_policy_comparison(query, context)
        
        elif "coverage" in query_lower:
            return await self._handle_coverage_analysis(query, context)
        
        elif "premium" in query_lower or "cost" in query_lower:
            return await self._handle_premium_inquiry(query, context)
        
        elif "claim" in query_lower:
            return await self._handle_claims_guidance(query, context)
        
        elif "benefit" in query_lower:
            return await self._handle_benefits_explanation(query, context)
        
        else:
            return await self._handle_general_policy_question(query, context)
    
    async def _handle_policy_recommendation(self, query: str, context: CustomerContext) -> str:
        """Provide policy recommendations based on customer profile, using RAG if available"""
        profile = context.customer_profile
        existing_policies = context.active_policies
        recommendations = []

        # Use RAGPipeline to retrieve relevant policy documents if available
        rag_results = None
        if self.rag_pipeline:
            try:
                rag_query = f"policy recommendation for profile: {profile}"
                rag_results = await self.rag_pipeline.search_knowledge_base(rag_query, max_results=3)
            except Exception as e:
                logger.error(f"RAGPipeline error in policy recommendation: {e}")

        # Check for coverage gaps (original logic)
        if not self._has_policy_type(existing_policies, "auto") and self._likely_needs_auto(profile):
            recommendations.append({
                "type": "auto",
                "reason": "Vehicle ownership detected",
                "priority": "high"
            })
        if not self._has_policy_type(existing_policies, "home") and self._likely_needs_home(profile):
            recommendations.append({
                "type": "home",
                "reason": "Property ownership or rental detected",
                "priority": "high"
            })
        if not self._has_policy_type(existing_policies, "life") and self._likely_needs_life(profile):
            recommendations.append({
                "type": "life",
                "reason": "Family dependents detected",
                "priority": "medium"
            })

        response = ""
        if recommendations:
            response += "Based on your profile analysis, I recommend considering the following insurance policies:\n\n"
            for rec in recommendations:
                response += f"• **{rec['type'].title()} Insurance** ({rec['priority']} priority)\n"
                response += f"  Reason: {rec['reason']}\n"
                response += f"  Benefits: {self._get_policy_benefits(rec['type'])}\n\n"
        else:
            response += ("Based on your current policy portfolio, you appear to have good coverage across major insurance categories. "
                        "I can help you review your existing policies for optimization opportunities or discuss specific coverage needs you might have.\n")

        # If RAG results are available, append them to the response
        if rag_results:
            response += "\nRelevant policy documents from our knowledge base:\n"
            for i, doc in enumerate(rag_results, 1):
                content = doc.get("content", "[No content]")
                meta = doc.get("metadata", {})
                source = meta.get("source", f"Document {i}")
                response += f"\n[{source}]\n{content[:500]}"
                if len(content) > 500:
                    response += "..."
            response += "\n\nWould you like more details from any of these documents?"
        else:
            response += "\nWould you like me to provide detailed information about any of these recommendations?"

        return response
    
    async def _handle_policy_comparison(self, query: str, context: CustomerContext) -> str:
        """Compare different policy options"""
        
        return ("I can help you compare different policy options. To provide you with the most accurate comparison, I'll need to know:\n\n"
               "• Which type of insurance are you comparing (auto, home, life, health)?\n"
               "• What specific aspects are most important to you (coverage limits, premium cost, deductibles)?\n"
               "• Any specific policies or quotes you'd like me to review?\n\n"
               "This information will help me create a detailed comparison tailored to your needs.")
    
    async def _handle_coverage_analysis(self, query: str, context: CustomerContext) -> str:
        """Analyze coverage adequacy and gaps, using RAG if available"""
        existing_policies = context.active_policies
        if not existing_policies:
            return ("To analyze your coverage, I'll need information about your current policies. "
                    "Could you provide details about your existing insurance policies, or would you like me to help you identify what types of coverage you might need?")

        analysis = []
        for policy in existing_policies:
            policy_type = policy.get("type", "unknown")
            coverage_analysis = self._analyze_policy_coverage(policy)
            analysis.append(f"**{policy_type.title()} Policy Analysis:**\n{coverage_analysis}")

        response = "\n\n".join(analysis)

        # Use RAGPipeline to retrieve relevant policy documents for coverage analysis
        rag_results = None
        if self.rag_pipeline:
            try:
                # Build a query string that includes policy types and the user's question
                policy_types = ', '.join([p.get('type', 'unknown') for p in existing_policies])
                rag_query = f"coverage analysis for policies: {policy_types}. Question: {query}"
                rag_results = await self.rag_pipeline.search_knowledge_base(rag_query, max_results=3)
            except Exception as e:
                logger.error(f"RAGPipeline error in coverage analysis: {e}")

        if rag_results:
            response += "\n\nRelevant policy documents from our knowledge base:\n"
            for i, doc in enumerate(rag_results, 1):
                content = doc.get("content", "[No content]")
                meta = doc.get("metadata", {})
                source = meta.get("source", f"Document {i}")
                response += f"\n[{source}]\n{content[:500]}"
                if len(content) > 500:
                    response += "..."
            response += "\n\nWould you like more details from any of these documents?"
        else:
            response += "\n\nWould you like me to explain any specific coverage types or suggest improvements?"

        return response
    
    async def _handle_premium_inquiry(self, query: str, context: CustomerContext) -> str:
        """Handle premium calculation and cost inquiries"""
        
        return ("I can help you understand premium calculations and explore ways to optimize your insurance costs. Premium calculations consider several factors:\n\n"
               "**Auto Insurance:** Age, driving record, vehicle type, coverage limits, location\n"
               "**Home Insurance:** Property value, location, home age, safety features, coverage amounts\n"
               "**Life Insurance:** Age, health status, lifestyle, coverage amount, policy type\n"
               "**Health Insurance:** Age, location, plan type, coverage level, family size\n\n"
               "To provide specific premium estimates, I'll need details about the type of policy you're interested in and relevant personal information. "
               "Which type of insurance premium would you like to discuss?")
    
    async def _handle_claims_guidance(self, query: str, context: CustomerContext) -> str:
        """Provide guidance on claims and coverage"""
        
        return ("I can help you understand how claims work with your coverage. Here's what I can assist with:\n\n"
               "• **Claims Process:** Step-by-step guidance for filing claims\n"
               "• **Coverage Verification:** What's covered under your specific policies\n"
               "• **Deductible Information:** How deductibles affect your out-of-pocket costs\n"
               "• **Claim Timeline:** Expected timeframes for different types of claims\n"
               "• **Documentation:** What information you'll need to provide\n\n"
               "What specific aspect of claims would you like to learn more about?")
    
    async def _handle_benefits_explanation(self, query: str, context: CustomerContext) -> str:
        """Explain policy benefits and features"""
        
        return ("I can explain the benefits and features of different insurance policies. Here are the key benefits by insurance type:\n\n"
               "**Auto Insurance:**\n• Financial protection from accidents\n• Coverage for vehicle repairs/replacement\n• Liability protection\n• Medical expense coverage\n\n"
               "**Home Insurance:**\n• Property protection from disasters\n• Personal belongings coverage\n• Liability protection\n• Additional living expenses\n\n"
               "**Life Insurance:**\n• Financial security for beneficiaries\n• Estate planning benefits\n• Potential cash value growth\n• Tax advantages\n\n"
               "Which specific benefits would you like me to explain in more detail?")
    
    async def _handle_general_policy_question(self, query: str, context: CustomerContext) -> str:
        """Handle general policy questions"""
        
        return ("As your Policy Expert, I'm here to help with any insurance policy questions. I can assist with:\n\n"
               "• Policy recommendations based on your needs\n"
               "• Coverage analysis and gap identification\n"
               "• Premium calculation factors\n"
               "• Policy comparisons and options\n"
               "• Claims guidance and coverage verification\n"
               "• Policy optimization strategies\n\n"
               "Please feel free to ask me anything specific about insurance policies, and I'll provide detailed, expert guidance tailored to your situation.")
    
    def _has_policy_type(self, policies: List[Dict], policy_type: str) -> bool:
        """Check if customer has a specific policy type"""
        return any(policy.get("type") == policy_type for policy in policies)
    
    def _likely_needs_auto(self, profile: Dict) -> bool:
        """Determine if customer likely needs auto insurance"""
        indicators = [
            profile.get("has_vehicle", False),
            profile.get("age", 0) >= 16,
            "driver" in str(profile).lower(),
            "car" in str(profile).lower(),
            "vehicle" in str(profile).lower()
        ]
        return any(indicators)
    
    def _likely_needs_home(self, profile: Dict) -> bool:
        """Determine if customer likely needs home insurance"""
        indicators = [
            profile.get("homeowner", False),
            profile.get("renter", False),
            "house" in str(profile).lower(),
            "home" in str(profile).lower(),
            "apartment" in str(profile).lower()
        ]
        return any(indicators)
    
    def _likely_needs_life(self, profile: Dict) -> bool:
        """Determine if customer likely needs life insurance"""
        indicators = [
            profile.get("married", False),
            profile.get("has_children", False),
            profile.get("age", 0) >= 25,
            len(profile.get("dependents", [])) > 0
        ]
        return any(indicators)
    
    def _get_policy_benefits(self, policy_type: str) -> str:
        """Get key benefits for a policy type"""
        benefits = {
            "auto": "Accident protection, vehicle coverage, liability protection",
            "home": "Property protection, personal belongings, liability coverage",
            "life": "Financial security for family, estate planning benefits",
            "health": "Medical expense coverage, preventive care, prescription drugs"
        }
        return benefits.get(policy_type, "Comprehensive protection and peace of mind")
    
    def _analyze_policy_coverage(self, policy: Dict) -> str:
        """Analyze a specific policy's coverage"""
        policy_type = policy.get("type", "unknown")
        coverage_limit = policy.get("coverage_limit", "Not specified")
        deductible = policy.get("deductible", "Not specified")
        
        analysis = f"Coverage Limit: {coverage_limit}\n"
        analysis += f"Deductible: {deductible}\n"
        
        if policy_type in self.policy_types:
            required_coverage = self.policy_types[policy_type]["required_coverage"]
            optional_coverage = self.policy_types[policy_type]["optional_coverage"]
            
            analysis += f"Required Coverage: {', '.join(required_coverage)}\n"
            analysis += f"Optional Coverage Available: {', '.join(optional_coverage)}"
        
        return analysis
    
    def get_agent_info(self) -> Dict[str, Any]:
        """Get information about this agent"""
        return {
            "name": self.name,
            "type": "policy_expert",
            "capabilities": self.capabilities,
            "status": "active",
            "description": "Provides expert guidance on insurance policies, coverage analysis, and recommendations"
        }


# Create global instance
policy_expert_agent = PolicyExpertAgent()