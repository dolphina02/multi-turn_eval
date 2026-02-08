"""RAG-enhanced router implementation with native function calling."""
from typing import List, Dict
import json
from .prompt_router import PromptOnlyRouter
from .base import RouterResponse, ConversationMessage
from tools.catalog import ToolCatalog
from tools.policy import PolicyDocument
from retriever.simple_retriever import SimpleRetriever
import config


class RAGRouter(PromptOnlyRouter):
    """Router with RAG retrieval of tools and policies using native function calling."""
    
    def __init__(self, model: str):
        super().__init__(model)
        self.tool_catalog = ToolCatalog()
        self.policy_doc = PolicyDocument()
        
        # Initialize retriever
        self.retriever = SimpleRetriever(
            tool_chunks=self.tool_catalog.to_text_chunks(),
            policy_chunks=self.policy_doc.to_text_chunks()
        )
    
    def _get_retrieved_tool_schemas(self, user_message: str) -> List[Dict]:
        """Get tool schemas for retrieved tools only."""
        retrieved_tools = self.retriever.retrieve_tools(
            query=user_message,
            top_k=config.TOP_K_TOOLS
        )
        
        tool_schemas = []
        for tool_chunk in retrieved_tools:
            # Extract tool name from chunk
            tool_name = tool_chunk.split("\n")[0].replace("Tool: ", "").strip()
            tool = self.tool_catalog.get_tool(tool_name)
            if tool:
                schema = self._build_tool_schema(tool.name, tool.description, tool.parameters)
                tool_schemas.append(schema)
        
        return tool_schemas
    
    def route(
        self,
        user_message: str,
        conversation_history: List[ConversationMessage]
    ) -> RouterResponse:
        """Route with RAG-retrieved context using native function calling."""
        system_prompt = """You are a tool routing assistant. Analyze the user's message and decide whether to call a tool.

You will be provided with relevant tools and policies based on the conversation context.
Select the most appropriate tool and extract the required parameters.

If the user is just acknowledging or saying thanks, don't call any tool."""
        
        # Retrieve relevant policies
        retrieved_policies = self.retriever.retrieve_policies(
            query=user_message,
            top_k=config.TOP_K_POLICY
        )
        
        # Add retrieved policies to system prompt
        if retrieved_policies:
            policies_text = "\n\n".join(retrieved_policies)
            system_prompt += f"\n\n## Relevant Policies:\n{policies_text}"
        
        # Build messages
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history
        for msg in conversation_history:
            messages.append({"role": msg.role, "content": msg.content})
        
        # Add current user message
        messages.append({"role": "user", "content": user_message})
        
        # Get retrieved tool schemas
        tools = self._get_retrieved_tool_schemas(user_message)
        
        # Call LLM with function calling
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools if tools else None,
                tool_choice="auto" if tools else "none",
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
            print(f"Error in RAG router: {e}")
            return RouterResponse(
                decision="no_call",
                confidence=0.0,
                reasoning=f"Error: {str(e)}"
            )
