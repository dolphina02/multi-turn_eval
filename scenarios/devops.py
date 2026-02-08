"""DevOps deployment workflow scenario."""
from .base import Scenario, Turn, ExpectedCall

devops_scenario = Scenario(
    name="devops_deployment_workflow",
    description="Multi-turn DevOps deployment and release workflow",
    domain="devops",
    turns=[
        Turn(
            turn_number=1,
            user_message="We need to deploy version 2.5.0 of the payment-service to production.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="create_deployment_request",
                arguments={
                    "application": "payment-service",
                    "environment": "production",
                    "version": "2.5.0"
                }
            )
        ),
        Turn(
            turn_number=2,
            user_message="Run the integration test suite to validate the deployment.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="run_integration_tests",
                arguments={
                    "deployment_id": "payment_service_deploy",
                    "test_suite": "integration"
                }
            )
        ),
        Turn(
            turn_number=3,
            user_message="Execute a security vulnerability scan on the deployment.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="check_security_scan",
                arguments={
                    "deployment_id": "payment_service_deploy",
                    "scan_type": "vulnerability"
                }
            )
        ),
        Turn(
            turn_number=4,
            user_message="Tests passed and no critical vulnerabilities found. Approve the deployment.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="approve_deployment",
                arguments={
                    "deployment_id": "payment_service_deploy",
                    "approver": "release_manager"
                }
            )
        ),
        Turn(
            turn_number=5,
            user_message="Execute the deployment with rollback enabled.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="execute_deployment",
                arguments={
                    "deployment_id": "payment_service_deploy",
                    "rollback_enabled": True
                }
            )
        ),
        Turn(
            turn_number=6,
            user_message="Set up monitoring for the deployed service with error rate and latency metrics.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="setup_monitoring",
                arguments={
                    "deployment_id": "payment_service_deploy",
                    "metrics": ["error_rate", "latency"]
                }
            )
        ),
        Turn(
            turn_number=7,
            user_message="Perfect, deployment complete!",
            expected_call=ExpectedCall(
                decision="no_call"
            )
        ),
    ]
)
