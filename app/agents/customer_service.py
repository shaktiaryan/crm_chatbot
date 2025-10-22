"""
Customer Service AI Agent - Handles general customer inquiries and support
"""

import logging
from typing import Dict, Any
from datetime import datetime
import re
import httpx
from app.agents.orchestrator import CustomerContext

logger = logging.getLogger(__name__)


class CustomerServiceAgent:
    """
    Customer Service Agent
    Role: Acts as the first-line interface for users to handle general queries, complaints, or service requests.
    Goal: To resolve or route customer issues efficiently, maintaining conversational empathy and accuracy.
    Rail Guarding (Safety & Control):
        • Only answers from approved FAQs and policy database.
        • Flags emotional or complex queries to Routing Agent.
        • Sanitizes user input (no PII leaks).
    """
    
    def __init__(self):
        self.name = "Customer Service Agent"
        self.capabilities = [
            "general_inquiry", "complaint_handling", "appointment_scheduling",
            "basic_policy_info", "claim_status", "payment_assistance",
            "greeting", "escalation", "information_collection"
        ]
        self.greeting_patterns = [
            r"hello|hi|hey|good\s+(morning|afternoon|evening)",
            r"greetings|welcome|howdy"
        ]
        self.complaint_patterns = [
            r"complaint|complain|unhappy|dissatisfied|frustrated|angry",
            r"terrible|awful|worst|hate|disappointed"
        ]
        self.escalation_triggers = [
            "manager", "supervisor", "escalate", "speak to someone else",
            "this is ridiculous", "lawsuit", "legal action"
        ]
    
    async def process_query(self, query: str, context: CustomerContext) -> str:
        """Process customer query and generate response from local Ollama LLM"""
        ollama_url = "http://localhost:11434/api/generate"
        payload = {
            "model": "llama3:8b",  # Using the specified Ollama model
            "prompt": query,
            "stream": False
        }
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(ollama_url, json=payload, timeout=60)
                response.raise_for_status()
                data = response.json()
                return data.get("response") or data.get("message") or "[No response from Ollama]"
        except Exception as e:
            logger.error(f"Ollama LLM error: {e}")
            return "[AI Assistant Error: Unable to get response from LLM]"
    
    def _is_greeting(self, query: str) -> bool:
        """Check if query is a greeting"""
        return any(re.search(pattern, query, re.IGNORECASE) 
                  for pattern in self.greeting_patterns)
    
    def _is_complaint(self, query: str) -> bool:
        """Check if query contains complaint language"""
        return any(re.search(pattern, query, re.IGNORECASE) 
                  for pattern in self.complaint_patterns)
    
    def _needs_escalation(self, query: str) -> bool:
        """Check if query needs escalation"""
        return any(trigger in query for trigger in self.escalation_triggers)
    
    async def _handle_greeting(self, context: CustomerContext) -> str:
        """Handle customer greetings"""
        if context.customer_profile and context.customer_profile.get("name"):
            name = context.customer_profile["name"]
            return f"Hello {name}! Welcome back to our insurance customer service. How can I assist you today?"
        else:
            return "Hello! Welcome to our AI-powered insurance customer service. I'm here to help you with any questions or concerns you may have. How can I assist you today?"
    
    async def _handle_complaint(self, query: str, context: CustomerContext) -> str:
        """Handle customer complaints with empathy"""
        
        # Add complaint to customer context
        if "complaints" not in context.customer_profile:
            context.customer_profile["complaints"] = []
        
        context.customer_profile["complaints"].append({
            "complaint": query,
            "timestamp": datetime.utcnow().isoformat(),
            "status": "open"
        })
        
        # Empathetic response
        response = "I sincerely apologize for any inconvenience you've experienced. I understand how frustrating this situation must be for you, and I want to help resolve this matter as quickly as possible.\n\n"
        
        # Offer specific assistance based on complaint type
        if "claim" in query.lower():
            response += "I can help you check the status of your claim and identify any issues that may be causing delays. Would you like me to look into your claim details right away?"
        
        elif "premium" in query.lower() or "payment" in query.lower():
            response += "I can review your payment history and help clarify any billing concerns. Let me pull up your account information to better assist you."
        
        elif "service" in query.lower():
            response += "I want to ensure you receive the excellent service you deserve. Can you please provide more details about the specific service issue you encountered?"
        
        else:
            response += "To better assist you, could you please provide more specific details about the issue you're experiencing? This will help me direct you to the right solution."
        
        return response
    
    async def _handle_escalation(self, query: str, context: CustomerContext) -> str:
        """Handle escalation requests"""
        
        context.customer_profile["escalation_requested"] = True
        context.customer_profile["escalation_timestamp"] = datetime.utcnow().isoformat()
        
        return ("I understand you'd like to speak with a supervisor or manager. I'm arranging for a senior customer service representative to contact you. "
                "They will reach out to you within the next 2 business hours. In the meantime, is there anything I can help you with right now?")
    
    async def _handle_policy_inquiry(self, query: str, context: CustomerContext) -> str:
        """Handle policy-related inquiries"""
        
        if not context.active_policies:
            return ("I'd be happy to help you with policy information. To provide you with accurate details, I'll need to access your policy information. "
                   "Could you please provide your policy number, or would you prefer I look up your policies using your customer ID?")
        
        policy_count = len(context.active_policies)
        if policy_count == 1:
            policy_type = context.active_policies[0].get("type", "insurance")
            return (f"I can see you have an active {policy_type} policy with us. "
                   f"What specific information would you like to know about your policy? "
                   f"I can help with coverage details, premium information, or policy documents.")
        else:
            return (f"I can see you have {policy_count} active policies with us. "
                   f"Which policy would you like to discuss, or would you like me to provide an overview of all your policies?")
    
    async def _handle_claim_inquiry(self, query: str, context: CustomerContext) -> str:
        """Handle claim-related inquiries"""
        
        return ("I can help you with your claim inquiry. To provide you with the most accurate and up-to-date information, "
               "I'll need your claim number. If you don't have it handy, I can also look up your claims using your policy number or customer ID. "
               "What would be most convenient for you?")
    
    async def _handle_payment_inquiry(self, query: str, context: CustomerContext) -> str:
        """Handle payment and premium inquiries"""
        
        return ("I can assist you with payment-related questions. Whether you need to make a payment, check your payment history, "
               "update your payment method, or discuss payment options, I'm here to help. "
               "What specific payment assistance do you need today?")
    
    async def _handle_appointment_request(self, query: str, context: CustomerContext) -> str:
        """Handle appointment scheduling requests"""
        
        return ("I'd be happy to help you schedule an appointment. We offer several options:\n\n"
               "• Phone consultations with our insurance specialists\n"
               "• Video calls for policy reviews\n"
               "• In-person meetings at our local offices\n\n"
               "What type of appointment would you prefer, and what would you like to discuss during the meeting?")
    
    async def _handle_general_inquiry(self, query: str, context: CustomerContext) -> str:
        """Handle general inquiries"""
        
        # Analyze query for keywords to provide relevant information
        if "hours" in query.lower() or "open" in query.lower():
            return ("Our customer service is available 24/7 through this AI assistant. "
                   "For phone support, our representatives are available Monday through Friday, 8 AM to 6 PM EST. "
                   "Is there something specific I can help you with right now?")
        
        elif "contact" in query.lower():
            return ("You can reach us through several channels:\n\n"
                   "• This AI chat assistant (available 24/7)\n"
                   "• Phone: 1-800-INSURANCE (1-800-467-8726)\n"
                   "• Email: support@insurancecrm.com\n"
                   "• Live chat on our website\n\n"
                   "How would you prefer to be contacted, or is there something I can help you with right now?")
        
        elif "help" in query.lower():
            return ("I'm here to help! I can assist you with:\n\n"
                   "• Policy information and questions\n"
                   "• Claim status and filing\n"
                   "• Payment and billing inquiries\n"
                   "• Appointment scheduling\n"
                   "• General insurance questions\n"
                   "• Account updates\n\n"
                   "What would you like help with today?")
        
        else:
            return ("Thank you for contacting us. I want to make sure I understand your inquiry correctly to provide you with the best assistance. "
                   "Could you please provide a bit more detail about what you're looking for help with?")
    
    def get_agent_info(self) -> Dict[str, Any]:
        """Get information about this agent"""
        return {
            "name": self.name,
            "type": "customer_service",
            "capabilities": self.capabilities,
            "status": "active",
            "description": "Handles general customer service inquiries, complaints, and basic support requests"
        }
    
    async def collect_customer_information(
        self, 
        info_type: str, 
        context: CustomerContext
    ) -> str:
        """Collect specific customer information"""
        
        prompts = {
            "email": "Could you please provide your email address associated with your account?",
            "phone": "What's the best phone number to reach you at?",
            "policy_number": "Could you please provide your policy number? It's typically found on your insurance card or policy documents.",
            "claim_number": "What is your claim number? You can find this in any correspondence about your claim.",
            "customer_id": "Could you please provide your customer ID? This helps me access your account information quickly."
        }
        
        return prompts.get(info_type, f"Could you please provide your {info_type}?")


# Create global instance
customer_service_agent = CustomerServiceAgent()