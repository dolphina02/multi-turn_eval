#!/usr/bin/env python3
"""Main entry point for agent reliability benchmark."""
import argparse
from pathlib import Path
from experiments.runner import ExperimentRunner
import config


def main():
    parser = argparse.ArgumentParser(
        description="Agent Reliability Benchmark - Multi-turn Tool Routing Evaluation"
    )
    parser.add_argument(
        "--scenarios",
        nargs="+",
        default=["all"],
        help="Scenarios to run (insurance, itsm, or all)"
    )
    parser.add_argument(
        "--modes",
        nargs="+",
        default=["all"],
        help="Modes to run (prompt_only, policy_only, rag, rag_fewshot, or all)"
    )
    parser.add_argument(
        "--model",
        default=config.DEFAULT_MODEL,
        help="Model to use for routing"
    )
    parser.add_argument(
        "--output",
        default="results",
        help="Output directory for results"
    )
    
    args = parser.parse_args()
    
    # Validate API key
    if not config.OPENROUTER_API_KEY:
        print("Error: OPENROUTER_API_KEY environment variable not set")
        print("Please set it with: export OPENROUTER_API_KEY='your-key'")
        return
    
    # Parse scenarios
    if "all" in args.scenarios:
        scenarios = list(config.SCENARIOS.keys()) if hasattr(config, 'SCENARIOS') else ["insurance", "itsm"]
    else:
        scenarios = args.scenarios
    
    # Parse modes
    if "all" in args.modes:
        modes_to_run = config.MODES
    else:
        modes_to_run = args.modes
    
    # Override config modes temporarily
    original_modes = config.MODES
    config.MODES = modes_to_run
    
    print("=" * 60)
    print("Agent Reliability Benchmark")
    print("=" * 60)
    print(f"Model: {args.model}")
    print(f"Scenarios: {', '.join(scenarios)}")
    print(f"Modes: {', '.join(modes_to_run)}")
    print(f"Output: {args.output}")
    print("=" * 60)
    
    # Run experiments
    runner = ExperimentRunner(model=args.model, scenarios=scenarios)
    results = runner.run_all_modes()
    
    # Save results
    output_dir = Path(args.output)
    results.save(output_dir)
    results.plot(output_dir)
    
    # Restore original modes
    config.MODES = original_modes
    
    print("\n" + "=" * 60)
    print("Benchmark Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
