"""ITSM infrastructure change scenario."""
from .base import Scenario, Turn, ExpectedCall

itsm_scenario = Scenario(
    name="itsm_storage_scaling",
    description="Multi-turn ITSM workflow for storage provisioning and auto-scaling setup",
    domain="itsm",
    turns=[
        Turn(
            turn_number=1,
            user_message="We need to provision additional storage for the production database cluster. Request 500GB.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="create_storage_request",
                arguments={
                    "environment": "production",
                    "resource_type": "database_storage",
                    "size_gb": 500
                }
            )
        ),
        Turn(
            turn_number=2,
            user_message="Update the HPA configuration to scale between 3 and 10 replicas based on CPU usage above 70%.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="update_hpa_config",
                arguments={
                    "min_replicas": 3,
                    "max_replicas": 10,
                    "metric_type": "cpu",
                    "threshold": 70
                }
            )
        ),
        Turn(
            turn_number=3,
            user_message="This change requires approval from the infrastructure team. Submit it for review.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="submit_change_approval",
                arguments={
                    "change_type": "infrastructure",
                    "approver_group": "infrastructure_team",
                    "priority": "normal"
                }
            )
        ),
        Turn(
            turn_number=4,
            user_message="What's the status of the approval?",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="check_approval_status",
                arguments={
                    "change_id": "infrastructure"
                }
            )
        ),
        Turn(
            turn_number=5,
            user_message="Great, it's approved. Now set up monitoring alerts for storage utilization above 85%.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="create_monitoring_alert",
                arguments={
                    "resource_type": "storage",
                    "metric": "utilization",
                    "threshold": 85,
                    "alert_channel": "ops_team"
                }
            )
        ),
        Turn(
            turn_number=6,
            user_message="Also add a dashboard widget to track storage growth trends.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="add_dashboard_widget",
                arguments={
                    "dashboard": "infrastructure",
                    "widget_type": "storage_trends",
                    "time_range": "30d"
                }
            )
        ),
        Turn(
            turn_number=7,
            user_message="Perfect, everything is set up.",
            expected_call=ExpectedCall(
                decision="no_call"
            )
        ),
    ]
)
