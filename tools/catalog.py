"""Tool catalog definitions."""
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class Tool(BaseModel):
    """Tool definition with association metadata."""
    name: str
    description: str
    parameters: Dict[str, Any]
    domain: str
    examples: Optional[List[str]] = None
    
    # Association metadata
    tags: List[str] = Field(default_factory=list)
    inputs: List[str] = Field(default_factory=list)
    outputs: List[str] = Field(default_factory=list)
    preconditions: List[str] = Field(default_factory=list)
    postconditions: List[str] = Field(default_factory=list)
    
    def to_text_chunk(self) -> str:
        """Convert to text for retrieval."""
        chunk = f"Tool: {self.name}\n"
        chunk += f"Domain: {self.domain}\n"
        chunk += f"Description: {self.description}\n"
        chunk += f"Parameters: {self.parameters}\n"
        if self.tags:
            chunk += f"Tags: {', '.join(self.tags)}\n"
        if self.examples:
            chunk += f"Examples: {', '.join(self.examples)}\n"
        return chunk


class ToolCatalog:
    """Manages the tool catalog."""
    
    def __init__(self):
        self.tools: Dict[str, Tool] = {}
        self._load_default_tools()
    
    def _load_default_tools(self):
        """Load default tool definitions with association metadata."""
        # Insurance domain tools with workflow associations
        insurance_tools = [
            Tool(
                name="create_claim",
                description="Create a new insurance claim",
                domain="insurance",
                parameters={
                    "claim_type": "string (auto, home, life)",
                    "incident_type": "string"
                },
                examples=["Create auto collision claim", "Start new home damage claim"],
                tags=["claim", "creation", "intake"],
                inputs=["claim_type", "incident_type"],
                outputs=["claim_id", "claim_status"],
                preconditions=[],
                postconditions=["claim_exists"]
            ),
            Tool(
                name="assess_claim_risk",
                description="Assess risk level for an insurance claim",
                domain="insurance",
                parameters={
                    "claim_id": "string",
                    "damage_amount": "number"
                },
                examples=["Assess risk for high-value claim", "Calculate claim risk score"],
                tags=["claim", "risk", "assessment", "scoring"],
                inputs=["claim_id", "damage_amount"],
                outputs=["risk_score", "risk_level"],
                preconditions=["claim_exists"],
                postconditions=["risk_assessed"]
            ),
            Tool(
                name="transcribe_audio",
                description="Transcribe audio recordings and extract entities",
                domain="insurance",
                parameters={
                    "audio_source": "string",
                    "extract_entities": "boolean"
                },
                examples=["Transcribe customer call", "Extract details from recorded statement"],
                tags=["audio", "transcription", "stt", "speech-to-text"],
                inputs=["audio_source"],
                outputs=["transcript", "entities"],
                preconditions=["claim_exists"],
                postconditions=["transcript_available"]
            ),
            Tool(
                name="mask_pii",
                description="Mask personally identifiable information in text",
                domain="insurance",
                parameters={
                    "text_source": "string",
                    "pii_types": "array of strings"
                },
                examples=["Remove SSN from transcript", "Mask sensitive customer data"],
                tags=["pii", "privacy", "masking", "security"],
                inputs=["text_source", "transcript"],
                outputs=["masked_text"],
                preconditions=["transcript_available"],
                postconditions=["pii_masked"]
            ),
            Tool(
                name="generate_claim_report",
                description="Generate claim summary reports",
                domain="insurance",
                parameters={
                    "claim_id": "string",
                    "report_type": "string"
                },
                examples=["Create adjuster summary", "Generate claim report"],
                tags=["report", "summary", "documentation"],
                inputs=["claim_id", "risk_score", "masked_text"],
                outputs=["report_document"],
                preconditions=["claim_exists", "risk_assessed", "pii_masked"],
                postconditions=["report_generated"]
            ),
            Tool(
                name="create_timeline_chart",
                description="Create visual timeline charts for claims",
                domain="insurance",
                parameters={
                    "claim_id": "string",
                    "chart_type": "string"
                },
                examples=["Show claim timeline", "Visualize claim events"],
                tags=["visualization", "chart", "timeline", "superset"],
                inputs=["claim_id", "report_document"],
                outputs=["chart_url"],
                preconditions=["report_generated"],
                postconditions=["chart_created"]
            ),
        ]
        
        # ITSM domain tools with workflow associations
        itsm_tools = [
            Tool(
                name="create_storage_request",
                description="Request storage provisioning",
                domain="itsm",
                parameters={
                    "environment": "string",
                    "resource_type": "string",
                    "size_gb": "number"
                },
                examples=["Provision database storage", "Request additional disk space"],
                tags=["storage", "provisioning", "infrastructure", "request"],
                inputs=["environment", "resource_type", "size_gb"],
                outputs=["request_id", "storage_config"],
                preconditions=[],
                postconditions=["storage_requested"]
            ),
            Tool(
                name="update_hpa_config",
                description="Update Horizontal Pod Autoscaler configuration",
                domain="itsm",
                parameters={
                    "min_replicas": "number",
                    "max_replicas": "number",
                    "metric_type": "string",
                    "threshold": "number"
                },
                examples=["Configure auto-scaling", "Update HPA settings"],
                tags=["kubernetes", "hpa", "autoscaling", "configuration"],
                inputs=["min_replicas", "max_replicas", "metric_type"],
                outputs=["hpa_config"],
                preconditions=["storage_requested"],
                postconditions=["hpa_configured"]
            ),
            Tool(
                name="submit_change_approval",
                description="Submit infrastructure change for approval",
                domain="itsm",
                parameters={
                    "change_type": "string",
                    "approver_group": "string",
                    "priority": "string"
                },
                examples=["Request change approval", "Submit for review"],
                tags=["approval", "change-management", "governance"],
                inputs=["change_type", "storage_config", "hpa_config"],
                outputs=["approval_id"],
                preconditions=["storage_requested", "hpa_configured"],
                postconditions=["approval_submitted"]
            ),
            Tool(
                name="check_approval_status",
                description="Check status of change approval",
                domain="itsm",
                parameters={
                    "change_id": "string"
                },
                examples=["Check approval status", "Get change request status"],
                tags=["approval", "status", "tracking"],
                inputs=["approval_id"],
                outputs=["approval_status"],
                preconditions=["approval_submitted"],
                postconditions=["approval_checked"]
            ),
            Tool(
                name="create_monitoring_alert",
                description="Create monitoring alerts for resources",
                domain="itsm",
                parameters={
                    "resource_type": "string",
                    "metric": "string",
                    "threshold": "number",
                    "alert_channel": "string"
                },
                examples=["Set up storage alert", "Create CPU monitoring alert"],
                tags=["monitoring", "alerting", "observability"],
                inputs=["resource_type", "metric", "approval_status"],
                outputs=["alert_id"],
                preconditions=["approval_checked"],
                postconditions=["alert_configured"]
            ),
            Tool(
                name="add_dashboard_widget",
                description="Add widget to monitoring dashboard",
                domain="itsm",
                parameters={
                    "dashboard": "string",
                    "widget_type": "string",
                    "time_range": "string"
                },
                examples=["Add storage trends widget", "Create dashboard visualization"],
                tags=["monitoring", "dashboard", "visualization"],
                inputs=["dashboard", "alert_id"],
                outputs=["widget_id"],
                preconditions=["alert_configured"],
                postconditions=["dashboard_updated"]
            ),
        ]
        
        # Customer Support domain tools
        support_tools = [
            Tool(
                name="create_support_ticket",
                description="Create a new customer support ticket",
                domain="support",
                parameters={
                    "category": "string",
                    "priority": "string",
                    "customer_id": "string"
                },
                examples=["Create login issue ticket", "Open billing inquiry"],
                tags=["ticket", "support", "creation", "intake"],
                inputs=["category", "priority", "customer_id"],
                outputs=["ticket_id", "ticket_status"],
                preconditions=[],
                postconditions=["ticket_created"]
            ),
            Tool(
                name="search_knowledge_base",
                description="Search knowledge base for solutions",
                domain="support",
                parameters={
                    "query": "string",
                    "category": "string"
                },
                examples=["Search for password reset", "Find billing FAQ"],
                tags=["knowledge", "search", "documentation", "kb"],
                inputs=["query", "category"],
                outputs=["kb_articles", "solutions"],
                preconditions=["ticket_created"],
                postconditions=["kb_searched"]
            ),
            Tool(
                name="assign_to_agent",
                description="Assign ticket to support agent",
                domain="support",
                parameters={
                    "ticket_id": "string",
                    "agent_id": "string",
                    "team": "string"
                },
                examples=["Assign to tier 2", "Route to billing team"],
                tags=["assignment", "routing", "escalation"],
                inputs=["ticket_id", "agent_id"],
                outputs=["assignment_id"],
                preconditions=["ticket_created"],
                postconditions=["ticket_assigned"]
            ),
            Tool(
                name="send_customer_email",
                description="Send email notification to customer",
                domain="support",
                parameters={
                    "ticket_id": "string",
                    "template": "string",
                    "custom_message": "string"
                },
                examples=["Send acknowledgment email", "Notify resolution"],
                tags=["email", "notification", "communication"],
                inputs=["ticket_id", "template"],
                outputs=["email_sent"],
                preconditions=["ticket_assigned"],
                postconditions=["customer_notified"]
            ),
            Tool(
                name="update_ticket_status",
                description="Update ticket status and add notes",
                domain="support",
                parameters={
                    "ticket_id": "string",
                    "status": "string",
                    "notes": "string"
                },
                examples=["Mark as in progress", "Close ticket"],
                tags=["status", "update", "tracking"],
                inputs=["ticket_id", "status"],
                outputs=["updated_status"],
                preconditions=["ticket_assigned"],
                postconditions=["status_updated"]
            ),
            Tool(
                name="log_customer_interaction",
                description="Log customer call or chat interaction",
                domain="support",
                parameters={
                    "ticket_id": "string",
                    "interaction_type": "string",
                    "summary": "string"
                },
                examples=["Log phone call", "Record chat session"],
                tags=["logging", "interaction", "history"],
                inputs=["ticket_id", "interaction_type"],
                outputs=["interaction_log"],
                preconditions=["ticket_assigned"],
                postconditions=["interaction_logged"]
            ),
        ]
        
        # DevOps domain tools
        devops_tools = [
            Tool(
                name="create_deployment_request",
                description="Create deployment request for application",
                domain="devops",
                parameters={
                    "application": "string",
                    "environment": "string",
                    "version": "string"
                },
                examples=["Deploy to staging", "Production release"],
                tags=["deployment", "release", "cicd"],
                inputs=["application", "environment", "version"],
                outputs=["deployment_id", "deployment_plan"],
                preconditions=[],
                postconditions=["deployment_requested"]
            ),
            Tool(
                name="run_integration_tests",
                description="Execute integration test suite",
                domain="devops",
                parameters={
                    "deployment_id": "string",
                    "test_suite": "string"
                },
                examples=["Run API tests", "Execute E2E tests"],
                tags=["testing", "qa", "validation", "integration"],
                inputs=["deployment_id", "test_suite"],
                outputs=["test_results", "test_report"],
                preconditions=["deployment_requested"],
                postconditions=["tests_completed"]
            ),
            Tool(
                name="check_security_scan",
                description="Run security vulnerability scan",
                domain="devops",
                parameters={
                    "deployment_id": "string",
                    "scan_type": "string"
                },
                examples=["SAST scan", "Container vulnerability check"],
                tags=["security", "scanning", "vulnerability"],
                inputs=["deployment_id"],
                outputs=["scan_results", "vulnerabilities"],
                preconditions=["tests_completed"],
                postconditions=["security_scanned"]
            ),
            Tool(
                name="approve_deployment",
                description="Approve deployment for execution",
                domain="devops",
                parameters={
                    "deployment_id": "string",
                    "approver": "string"
                },
                examples=["Approve production deploy", "Sign off release"],
                tags=["approval", "authorization", "governance"],
                inputs=["deployment_id", "scan_results"],
                outputs=["approval_status"],
                preconditions=["security_scanned"],
                postconditions=["deployment_approved"]
            ),
            Tool(
                name="execute_deployment",
                description="Execute approved deployment",
                domain="devops",
                parameters={
                    "deployment_id": "string",
                    "rollback_enabled": "boolean"
                },
                examples=["Deploy to production", "Execute release"],
                tags=["deployment", "execution", "release"],
                inputs=["deployment_id", "approval_status"],
                outputs=["deployment_status"],
                preconditions=["deployment_approved"],
                postconditions=["deployment_executed"]
            ),
            Tool(
                name="setup_monitoring",
                description="Configure monitoring for deployed application",
                domain="devops",
                parameters={
                    "deployment_id": "string",
                    "metrics": "array"
                },
                examples=["Setup APM", "Configure metrics"],
                tags=["monitoring", "observability", "metrics"],
                inputs=["deployment_id", "deployment_status"],
                outputs=["monitoring_config"],
                preconditions=["deployment_executed"],
                postconditions=["monitoring_configured"]
            ),
        ]
        
        # Data Analytics domain tools
        analytics_tools = [
            Tool(
                name="create_data_query",
                description="Create SQL query for data analysis",
                domain="analytics",
                parameters={
                    "dataset": "string",
                    "filters": "object",
                    "aggregations": "array"
                },
                examples=["Query sales data", "Analyze user metrics"],
                tags=["query", "sql", "data", "analysis"],
                inputs=["dataset", "filters"],
                outputs=["query_id", "query_sql"],
                preconditions=[],
                postconditions=["query_created"]
            ),
            Tool(
                name="execute_data_query",
                description="Execute data query and return results",
                domain="analytics",
                parameters={
                    "query_id": "string",
                    "limit": "number"
                },
                examples=["Run query", "Fetch results"],
                tags=["execution", "data", "results"],
                inputs=["query_id", "query_sql"],
                outputs=["query_results", "row_count"],
                preconditions=["query_created"],
                postconditions=["query_executed"]
            ),
            Tool(
                name="validate_data_quality",
                description="Validate data quality and completeness",
                domain="analytics",
                parameters={
                    "query_results": "string",
                    "validation_rules": "array"
                },
                examples=["Check for nulls", "Validate ranges"],
                tags=["validation", "quality", "data-quality"],
                inputs=["query_results"],
                outputs=["validation_report"],
                preconditions=["query_executed"],
                postconditions=["data_validated"]
            ),
            Tool(
                name="create_visualization",
                description="Create data visualization chart",
                domain="analytics",
                parameters={
                    "query_results": "string",
                    "chart_type": "string",
                    "dimensions": "array"
                },
                examples=["Create bar chart", "Generate line graph"],
                tags=["visualization", "chart", "graph", "plotting"],
                inputs=["query_results", "validation_report"],
                outputs=["chart_url", "chart_config"],
                preconditions=["data_validated"],
                postconditions=["chart_created"]
            ),
            Tool(
                name="export_to_dashboard",
                description="Export visualization to dashboard",
                domain="analytics",
                parameters={
                    "chart_url": "string",
                    "dashboard_id": "string"
                },
                examples=["Add to executive dashboard", "Publish chart"],
                tags=["dashboard", "export", "publishing"],
                inputs=["chart_url", "chart_config"],
                outputs=["dashboard_widget_id"],
                preconditions=["chart_created"],
                postconditions=["exported_to_dashboard"]
            ),
            Tool(
                name="schedule_report",
                description="Schedule automated report generation",
                domain="analytics",
                parameters={
                    "dashboard_id": "string",
                    "frequency": "string",
                    "recipients": "array"
                },
                examples=["Daily report", "Weekly summary"],
                tags=["scheduling", "automation", "reporting"],
                inputs=["dashboard_widget_id"],
                outputs=["schedule_id"],
                preconditions=["exported_to_dashboard"],
                postconditions=["report_scheduled"]
            ),
        ]
        
        # Finance domain tools
        finance_tools = [
            Tool(
                name="create_invoice",
                description="Create customer invoice",
                domain="finance",
                parameters={
                    "customer_id": "string",
                    "line_items": "array",
                    "due_date": "string"
                },
                examples=["Generate invoice", "Bill customer"],
                tags=["invoice", "billing", "ar"],
                inputs=["customer_id", "line_items"],
                outputs=["invoice_id", "invoice_amount"],
                preconditions=[],
                postconditions=["invoice_created"]
            ),
            Tool(
                name="validate_payment_method",
                description="Validate customer payment method",
                domain="finance",
                parameters={
                    "customer_id": "string",
                    "payment_method_id": "string"
                },
                examples=["Verify credit card", "Check bank account"],
                tags=["payment", "validation", "verification"],
                inputs=["customer_id", "payment_method_id"],
                outputs=["validation_status"],
                preconditions=["invoice_created"],
                postconditions=["payment_validated"]
            ),
            Tool(
                name="process_payment",
                description="Process customer payment",
                domain="finance",
                parameters={
                    "invoice_id": "string",
                    "payment_method_id": "string",
                    "amount": "number"
                },
                examples=["Charge credit card", "Process ACH"],
                tags=["payment", "processing", "transaction"],
                inputs=["invoice_id", "validation_status"],
                outputs=["transaction_id", "payment_status"],
                preconditions=["payment_validated"],
                postconditions=["payment_processed"]
            ),
            Tool(
                name="send_payment_receipt",
                description="Send payment receipt to customer",
                domain="finance",
                parameters={
                    "transaction_id": "string",
                    "customer_email": "string"
                },
                examples=["Email receipt", "Send confirmation"],
                tags=["receipt", "notification", "confirmation"],
                inputs=["transaction_id", "payment_status"],
                outputs=["receipt_sent"],
                preconditions=["payment_processed"],
                postconditions=["receipt_sent"]
            ),
            Tool(
                name="update_accounting_system",
                description="Update accounting system with transaction",
                domain="finance",
                parameters={
                    "transaction_id": "string",
                    "account_code": "string"
                },
                examples=["Post to GL", "Update ledger"],
                tags=["accounting", "ledger", "gl", "erp"],
                inputs=["transaction_id"],
                outputs=["gl_entry_id"],
                preconditions=["payment_processed"],
                postconditions=["accounting_updated"]
            ),
            Tool(
                name="generate_financial_report",
                description="Generate financial report",
                domain="finance",
                parameters={
                    "report_type": "string",
                    "period": "string"
                },
                examples=["AR aging report", "Revenue summary"],
                tags=["reporting", "financial", "analysis"],
                inputs=["gl_entry_id"],
                outputs=["report_url"],
                preconditions=["accounting_updated"],
                postconditions=["report_generated"]
            ),
        ]
        
        for tool in insurance_tools + itsm_tools + support_tools + devops_tools + analytics_tools + finance_tools:
            self.tools[tool.name] = tool
    
    def get_tool(self, name: str) -> Optional[Tool]:
        """Get tool by name."""
        return self.tools.get(name)
    
    def get_all_tools(self) -> List[Tool]:
        """Get all tools."""
        return list(self.tools.values())
    
    def get_tools_by_domain(self, domain: str) -> List[Tool]:
        """Get tools for a specific domain."""
        return [tool for tool in self.tools.values() if tool.domain == domain]
    
    def to_text_chunks(self) -> List[str]:
        """Convert all tools to text chunks for retrieval."""
        return [tool.to_text_chunk() for tool in self.tools.values()]
