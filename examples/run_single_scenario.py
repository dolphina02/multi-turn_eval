#!/usr/bin/env python3
"""Example: Run a single scenario with one mode."""
from scenarios import insurance_scenario
from router import RAGFewshotRouter
from eval.evaluator import Evaluator
from router.base import ConversationMessage
import config


def main():
    # Create router
    router = RAGFewshotRouter(model=config.DEFAULT_MODEL)
    evaluator = Evaluator()
    
    # Run scenario
    scenario = insurance_scenario
    conversation_history = []
    
    print(f"Running scenario: {scenario.name}\n")
    print("=" * 60)
    
    for turn in scenario.turns:
        print(f"\nTurn {turn.turn_number}")
        print(f"User: {turn.user_message}")
        
        # Get router decision
        response = router.route(
            user_message=turn.user_message,
            conversation_history=conversation_history
        )
        
        print(f"Decision: {response.decision}")
        if response.tool_name:
            print(f"Tool: {response.tool_name}")
            print(f"Arguments: {response.arguments}")
        print(f"Confidence: {response.confidence:.2f}")
        
        # Evaluate
        turn_result = evaluator.evaluate_turn(turn, response)
        print(f"Correct: {turn_result.overall_correct}")
        
        # Update history
        conversation_history.append(
            ConversationMessage(role="user", content=turn.user_message)
        )
        conversation_history.append(
            ConversationMessage(
                role="assistant",
                content=f"Called {response.tool_name}" if response.tool_name else "No tool call"
            )
        )
        
        print("-" * 60)


if __name__ == "__main__":
    main()
