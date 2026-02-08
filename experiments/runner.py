"""Experiment runner for multi-mode benchmarking."""
from typing import List, Dict, Any, Optional
import json
from pathlib import Path
from tqdm import tqdm
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from scenarios import SCENARIOS, Scenario
from router import (
    PromptOnlyRouter, PolicyRouter, RAGRouter, RAGFewshotRouter,
    RAGAssocRouter, RAGFewshotAssocRouter
)
from router.base import Router, ConversationMessage
from eval.evaluator import Evaluator, ScenarioResult, TurnResult
import config


class ExperimentResults:
    """Container for experiment results."""
    
    def __init__(self):
        self.results: List[ScenarioResult] = []
    
    def add_result(self, result: ScenarioResult):
        """Add a scenario result."""
        self.results.append(result)
    
    def save(self, output_dir: Path):
        """Save results to JSON and CSV."""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save detailed JSON
        json_path = output_dir / "results.json"
        with open(json_path, "w") as f:
            json.dump(
                [r.to_dict() for r in self.results],
                f,
                indent=2
            )
        
        # Save summary CSV
        csv_path = output_dir / "summary.csv"
        summary_data = []
        for result in self.results:
            row = {
                "scenario": result.scenario_name,
                "mode": result.mode,
                "accuracy": result.accuracy,
                "correct_turns": result.correct_turns,
                "total_turns": result.total_turns,
                "max_turn_at_80pct": result.max_turn_at_threshold,
                "avg_confidence": result.avg_confidence,
            }
            
            # Add association metrics if available
            if result.candidate_recall is not None:
                row["candidate_recall"] = result.candidate_recall
            if result.decision_accuracy_at_n is not None:
                row["decision_accuracy_at_n"] = result.decision_accuracy_at_n
            
            summary_data.append(row)
        
        df = pd.DataFrame(summary_data)
        df.to_csv(csv_path, index=False)
        
        print(f"Results saved to {output_dir}")
        print(f"  - {json_path}")
        print(f"  - {csv_path}")
    
    def plot(self, output_dir: Path):
        """Generate visualization plots."""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Set style
        sns.set_style("whitegrid")
        
        # Plot 1: Turn vs Accuracy by Mode
        self._plot_turn_accuracy(output_dir)
        
        # Plot 2: Overall Accuracy by Mode
        self._plot_overall_accuracy(output_dir)
        
        # Plot 3: Max Turn at Threshold
        self._plot_max_turns(output_dir)
        
        print(f"Plots saved to {output_dir}")
    
    def _plot_turn_accuracy(self, output_dir: Path):
        """Plot cumulative accuracy per turn for each mode."""
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        scenarios = list(set(r.scenario_name for r in self.results))
        
        for idx, scenario_name in enumerate(scenarios):
            ax = axes[idx]
            
            for mode in config.MODES:
                # Find result for this scenario and mode
                result = next(
                    (r for r in self.results 
                     if r.scenario_name == scenario_name and r.mode == mode),
                    None
                )
                
                if result:
                    evaluator = Evaluator()
                    accuracies = evaluator.compute_per_turn_accuracy(result.turn_results)
                    turns = list(range(1, len(accuracies) + 1))
                    ax.plot(turns, accuracies, marker='o', label=mode, linewidth=2)
            
            ax.axhline(y=0.8, color='r', linestyle='--', label='80% threshold')
            ax.set_xlabel('Turn Number', fontsize=11)
            ax.set_ylabel('Cumulative Accuracy', fontsize=11)
            ax.set_title(f'{scenario_name.replace("_", " ").title()}', fontsize=12)
            ax.legend()
            ax.grid(True, alpha=0.3)
            ax.set_ylim([0, 1.05])
        
        plt.tight_layout()
        plt.savefig(output_dir / "turn_accuracy.png", dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_overall_accuracy(self, output_dir: Path):
        """Plot overall accuracy by mode."""
        data = []
        for result in self.results:
            data.append({
                "Scenario": result.scenario_name,
                "Mode": result.mode,
                "Accuracy": result.accuracy
            })
        
        df = pd.DataFrame(data)
        
        plt.figure(figsize=(10, 6))
        sns.barplot(data=df, x="Mode", y="Accuracy", hue="Scenario")
        plt.axhline(y=0.8, color='r', linestyle='--', label='80% threshold')
        plt.title('Overall Accuracy by Mode', fontsize=14)
        plt.ylabel('Accuracy', fontsize=12)
        plt.xlabel('Mode', fontsize=12)
        plt.legend()
        plt.ylim([0, 1.05])
        plt.tight_layout()
        plt.savefig(output_dir / "overall_accuracy.png", dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_max_turns(self, output_dir: Path):
        """Plot max turns maintaining 80% accuracy."""
        data = []
        for result in self.results:
            data.append({
                "Scenario": result.scenario_name,
                "Mode": result.mode,
                "Max Turns": result.max_turn_at_threshold
            })
        
        df = pd.DataFrame(data)
        
        plt.figure(figsize=(10, 6))
        sns.barplot(data=df, x="Mode", y="Max Turns", hue="Scenario")
        plt.title('Max Turns at ≥80% Accuracy', fontsize=14)
        plt.ylabel('Number of Turns', fontsize=12)
        plt.xlabel('Mode', fontsize=12)
        plt.legend()
        plt.tight_layout()
        plt.savefig(output_dir / "max_turns.png", dpi=300, bbox_inches='tight')
        plt.close()


class ExperimentRunner:
    """Runs experiments across scenarios and modes."""
    
    def __init__(
        self,
        model: str = config.DEFAULT_MODEL,
        scenarios: Optional[List[str]] = None
    ):
        self.model = model
        self.scenarios = scenarios or list(SCENARIOS.keys())
        self.evaluator = Evaluator(accuracy_threshold=config.ACCURACY_THRESHOLD)
    
    def _create_router(self, mode: str) -> Router:
        """Create router for specified mode."""
        if mode == "prompt_only":
            return PromptOnlyRouter(self.model)
        elif mode == "policy_only":
            return PolicyRouter(self.model)
        elif mode == "rag":
            return RAGRouter(self.model)
        elif mode == "rag_fewshot":
            return RAGFewshotRouter(self.model)
        elif mode == "rag_assoc":
            return RAGAssocRouter(self.model)
        elif mode == "rag_fewshot_assoc":
            return RAGFewshotAssocRouter(self.model)
        else:
            raise ValueError(f"Unknown mode: {mode}")
    
    def run_scenario(
        self,
        scenario: Scenario,
        router: Router,
        mode: str
    ) -> ScenarioResult:
        """Run a single scenario with a router."""
        conversation_history: List[ConversationMessage] = []
        turn_results: List[TurnResult] = []
        
        # Reset conversation state for association routers
        if hasattr(router, 'reset_conversation'):
            router.reset_conversation()
        
        for turn in scenario.turns:
            # Get router decision
            response = router.route(
                user_message=turn.user_message,
                conversation_history=conversation_history
            )
            
            # Get candidates if available (for association modes)
            candidates = None
            if hasattr(router, 'get_current_candidates'):
                candidates = router.get_current_candidates()
            
            # Evaluate turn
            turn_result = self.evaluator.evaluate_turn(turn, response, candidates)
            turn_results.append(turn_result)
            
            # Update conversation history
            conversation_history.append(
                ConversationMessage(role="user", content=turn.user_message)
            )
            conversation_history.append(
                ConversationMessage(
                    role="assistant",
                    content=f"Called {response.tool_name}" if response.tool_name else "No tool call"
                )
            )
        
        # Evaluate scenario
        return self.evaluator.evaluate_scenario(scenario, turn_results, mode)
    
    def run_mode(self, mode: str) -> List[ScenarioResult]:
        """Run all scenarios for a specific mode."""
        router = self._create_router(mode)
        results = []
        
        print(f"\nRunning mode: {mode}")
        for scenario_name in tqdm(self.scenarios, desc=f"{mode}"):
            scenario = SCENARIOS[scenario_name]
            result = self.run_scenario(scenario, router, mode)
            results.append(result)
        
        return results
    
    def run_all_modes(self) -> ExperimentResults:
        """Run all modes for all scenarios."""
        experiment_results = ExperimentResults()
        
        for mode in config.MODES:
            mode_results = self.run_mode(mode)
            for result in mode_results:
                experiment_results.add_result(result)
        
        return experiment_results
