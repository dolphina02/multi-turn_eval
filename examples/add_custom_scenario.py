#!/usr/bin/env python3
"""Example: Add a custom scenario."""
from scenarios.base import Scenario, Turn, ExpectedCall


# Define custom scenario
custom_scenario = Scenario(
    name="customer_support",
    description="Customer support ticket workflow",
    domain="support",
    turns=[
        Turn(
            turn_number=1,
            user_message="Create a new support ticket for login issues",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="create_ticket",
                arguments={
                    "category": "login",
                    "priority": "high"
                }
            )
        ),
        Turn(
            turn_number=2,
            user_message="Assign it to the authentication team",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="assign_ticket",
                arguments={
                    "team": "authentication"
                }
            )
        ),
        Turn(
            turn_number=3,
            user_message="Thanks!",
            expected_call=ExpectedCall(
                decision="no_call"
            )
        ),
    ]
)


def main():
    print(f"Custom Scenario: {custom_scenario.name}")
    print(f"Description: {custom_scenario.description}")
    print(f"Total turns: {len(custom_scenario)}")
    
    for turn in custom_scenario.turns:
        print(f"\nTurn {turn.turn_number}: {turn.user_message}")
        print(f"  Expected: {turn.expected_call.decision}")
        if turn.expected_call.tool_name:
            print(f"  Tool: {turn.expected_call.tool_name}")


if __name__ == "__main__":
    main()
