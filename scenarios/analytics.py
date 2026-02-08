"""Data analytics workflow scenario."""
from .base import Scenario, Turn, ExpectedCall

analytics_scenario = Scenario(
    name="data_analytics_workflow",
    description="Multi-turn data analysis and visualization workflow",
    domain="analytics",
    turns=[
        Turn(
            turn_number=1,
            user_message="Create a query to analyze sales data for the last quarter with revenue aggregations.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="create_data_query",
                arguments={
                    "dataset": "sales",
                    "filters": {"period": "last_quarter"},
                    "aggregations": ["revenue"]
                }
            )
        ),
        Turn(
            turn_number=2,
            user_message="Execute the query and fetch the results.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="execute_data_query",
                arguments={
                    "query_id": "sales_query",
                    "limit": 1000
                }
            )
        ),
        Turn(
            turn_number=3,
            user_message="Validate the data quality to check for any missing values or anomalies.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="validate_data_quality",
                arguments={
                    "query_results": "sales_results",
                    "validation_rules": ["check_nulls", "check_ranges"]
                }
            )
        ),
        Turn(
            turn_number=4,
            user_message="Create a bar chart visualization showing revenue by product category.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="create_visualization",
                arguments={
                    "query_results": "sales_results",
                    "chart_type": "bar",
                    "dimensions": ["product_category", "revenue"]
                }
            )
        ),
        Turn(
            turn_number=5,
            user_message="Export this chart to the executive dashboard.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="export_to_dashboard",
                arguments={
                    "chart_url": "revenue_chart",
                    "dashboard_id": "executive_dashboard"
                }
            )
        ),
        Turn(
            turn_number=6,
            user_message="Schedule this report to run weekly and send to the sales team.",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="schedule_report",
                arguments={
                    "dashboard_id": "executive_dashboard",
                    "frequency": "weekly",
                    "recipients": ["sales_team"]
                }
            )
        ),
        Turn(
            turn_number=7,
            user_message="Excellent, the analytics pipeline is set up!",
            expected_call=ExpectedCall(
                decision="no_call"
            )
        ),
    ]
)
