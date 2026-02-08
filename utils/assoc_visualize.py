"""Visualization utilities for association-based metrics."""
import json
from pathlib import Path
from typing import Dict, List
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np


def plot_candidate_recall_vs_accuracy(results_dir: Path, output_path: Path):
    """Plot Candidate Recall@N vs Decision Accuracy@N."""
    results_file = results_dir / "results.json"
    with open(results_file, "r") as f:
        results = json.load(f)
    
    # Filter association modes
    assoc_results = [r for r in results if r.get("candidate_recall") is not None]
    
    if not assoc_results:
        print("No association-based results found")
        return
    
    data = []
    for result in assoc_results:
        data.append({
            "Mode": result["mode"],
            "Scenario": result["scenario_name"],
            "Candidate Recall": result["candidate_recall"],
            "Decision Accuracy": result["decision_accuracy_at_n"]
        })
    
    df = pd.DataFrame(data)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Plot 1: Candidate Recall by mode
    sns.barplot(data=df, x="Mode", y="Candidate Recall", hue="Scenario", ax=ax1)
    ax1.set_title("Candidate Recall@N by Mode", fontsize=14)
    ax1.set_ylabel("Candidate Recall", fontsize=12)
    ax1.set_ylim([0, 1.05])
    ax1.axhline(y=0.8, color='r', linestyle='--', alpha=0.5)
    ax1.legend(title="Scenario")
    
    # Plot 2: Decision Accuracy by mode
    sns.barplot(data=df, x="Mode", y="Decision Accuracy", hue="Scenario", ax=ax2)
    ax2.set_title("Decision Accuracy@N by Mode", fontsize=14)
    ax2.set_ylabel("Decision Accuracy", fontsize=12)
    ax2.set_ylim([0, 1.05])
    ax2.axhline(y=0.8, color='r', linestyle='--', alpha=0.5)
    ax2.legend(title="Scenario")
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved candidate recall vs accuracy plot to {output_path}")


def plot_accuracy_collapse_comparison(results_dir: Path, output_path: Path):
    """Plot accuracy collapse point comparison across modes."""
    results_file = results_dir / "results.json"
    with open(results_file, "r") as f:
        results = json.load(f)
    
    # Group by scenario
    scenarios = {}
    for result in results:
        scenario_name = result["scenario_name"]
        if scenario_name not in scenarios:
            scenarios[scenario_name] = []
        scenarios[scenario_name].append(result)
    
    fig, axes = plt.subplots(1, len(scenarios), figsize=(7 * len(scenarios), 5))
    if len(scenarios) == 1:
        axes = [axes]
    
    for idx, (scenario_name, scenario_results) in enumerate(scenarios.items()):
        ax = axes[idx]
        
        # Compute per-turn accuracy for each mode
        for result in scenario_results:
            mode = result["mode"]
            turn_details = result["turn_details"]
            
            # Compute cumulative accuracy
            accuracies = []
            for i in range(1, len(turn_details) + 1):
                correct = sum(1 for t in turn_details[:i] if t["correct"])
                acc = correct / i
                accuracies.append(acc)
            
            turns = list(range(1, len(accuracies) + 1))
            
            # Use different line styles for association modes
            linestyle = '--' if 'assoc' in mode else '-'
            linewidth = 2.5 if 'assoc' in mode else 2
            
            ax.plot(turns, accuracies, marker='o', label=mode, 
                   linestyle=linestyle, linewidth=linewidth, markersize=6)
        
        ax.axhline(y=0.8, color='r', linestyle=':', linewidth=2, label='80% threshold')
        ax.set_xlabel('Turn Number', fontsize=11)
        ax.set_ylabel('Cumulative Accuracy', fontsize=11)
        ax.set_title(f'{scenario_name.replace("_", " ").title()}', fontsize=12)
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.set_ylim([0, 1.05])
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved accuracy collapse comparison to {output_path}")


