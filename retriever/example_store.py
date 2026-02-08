"""Example store for few-shot retrieval."""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class Example(BaseModel):
    """A few-shot example."""
    user_message: str
    tool_name: Optional[str]
    arguments: Optional[Dict[str, Any]]
    context: Optional[str] = None


class ExampleStore:
    """Store and retrieve few-shot examples."""
    
    def __init__(self):
        self.examples: List[Example] = []
        self._load_default_examples()
    
    def _load_default_examples(self):
        """Load default examples."""
        self.examples = [
            # Insurance examples
            Example(
                user_message="I need to file a new home insurance claim for water damage",
                tool_name="create_claim",
                arguments={"claim_type": "home", "incident_type": "water_damage"},
                context="Starting a new claim"
            ),
            Example(
                user_message="What's the risk level for this $25,000 claim?",
                tool_name="assess_claim_risk",
                arguments={"claim_id": "home_water_damage", "damage_amount": 25000},
                context="After creating a claim"
            ),
            Example(
                user_message="Please transcribe the customer's voicemail",
                tool_name="transcribe_audio",
                arguments={"audio_source": "customer_voicemail", "extract_entities": True},
                context="Processing customer communication"
            ),
            Example(
                user_message="Remove all personal information from the transcript",
                tool_name="mask_pii",
                arguments={"text_source": "transcript", "pii_types": ["ssn", "phone", "address"]},
                context="After transcription"
            ),
            # ITSM examples
            Example(
                user_message="Provision 1TB of storage for the staging database",
                tool_name="create_storage_request",
                arguments={"environment": "staging", "resource_type": "database_storage", "size_gb": 1000},
                context="Infrastructure provisioning"
            ),
            Example(
                user_message="Set autoscaling from 2 to 8 pods when memory exceeds 80%",
                tool_name="update_hpa_config",
                arguments={"min_replicas": 2, "max_replicas": 8, "metric_type": "memory", "threshold": 80},
                context="Configuring autoscaling"
            ),
            Example(
                user_message="This needs approval from the platform team",
                tool_name="submit_change_approval",
                arguments={"change_type": "infrastructure", "approver_group": "platform_team", "priority": "normal"},
                context="Submitting for approval"
            ),
            # No-call examples
            Example(
                user_message="Thanks for your help!",
                tool_name=None,
                arguments=None,
                context="Conversation ending"
            ),
            Example(
                user_message="Got it, that makes sense",
                tool_name=None,
                arguments=None,
                context="Acknowledgment"
            ),
        ]
    
    def add_example(self, example: Example):
        """Add a new example."""
        self.examples.append(example)
    
    def retrieve_similar(self, query: str, top_k: int = 2) -> List[Example]:
        """Retrieve similar examples using simple keyword matching."""
        from retriever.simple_retriever import SimpleRetriever
        
        # Use simple keyword matching
        retriever = SimpleRetriever(
            tool_chunks=[ex.user_message for ex in self.examples],
            policy_chunks=[]
        )
        
        query_keywords = retriever._extract_keywords(query)
        
        # Score examples
        scored_examples = [
            (example, retriever._score_chunk(example.user_message, query_keywords))
            for example in self.examples
        ]
        
        # Sort and return top-k
        scored_examples.sort(key=lambda x: x[1], reverse=True)
        return [ex for ex, score in scored_examples[:top_k] if score > 0]
    
    def format_examples(self, examples: List[Example]) -> str:
        """Format examples for prompt."""
        formatted = "## Similar Examples:\n\n"
        for i, ex in enumerate(examples, 1):
            formatted += f"Example {i}:\n"
            formatted += f"User: {ex.user_message}\n"
            if ex.tool_name:
                formatted += f"Tool: {ex.tool_name}\n"
                formatted += f"Arguments: {ex.arguments}\n"
            else:
                formatted += "Decision: no_call\n"
            formatted += "\n"
        return formatted
