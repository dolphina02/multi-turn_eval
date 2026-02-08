"""Base classes for scenario definitions."""
from typing import Optional, Dict, Any, List
from pydantic import BaseModel


class ExpectedCall(BaseModel):
    """Expected tool call for a turn."""
    decision: str  # "call" or "no_call"
    tool_name: Optional[str] = None
    arguments: Optional[Dict[str, Any]] = None
    
    def matches_tool(self, actual_tool: Optional[str]) -> bool:
        """Check if tool name matches."""
        if self.decision == "no_call":
            return actual_tool is None
        return self.tool_name == actual_tool
    
    def matches_arguments(self, actual_args: Optional[Dict[str, Any]]) -> bool:
        """Check if required arguments are present and correct."""
        if self.decision == "no_call":
            return actual_args is None or len(actual_args) == 0
        
        if not self.arguments or not actual_args:
            return self.arguments == actual_args
        
        # Check all expected arguments are present with correct values
        for key, expected_value in self.arguments.items():
            if key not in actual_args:
                return False
            # Allow flexible matching for complex types
            if actual_args[key] != expected_value:
                return False
        return True


class Turn(BaseModel):
    """A single turn in a conversation."""
    turn_number: int
    user_message: str
    expected_call: ExpectedCall
    context: Optional[Dict[str, Any]] = None  # Additional context for this turn


class Scenario(BaseModel):
    """A multi-turn conversation scenario."""
    name: str
    description: str
    domain: str
    turns: List[Turn]
    
    def __len__(self) -> int:
        return len(self.turns)
    
    def get_turn(self, turn_number: int) -> Turn:
        """Get a specific turn by number."""
        for turn in self.turns:
            if turn.turn_number == turn_number:
                return turn
        raise ValueError(f"Turn {turn_number} not found in scenario {self.name}")
