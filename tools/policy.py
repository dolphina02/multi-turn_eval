"""Tool usage policy documents."""
from typing import List


class PolicyDocument:
    """Tool usage policies and guidelines."""
    
    def __init__(self):
        self.policies = self._load_policies()
    
    def _load_policies(self) -> List[str]:
        """Load policy documents."""
        return [
            """
            POLICY: Insurance Claim Processing
            - Always create a claim before assessing risk
            - PII must be masked before storing any customer data
            - Risk assessment requires damage amount
            - Reports should only be generated after risk assessment
            - Timeline charts are optional visualization tools
            """,
            """
            POLICY: Audio Transcription
            - Transcription should extract entities when processing customer calls
            - Always mask PII from transcripts before storage
            - Transcripts are used as input for PII masking
            """,
            """
            POLICY: ITSM Change Management
            - Storage requests must specify environment and size
            - HPA changes require min/max replicas and metric thresholds
            - All infrastructure changes require approval before implementation
            - Check approval status before proceeding with changes
            - Monitoring should be set up after changes are approved
            """,
            """
            POLICY: Monitoring and Alerting
            - Alerts should be created for critical resource thresholds
            - Storage alerts typically trigger at 85% utilization
            - Dashboard widgets complement alerts for trend analysis
            - Alert channels should match the responsible team
            """,
            """
            POLICY: Tool Selection Guidelines
            - Use domain-specific tools for domain-specific tasks
            - Check if prerequisites are met before calling dependent tools
            - No tool call needed for acknowledgments or thank you messages
            - Confidence should be high (>0.8) for tool calls
            """,
        ]
    
    def get_all_policies(self) -> List[str]:
        """Get all policy documents."""
        return self.policies
    
    def to_text_chunks(self) -> List[str]:
        """Convert policies to text chunks for retrieval."""
        return self.policies
