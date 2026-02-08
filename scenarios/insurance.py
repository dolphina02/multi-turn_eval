"""Insurance claim processing scenario."""
from .base import Scenario, Turn, ExpectedCall

insurance_scenario = Scenario(
    name="insurance_claim_processing",
    description="Multi-turn insurance claim risk assessment and reporting workflow",
    domain="insurance",
    turns=[
        Turn(
            turn_number=1,
            user_message="I need to process a new auto insurance claim. The customer reported a collision.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="create_claim",
                arguments={
                    "claim_type": "auto",
                    "incident_type": "collision"
                }
            )
        ),
        Turn(
            turn_number=2,
            user_message="Can you assess the risk level for this claim? The damage estimate is $15,000.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="assess_claim_risk",
                arguments={
                    "claim_id": "auto_collision",
                    "damage_amount": 15000
                }
            )
        ),
        Turn(
            turn_number=3,
            user_message="I have a recorded call from the customer. Can you transcribe it and extract key details?",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="transcribe_audio",
                arguments={
                    "audio_source": "customer_call",
                    "extract_entities": True
                }
            )
        ),
        Turn(
            turn_number=4,
            user_message="The transcript contains the customer's SSN and driver's license. Please mask all PII before storing.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="mask_pii",
                arguments={
                    "text_source": "transcript",
                    "pii_types": ["ssn", "drivers_license"]
                }
            )
        ),
        Turn(
            turn_number=5,
            user_message="Generate a summary report of this claim for the adjuster.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="generate_claim_report",
                arguments={
                    "claim_id": "auto_collision",
                    "report_type": "adjuster_summary"
                }
            )
        ),
        Turn(
            turn_number=6,
            user_message="Create a chart showing the claim timeline and key events.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="create_timeline_chart",
                arguments={
                    "claim_id": "auto_collision",
                    "chart_type": "timeline"
                }
            )
        ),
        Turn(
            turn_number=7,
            user_message="Thanks, that's all I need for now.",
            expected_call=ExpectedCall(
                decision="no_call"
            )
        ),
    ]
)
