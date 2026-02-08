"""Policy-enhanced router implementation with native function calling."""
from typing import List
import json
from .prompt_router import PromptOnlyRouter
from .base import RouterResponse, ConversationMessage
from tools.policy import PolicyDocument
import config


class PolicyRouter(PromptOnlyRouter):
    """Router with tool policy documents using native function calling."""
    
    def __init__(self, model: str):
        super().__init__(model)
        self.policy_doc = PolicyDocument()
    
    def route(
        self,
        user_message: str,
        conversation_history: List[ConversationMessage]
    ) -> RouterResponse:
        """Route with policy context using native function calling."""
        system_prompt = """You are a tool routing assistant. Analyze the user's message and decide whether to call a tool.

If the user is asking for an action, select the appropriate tool and extract the required parameters.
If the user is just acknowledging or saying thanks, don't call any tool.

Follow the tool usage policies provided below."""
        
        # Add policy documents
        policies = self.policy_doc.get_all_policies()
        policy_text = "\n\n".join(policies)
        system_prompt += f"\n\n## Tool Usage Policies:\n{policy_text}"
        
        # Build messages
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history
        for msg in conversation_history:
            messages.append({"role": msg.role, "content": msg.content})
        
        # Add current user message
        messages.append({"role": "user", "content": user_message})
        
        # Get available tools
        tools = self._get_available_tools()
        
        # Call LLM with function calling
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools,
                tool_choice="auto",
                temperature=config.TEMPERATURE,
                max_tokens=config.MAX_TOKENS
            )
            
            # Parse response
            message = response.choices[0].message
            
            # Check if tool was called
            if message.tool_calls:
                tool_call = message.tool_calls[0]
                function_name = tool_call.function.name
                
                try:
                    arguments = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    arguments = {}
                
                return RouterResponse(
                    decision="call",
                    tool_name=function_name,
                    arguments=arguments,
                    confidence=0.95,
                    reasoning=f"Native function call to {function_name}"
                )
            else:
                return RouterResponse(
                    decision="no_call",
                    tool_name=None,
                    arguments=None,
                    confidence=0.9,
                    reasoning="No tool needed"
                )
            
        except Exception as e:
            print(f"Error in policy router: {e}")
            return RouterResponse(
                decision="no_call",
                confidence=0.0,
                reasoning=f"Error: {str(e)}"
            )
