"""RAG + Association-based candidate narrowing router with native function calling."""
from typing import List, Dict, Any
import json
from .prompt_router import PromptOnlyRouter
from .base import RouterResponse, ConversationMessage
from tools.association import ToolAssociationGraph
from tools.catalog import ToolCatalog
from tools.policy import PolicyDocument
from retriever.simple_retriever import SimpleRetriever
import config


class RAGAssocRouter(PromptOnlyRouter):
    """Router with RAG + association-based candidate narrowing using native function calling."""
    
    def __init__(self, model: str):
        super().__init__(model)
        self.tool_catalog = ToolCatalog()
        self.policy_doc = PolicyDocument()
        self.retriever = SimpleRetriever(
            tool_chunks=self.tool_catalog.to_text_chunks(),
            policy_chunks=self.policy_doc.to_text_chunks()
        )
        self.assoc_graph = ToolAssociationGraph(self.tool_catalog)
        self.previous_tools: List[str] = []
        self.candidate_top_n = config.CANDIDATE_TOP_N
    
    def _get_candidate_tools(self, user_message: str) -> List[str]:
        """Get candidate tools using association scoring."""
        # Retrieve relevant tools
        retrieved_tools = self.retriever.retrieve_tools(
            query=user_message,
            top_k=config.TOP_K_TOOLS * 2
        )
        
        # Convert to relevance scores
        query_relevance = []
        for i, tool_chunk in enumerate(retrieved_tools):
            tool_name = tool_chunk.split("\n")[0].replace("Tool: ", "").strip()
            relevance = 1.0 / (i + 1)
            query_relevance.append((tool_name, relevance))
        
        # Generate candidates using association graph
        candidates = self.assoc_graph.generate_candidates(
            query_relevance_scores=query_relevance,
            previous_tools=self.previous_tools,
            top_n=self.candidate_top_n
        )
        
        return candidates
    
    def _build_candidate_tool_schemas(self, candidates: List[str]) -> List[Dict]:
        """Build tool schemas only for candidate tools."""
        tool_schemas = []
        for tool_name in candidates:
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
        """Route with RAG + association-based candidate narrowing."""
        system_prompt = """You are a tool routing assistant. Analyze the user's message and decide whether to call a tool.

You will be provided with a focused set of relevant tools based on the conversation context.
Select the most appropriate tool and extract the required parameters.

If the user is just acknowledging or saying thanks, don't call any tool."""
        
        # Get candidate tools
        candidates = self._get_candidate_tools(user_message)
        self._current_candidates = candidates
        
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
                except:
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
            print(f"Error in RAG+assoc router: {e}")
            return RouterResponse(
                decision="no_call",
                confidence=0.0,
                reasoning=f"Error: {str(e)}"
            )
    
    def reset_conversation(self):
        """Reset conversation state for new scenario."""
        self.previous_tools = []
        self._current_candidates = []
    
    def get_current_candidates(self) -> List[str]:
        """Get current candidate list for evaluation."""
        return getattr(self, '_current_candidates', [])
