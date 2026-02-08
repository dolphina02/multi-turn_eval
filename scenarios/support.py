"""Customer support ticket workflow scenario."""
from .base import Scenario, Turn, ExpectedCall

support_scenario = Scenario(
    name="customer_support_workflow",
    description="Multi-turn customer support ticket handling workflow",
    domain="support",
    turns=[
        Turn(
            turn_number=1,
            user_message="A customer is reporting they can't log into their account. Create a support ticket for this login issue with high priority.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="create_support_ticket",
                arguments={
                    "category": "login",
                    "priority": "high",
                    "customer_id": "customer_123"
                }
            )
        ),
        Turn(
            turn_number=2,
            user_message="Search the knowledge base for login troubleshooting articles.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="search_knowledge_base",
                arguments={
                    "query": "login troubleshooting",
                    "category": "login"
                }
            )
        ),
        Turn(
            turn_number=3,
            user_message="This looks like a complex issue. Assign the ticket to the authentication team.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="assign_to_agent",
                arguments={
                    "ticket_id": "login_issue",
                    "agent_id": "auth_team",
                    "team": "authentication"
                }
            )
        ),
        Turn(
            turn_number=4,
            user_message="Send an acknowledgment email to the customer letting them know we're working on it.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="send_customer_email",
                arguments={
                    "ticket_id": "login_issue",
                    "template": "acknowledgment",
                    "custom_message": "working on it"
                }
            )
        ),
        Turn(
            turn_number=5,
            user_message="The agent just called the customer. Log this phone interaction.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="log_customer_interaction",
                arguments={
                    "ticket_id": "login_issue",
                    "interaction_type": "phone",
                    "summary": "customer call"
                }
            )
        ),
        Turn(
            turn_number=6,
            user_message="The issue is resolved. Update the ticket status to closed.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="update_ticket_status",
                arguments={
                    "ticket_id": "login_issue",
                    "status": "closed",
                    "notes": "resolved"
                }
            )
        ),
        Turn(
            turn_number=7,
            user_message="Send a resolution email to the customer.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="send_customer_email",
                arguments={
                    "ticket_id": "login_issue",
                    "template": "resolution",
                    "custom_message": "issue resolved"
                }
            )
        ),
        Turn(
            turn_number=8,
            user_message="Great, all done!",
            expected_call=ExpectedCall(
                decision="no_call"
            )
        ),
    ]
)
