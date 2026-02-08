"""Evaluation engine for router accuracy."""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from scenarios.base import Scenario, Turn, ExpectedCall
from router.base import RouterResponse


class TurnResult(BaseModel):
    """Result for a single turn."""
    turn_number: int
    user_message: str
    expected_call: ExpectedCall
    actual_response: RouterResponse
    tool_correct: bool
    arguments_correct: bool
    overall_correct: bool
    confidence: float
    
    # Association-based metrics
    candidates: Optional[List[str]] = None
    expected_in_candidates: Optional[bool] = None


class ScenarioResult(BaseModel):
    """Result for a complete scenario."""
    scenario_name: str
    mode: str
    turn_results: List[TurnResult]
    total_turns: int
    correct_turns: int
    accuracy: float
    max_turn_at_threshold: int  # Max turn where accuracy >= threshold
    avg_confidence: float
    
    # Association-based metrics
    candidate_recall: Optional[float] = None  # % of turns where expected tool in candidates
    decision_accuracy_at_n: Optional[float] = None  # Accuracy when constrained to candidates
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for export."""
        result = {
            "scenario_name": self.scenario_name,
            "mode": self.mode,
            "total_turns": self.total_turns,
            "correct_turns": self.correct_turns,
            "accuracy": self.accuracy,
            "max_turn_at_threshold": self.max_turn_at_threshold,
            "avg_confidence": self.avg_confidence,
            "turn_details": [
                {
                    "turn": tr.turn_number,
                    "correct": tr.overall_correct,
                    "confidence": tr.confidence,
                    "expected_tool": tr.expected_call.tool_name,
                    "actual_tool": tr.actual_response.tool_name,
                    "candidates": tr.candidates,
                    "expected_in_candidates": tr.expected_in_candidates,
                }
                for tr in self.turn_results
            ]
        }
        
        # Add association metrics if available
        if self.candidate_recall is not None:
            result["candidate_recall"] = self.candidate_recall
        if self.decision_accuracy_at_n is not None:
            result["decision_accuracy_at_n"] = self.decision_accuracy_at_n
        
        return result


class Evaluator:
    """Evaluates router performance on scenarios."""
    
    def __init__(self, accuracy_threshold: float = 0.8):
        self.accuracy_threshold = accuracy_threshold
    
    def evaluate_turn(
        self,
        turn: Turn,
        actual_response: RouterResponse,
        candidates: Optional[List[str]] = None
    ) -> TurnResult:
        """Evaluate a single turn."""
        expected = turn.expected_call
        
        # Check tool name
        tool_correct = expected.matches_tool(actual_response.tool_name)
        
        # Check arguments
        arguments_correct = expected.matches_arguments(actual_response.arguments)
        
        # Overall correctness
        overall_correct = tool_correct and arguments_correct
        
        # Check if expected tool is in candidates (for association modes)
        expected_in_candidates = None
        if candidates is not None and expected.tool_name:
            expected_in_candidates = expected.tool_name in candidates
            
            # If tool is not in candidates, mark as incorrect
            if not expected_in_candidates and actual_response.tool_name:
                overall_correct = False
                tool_correct = False
        
        return TurnResult(
            turn_number=turn.turn_number,
            user_message=turn.user_message,
            expected_call=expected,
            actual_response=actual_response,
            tool_correct=tool_correct,
            arguments_correct=arguments_correct,
            overall_correct=overall_correct,
            confidence=actual_response.confidence,
            candidates=candidates,
            expected_in_candidates=expected_in_candidates
        )
    
    def evaluate_scenario(
        self,
        scenario: Scenario,
        turn_results: List[TurnResult],
        mode: str
    ) -> ScenarioResult:
        """Evaluate complete scenario."""
        total_turns = len(turn_results)
        correct_turns = sum(1 for tr in turn_results if tr.overall_correct)
        accuracy = correct_turns / total_turns if total_turns > 0 else 0.0
        
        # Calculate max turn at threshold
        max_turn = 0
        for i in range(1, total_turns + 1):
            turns_so_far = turn_results[:i]
            correct_so_far = sum(1 for tr in turns_so_far if tr.overall_correct)
            acc_so_far = correct_so_far / i
            if acc_so_far >= self.accuracy_threshold:
                max_turn = i
        
        # Average confidence
        avg_confidence = sum(tr.confidence for tr in turn_results) / total_turns if total_turns > 0 else 0.0
        
        # Calculate association-based metrics
        candidate_recall = None
        decision_accuracy_at_n = None
        
        # Check if this is an association mode
        has_candidates = any(tr.candidates is not None for tr in turn_results)
        
        if has_candidates:
            # Candidate Recall: % of turns where expected tool is in candidates
            turns_with_expected = [
                tr for tr in turn_results 
                if tr.expected_call.tool_name and tr.expected_in_candidates is not None
            ]
            if turns_with_expected:
                recall_count = sum(1 for tr in turns_with_expected if tr.expected_in_candidates)
                candidate_recall = recall_count / len(turns_with_expected)
            
            # Decision Accuracy@N: Accuracy when constrained to candidates
            # (already computed in overall_correct, but we track it separately)
            decision_accuracy_at_n = accuracy
        
        return ScenarioResult(
            scenario_name=scenario.name,
            mode=mode,
            turn_results=turn_results,
            total_turns=total_turns,
            correct_turns=correct_turns,
            accuracy=accuracy,
            max_turn_at_threshold=max_turn,
            avg_confidence=avg_confidence,
            candidate_recall=candidate_recall,
            decision_accuracy_at_n=decision_accuracy_at_n
        )
    
    def compute_per_turn_accuracy(
        self,
        turn_results: List[TurnResult]
    ) -> List[float]:
        """Compute cumulative accuracy at each turn."""
        accuracies = []
        for i in range(1, len(turn_results) + 1):
            turns_so_far = turn_results[:i]
            correct = sum(1 for tr in turns_so_far if tr.overall_correct)
            acc = correct / i
            accuracies.append(acc)
        return accuracies
