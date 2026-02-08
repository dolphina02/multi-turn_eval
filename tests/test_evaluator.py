"""Tests for evaluation engine."""
import pytest
from scenarios.base import Turn, ExpectedCall
from router.base import RouterResponse
from eval.evaluator import Evaluator


def test_evaluate_turn_correct():
    """Test evaluation of correct turn."""
    evaluator = Evaluator()
    
    turn = Turn(
        turn_number=1,
        user_message="Create a claim",
        expected_call=ExpectedCall(
            decision="call",
            tool_name="create_claim",
            arguments={"claim_type": "auto"}
        )
    )
    
    response = RouterResponse(
        decision="call",
        tool_name="create_claim",
        arguments={"claim_type": "auto"},
        confidence=0.95
    )
    
    result = evaluator.evaluate_turn(turn, response)
    
    assert result.tool_correct is True
    assert result.arguments_correct is True
    assert result.overall_correct is True


def test_evaluate_turn_wrong_tool():
    """Test evaluation with wrong tool."""
    evaluator = Evaluator()
    
    turn = Turn(
        turn_number=1,
        user_message="Create a claim",
        expected_call=ExpectedCall(
            decision="call",
            tool_name="create_claim",
            arguments={"claim_type": "auto"}
        )
    )
    
    response = RouterResponse(
        decision="call",
        tool_name="assess_risk",  # Wrong tool
        arguments={"claim_type": "auto"},
        confidence=0.95
    )
    
    result = evaluator.evaluate_turn(turn, response)
    
    assert result.tool_correct is False
    assert result.overall_correct is False


def test_evaluate_turn_no_call():
    """Test evaluation of no_call decision."""
    evaluator = Evaluator()
    
    turn = Turn(
        turn_number=1,
        user_message="Thanks!",
        expected_call=ExpectedCall(decision="no_call")
    )
    
    response = RouterResponse(
        decision="no_call",
        confidence=0.9
    )
    
    result = evaluator.evaluate_turn(turn, response)
    
    assert result.tool_correct is True
    assert result.arguments_correct is True
    assert result.overall_correct is True