def plot_association_impact(results_dir: Path, output_path: Path):
    """Plot impact of association scoring on max turns."""
    csv_path = results_dir / "summary.csv"
    df = pd.read_csv(csv_path)
    
    # Compare base modes vs association modes
    comparison_data = []
    
    mode_pairs = [
        ("rag", "rag_assoc"),
        ("rag_fewshot", "rag_fewshot_assoc")
    ]
    
    for base_mode, assoc_mode in mode_pairs:
        base_results = df[df["mode"] == base_mode]
        assoc_results = df[df["mode"] == assoc_mode]
        
        if len(base_results) > 0 and len(assoc_results) > 0:
            for scenario in base_results["scenario"].unique():
                base_max_turn = base_results[base_results["scenario"] == scenario]["max_turn_at_80pct"].values
                assoc_max_turn = assoc_results[assoc_results["scenario"] == scenario]["max_turn_at_80pct"].values
                
                if len(base_max_turn) > 0 and len(assoc_max_turn) > 0:
                    comparison_data.append({
                        "Scenario": scenario,
                        "Base Mode": base_mode,
                        "Base Max Turn": base_max_turn[0],
                        "Assoc Max Turn": assoc_max_turn[0],
                        "Improvement": assoc_max_turn[0] - base_max_turn[0]
                    })
    
    if not comparison_data:
        print("No comparison data available")
        return
    
    comp_df = pd.DataFrame(comparison_data)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Plot 1: Max turns comparison
    x = np.arange(len(comp_df))
    width = 0.35
    
    ax1.bar(x - width/2, comp_df["Base Max Turn"], width, label='Base Mode', alpha=0.8)
    ax1.bar(x + width/2, comp_df["Assoc Max Turn"], width, label='With Association', alpha=0.8)
    
    ax1.set_xlabel('Scenario + Mode', fontsize=11)
    ax1.set_ylabel('Max Turns at 80%', fontsize=11)
    ax1.set_title('Association Impact on Sustained Accuracy', fontsize=14)
    ax1.set_xticks(x)
    ax1.set_xticklabels([f"{row['Scenario']}\n{row['Base Mode']}" 
                         for _, row in comp_df.iterrows()], fontsize=9)
    ax1.legend()
    ax1.grid(True, alpha=0.3, axis='y')
    
    # Plot 2: Improvement
    colors = ['green' if imp > 0 else 'red' if imp < 0 else 'gray' 
              for imp in comp_df["Improvement"]]
    ax2.bar(x, comp_df["Improvement"], color=colors, alpha=0.7)
    ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
    ax2.set_xlabel('Scenario + Mode', fontsize=11)
    ax2.set_ylabel('Turn Improvement', fontsize=11)
    ax2.set_title('Association Scoring Improvement', fontsize=14)
    ax2.set_xticks(x)
    ax2.set_xticklabels([f"{row['Scenario']}\n{row['Base Mode']}" 
                         for _, row in comp_df.iterrows()], fontsize=9)
    ax2.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved association impact plot to {output_path}")


def generate_association_report(results_dir: Path):
    """Generate comprehensive association analysis report."""
    results_file = results_dir / "results.json"
    with open(results_file, "r") as f:
        results = json.load(f)
    
    csv_path = results_dir / "summary.csv"
    df = pd.read_csv(csv_path)
    
    report = []
    report.append("=" * 80)
    report.append("ASSOCIATION-BASED ROUTING ANALYSIS")
    report.append("=" * 80)
    report.append("")
    
    # Filter association modes
    assoc_modes = ["rag_assoc", "rag_fewshot_assoc"]
    assoc_df = df[df["mode"].isin(assoc_modes)]
    
    if len(assoc_df) == 0:
        report.append("No association-based results found.")
    else:
        report.append("## Association Mode Performance")
        report.append("")
        report.append(assoc_df.to_string(index=False))
        report.append("")
        
        # Candidate Recall Analysis
        if "candidate_recall" in assoc_df.columns:
            report.append("## Candidate Recall@N Analysis")
            report.append("")
            avg_recall = assoc_df.groupby("mode")["candidate_recall"].mean()
            for mode, recall in avg_recall.items():
                report.append(f"  {mode}: {recall:.1%} average recall")
            report.append("")
        
        # Compare with base modes
        report.append("## Comparison with Base Modes")
        report.append("")
        
        comparisons = [
            ("rag", "rag_assoc"),
            ("rag_fewshot", "rag_fewshot_assoc")
        ]
        
        for base_mode, assoc_mode in comparisons:
            base_results = df[df["mode"] == base_mode]
            assoc_results = df[df["mode"] == assoc_mode]
            
            if len(base_results) > 0 and len(assoc_results) > 0:
                base_acc = base_results["accuracy"].mean()
                assoc_acc = assoc_results["accuracy"].mean()
                base_max = base_results["max_turn_at_80pct"].mean()
                assoc_max = assoc_results["max_turn_at_80pct"].mean()
                
                report.append(f"### {base_mode} vs {assoc_mode}")
                report.append(f"  Accuracy: {base_acc:.1%} → {assoc_acc:.1%} ({assoc_acc - base_acc:+.1%})")
                report.append(f"  Max Turns: {base_max:.1f} → {assoc_max:.1f} ({assoc_max - base_max:+.1f})")
                report.append("")
    
    report.append("=" * 80)
    
    # Save report
    report_path = results_dir / "association_analysis.txt"
    with open(report_path, "w") as f:
        f.write("\n".join(report))
    
    print(f"\nSaved association analysis to {report_path}")
    print("\n" + "\n".join(report))


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python -m utils.assoc_visualize <results_dir>")
        sys.exit(1)
    
    results_dir = Path(sys.argv[1])
    
    if not results_dir.exists():
        print(f"Error: {results_dir} does not exist")
        sys.exit(1)
    
    print("Generating association-based visualizations...")
    
    # Generate plots
    plot_candidate_recall_vs_accuracy(results_dir, results_dir / "candidate_recall_accuracy.png")
    plot_accuracy_collapse_comparison(results_dir, results_dir / "accuracy_collapse_comparison.png")
    plot_association_impact(results_dir, results_dir / "association_impact.png")
    
    # Generate report
    generate_association_report(results_dir)
    
    print("\nDone! Check the results directory for new files.")
