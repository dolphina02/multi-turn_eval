"""Prompt-only router implementation with native function calling."""
from typing import List, Dict, Any, Optional
import json
from openai import OpenAI
from .base import Router, RouterResponse, ConversationMessage
import config


class PromptOnlyRouter(Router):
    """Router using native function calling."""
    
    def __init__(self, model: str = config.DEFAULT_MODEL):
        super().__init__(
            model=model,
            api_key=config.OPENROUTER_API_KEY,
            base_url=config.OPENROUTER_BASE_URL
        )
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
    
    def _build_tool_schema(self, tool_name: str, tool_description: str, parameters: Dict[str, Any]) -> Dict:
        """Build OpenAI function schema for a tool."""
        # Convert our parameter format to JSON schema
        properties = {}
        required = []
        
        for param_name, param_type in parameters.items():
            # Simple type mapping
            if "string" in param_type.lower():
                properties[param_name] = {"type": "string", "description": param_type}
            elif "number" in param_type.lower() or "int" in param_type.lower():
                properties[param_name] = {"type": "number", "description": param_type}
            elif "boolean" in param_type.lower():
                properties[param_name] = {"type": "boolean", "description": param_type}
            elif "array" in param_type.lower():
                properties[param_name] = {"type": "array", "items": {"type": "string"}, "description": param_type}
            elif "object" in param_type.lower():
                properties[param_name] = {"type": "object", "description": param_type}
            else:
                properties[param_name] = {"type": "string", "description": param_type}
            
            required.append(param_name)
        
        return {
            "type": "function",
            "function": {
                "name": tool_name,
                "description": tool_description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required
                }
            }
        }
    
    def _get_available_tools(self) -> List[Dict]:
        """Get all available tools as OpenAI function schemas."""
        from tools.catalog import ToolCatalog
        catalog = ToolCatalog()
        tools = catalog.get_all_tools()
        
        tool_schemas = []
        for tool in tools:
            schema = self._build_tool_schema(tool.name, tool.description, tool.parameters)
            tool_schemas.append(schema)
        
        return tool_schemas
    
    def route(
        self,
        user_message: str,
        conversation_history: List[ConversationMessage]
    ) -> RouterResponse:
        """Route using native function calling."""
        system_prompt = """You are a tool routing assistant. Analyze the user's message and decide whether to call a tool.

If the user is asking for an action, select the appropriate tool and extract the required parameters.
If the user is just acknowledging or saying thanks, don't call any tool."""
        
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
                    confidence=0.95,  # Native function calling is high confidence
                    reasoning=f"Native function call to {function_name}"
                )
            else:
                # No tool called
                return RouterResponse(
                    decision="no_call",
                    tool_name=None,
                    arguments=None,
                    confidence=0.9,
                    reasoning="No tool needed"
                )
            
        except Exception as e:
            print(f"Error in router: {e}")
            return RouterResponse(
                decision="no_call",
                confidence=0.0,
                reasoning=f"Error: {str(e)}"
            )
