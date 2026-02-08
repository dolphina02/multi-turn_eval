"""Base router interface."""
from typing import Dict, Any, List, Optional
from pydantic import BaseModel
from abc import ABC, abstractmethod


class RouterResponse(BaseModel):
    """Router decision output."""
    decision: str  # "call" or "no_call"
    tool_name: Optional[str] = None
    arguments: Optional[Dict[str, Any]] = None
    confidence: float = 0.0
    reasoning: Optional[str] = None


class ConversationMessage(BaseModel):
    """A message in the conversation history."""
    role: str  # "user" or "assistant"
    content: str


class Router(ABC):
    """Base router interface."""
    
    def __init__(self, model: str, api_key: str, base_url: str):
        self.model = model
        self.api_key = api_key
        self.base_url = base_url
    
    @abstractmethod
    def route(
        self,
        user_message: str,
        conversation_history: List[ConversationMessage]
    ) -> RouterResponse:
        """
        Make a routing decision.
        
        Args:
            user_message: Current user input
            conversation_history: Previous conversation turns
            
        Returns:
            RouterResponse with decision, tool_name, arguments, and confidence
        """
        pass
    
    def _build_system_prompt(self) -> str:
        """Build the base system prompt."""
        return """You are a tool routing assistant. Your job is to analyze user messages and decide whether to call a tool.

Output your decision as JSON with this exact structure:
{
    "decision": "call" or "no_call",
    "tool_name": "tool_name_here" (only if decision is "call"),
    "arguments": {"arg1": "value1"} (only if decision is "call"),
    "confidence": 0.95,
    "reasoning": "brief explanation"
}

Rules:
- Use "no_call" for greetings, acknowledgments, thank you messages, or clarifying questions
- Use "call" when the user requests an action that matches a tool
- Extract arguments from the user message
- Confidence should reflect how certain you are (0.0 to 1.0)
- Only output valid JSON, nothing else"""
