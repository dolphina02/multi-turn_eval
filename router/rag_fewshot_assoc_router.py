"""RAG + Few-shot + Association router with native function calling."""
from typing import List
import json
from .rag_assoc_router import RAGAssocRouter
from .base import RouterResponse, ConversationMessage
from retriever.example_store import ExampleStore
import config


class RAGFewshotAssocRouter(RAGAssocRouter):
    """Router with RAG + few-shot + association-based candidate narrowing using native function calling."""
    
    def __init__(self, model: str):
        super().__init__(model)
        self.example_store = ExampleStore()
    
    def route(
        self,
        user_message: str,
        conversation_history: List[ConversationMessage]
    ) -> RouterResponse:
        """Route with RAG + few-shot + association using native function calling."""
        system_prompt = """You are a tool routing assistant. Analyze the user's message and decide whether to call a tool.

You will be provided with a focused set of relevant tools based on the conversation context, along with policies and example interactions.
Learn from the examples and select the most appropriate tool with correct parameters.

If the user is just acknowledging or saying thanks, don't call any tool."""
        
        # Get candidate tools
        candidates = self._get_candidate_tools(user_message)
        self._current_candidates = candidates
        
        # Retrieve policies
        retrieved_policies = self.retriever.retrieve_policies(
            query=user_message,
            top_k=config.TOP_K_POLICY
        )
        
        # Retrieve similar examples
        examples = self.example_store.retrieve_similar(
            query=user_message,
            top_k=config.TOP_K_EXAMPLES
        )
        
        # Add retrieved policies to system prompt
        if retrieved_policies:
            policies_text = "\n\n".join(retrieved_policies)
            system_prompt += f"\n\n## Relevant Policies:\n{policies_text}"
        
        # Add examples to system prompt
        if examples:
            examples_text = self.example_store.format_examples(examples)
            system_prompt += f"\n\n{examples_text}"
        
        # Build messages
        messages = [{"role": "system", "content": system_prompt}]
        
        for msg in conversation_history:
            messages.append({"role": msg.role, "content": msg.content})
        
        messages.append({"role": "user", "content": user_message})
        
        # Get candidate tool schemas
        tools = self._build_candidate_tool_schemas(candidates)
        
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
            
            message = response.choices[0].message
            
            if message.tool_calls:
                tool_call = message.tool_calls[0]
                function_name = tool_call.function.name
                
                try:
                    arguments = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    arguments = {}
                
                # Update previous tools
                self.previous_tools.append(function_name)
                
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
            print(f"Error in RAG+fewshot+assoc router: {e}")
            return RouterResponse(
                decision="no_call",
                confidence=0.0,
                reasoning=f"Error: {str(e)}"
            )
