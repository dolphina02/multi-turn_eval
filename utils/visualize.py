"""Visualization utilities for benchmark results."""
import json
from pathlib import Path
from typing import Dict, List
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def load_results(results_dir: Path) -> Dict:
    """Load results from JSON file."""
    json_path = results_dir / "results.json"
    with open(json_path, "r") as f:
        return json.load(f)


def create_comparison_table(results_dir: Path) -> pd.DataFrame:
    """Create comparison table from results."""
    csv_path = results_dir / "summary.csv"
    return pd.read_csv(csv_path)


def plot_confidence_distribution(results_dir: Path, output_path: Path):
    """Plot confidence score distributions by mode and correctness."""
    results = load_results(results_dir)
    
    data = []
    for result in results:
        for turn in result["turn_details"]:
            data.append({
                "Mode": result["mode"],
                "Confidence": turn["confidence"],
                "Correct": "Correct" if turn["correct"] else "Incorrect"
            })
    
    df = pd.DataFrame(data)
    
    plt.figure(figsize=(12, 6))
    sns.violinplot(data=df, x="Mode", y="Confidence", hue="Correct", split=True)
    plt.title("Confidence Distribution by Mode and Correctness", fontsize=14)
    plt.ylabel("Confidence Score", fontsize=12)
    plt.xlabel("Mode", fontsize=12)
    plt.ylim([0, 1.05])
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved confidence distribution to {output_path}")


def plot_tool_accuracy_heatmap(results_dir: Path, output_path: Path):
    """Plot heatmap of tool-specific accuracy."""
    results = load_results(results_dir)
    
    # Collect tool accuracy by mode
    tool_accuracy = {}
    
    for result in results:
        mode = result["mode"]
        if mode not in tool_accuracy:
            tool_accuracy[mode] = {}
        
        for turn in result["turn_details"]:
            tool = turn["expected_tool"]
            if tool:
                if tool not in tool_accuracy[mode]:
                    tool_accuracy[mode][tool] = {"correct": 0, "total": 0}
                
                tool_accuracy[mode][tool]["total"] += 1
                if turn["correct"]:
                    tool_accuracy[mode][tool]["correct"] += 1
    
    # Convert to DataFrame
    data = []
    for mode, tools in tool_accuracy.items():
        for tool, stats in tools.items():
            accuracy = stats["correct"] / stats["total"] if stats["total"] > 0 else 0
            data.append({
                "Mode": mode,
                "Tool": tool,
                "Accuracy": accuracy
            })
    
    df = pd.DataFrame(data)
    pivot = df.pivot(index="Tool", columns="Mode", values="Accuracy")
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(pivot, annot=True, fmt=".2f", cmap="RdYlGn", vmin=0, vmax=1, cbar_kws={"label": "Accuracy"})
    plt.title("Tool-Specific Accuracy by Mode", fontsize=14)
    plt.ylabel("Tool", fontsize=12)
    plt.xlabel("Mode", fontsize=12)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved tool accuracy heatmap to {output_path}")


def generate_report(results_dir: Path):
    """Generate comprehensive analysis report."""
    results = load_results(results_dir)
    df = create_comparison_table(results_dir)
    
    report = []
    report.append("=" * 80)
    report.append("AGENT RELIABILITY BENCHMARK - ANALYSIS REPORT")
    report.append("=" * 80)
    report.append("")
    
    # Overall summary
    report.append("## Overall Summary")
    report.append("")
    report.append(df.to_string(index=False))
    report.append("")
    
    # Best performing mode
    best_mode = df.loc[df["accuracy"].idxmax()]
    report.append(f"## Best Performing Mode")
    report.append(f"Mode: {best_mode['mode']}")
    report.append(f"Scenario: {best_mode['scenario']}")
    report.append(f"Accuracy: {best_mode['accuracy']:.1%}")
    report.append(f"Max Turn at 80%: {best_mode['max_turn_at_80pct']}")
    report.append("")
    
    # Mode comparison
    report.append("## Mode Comparison (Average Across Scenarios)")
    mode_avg = df.groupby("mode").agg({
        "accuracy": "mean",
        "max_turn_at_80pct": "mean",
        "avg_confidence": "mean"
    }).round(3)
    report.append(mode_avg.to_string())
    report.append("")
    
    # Scenario comparison
    report.append("## Scenario Comparison (Average Across Modes)")
    scenario_avg = df.groupby("scenario").agg({
        "accuracy": "mean",
        "max_turn_at_80pct": "mean",
        "avg_confidence": "mean"
    }).round(3)
    report.append(scenario_avg.to_string())
    report.append("")
    
    # Key findings
    report.append("## Key Findings")
    report.append("")
    
    prompt_only_acc = df[df["mode"] == "prompt_only"]["accuracy"].mean()
    rag_fewshot_acc = df[df["mode"] == "rag_fewshot"]["accuracy"].mean()
    improvement = ((rag_fewshot_acc - prompt_only_acc) / prompt_only_acc) * 100
    
    report.append(f"1. RAG + Few-shot improves accuracy by {improvement:.1f}% over prompt-only")
    report.append(f"2. Average accuracy: Prompt-only {prompt_only_acc:.1%}, RAG+Few-shot {rag_fewshot_acc:.1%}")
    
    avg_max_turn = df.groupby("mode")["max_turn_at_80pct"].mean()
    report.append(f"3. Average max turns at 80%:")
    for mode, turns in avg_max_turn.items():
        report.append(f"   - {mode}: {turns:.1f} turns")
    
    report.append("")
    report.append("=" * 80)
    
    # Save report
    report_path = results_dir / "analysis_report.txt"
    with open(report_path, "w") as f:
        f.write("\n".join(report))
    
    print(f"\nSaved analysis report to {report_path}")
    print("\n" + "\n".join(report))


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python -m utils.visualize <results_dir>")
        sys.exit(1)
    
    results_dir = Path(sys.argv[1])
    
    if not results_dir.exists():
        print(f"Error: {results_dir} does not exist")
        sys.exit(1)
    
    print("Generating additional visualizations...")
    
    # Generate plots
    plot_confidence_distribution(results_dir, results_dir / "confidence_distribution.png")
    plot_tool_accuracy_heatmap(results_dir, results_dir / "tool_accuracy_heatmap.png")
    
    # Generate report
    generate_report(results_dir)
    
    print("\nDone! Check the results directory for new files.")
