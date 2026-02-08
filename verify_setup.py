#!/usr/bin/env python3
"""Verify the benchmark setup is correct."""
import sys
from pathlib import Path


def check_imports():
    """Check all modules can be imported."""
    print("Checking imports...")
    errors = []
    
    modules = [
        "scenarios",
        "tools",
        "retriever",
        "router",
        "eval",
        "experiments",
        "config",
    ]
    
    for module in modules:
        try:
            __import__(module)
            print(f"  ✓ {module}")
        except ImportError as e:
            print(f"  ✗ {module}: {e}")
            errors.append(module)
    
    return len(errors) == 0


def check_scenarios():
    """Check scenarios are properly defined."""
    print("\nChecking scenarios...")
    from scenarios import SCENARIOS
    
    for name, scenario in SCENARIOS.items():
        print(f"  ✓ {name}: {len(scenario.turns)} turns")
        
        # Validate structure
        for turn in scenario.turns:
            assert turn.turn_number > 0
            assert turn.user_message
            assert turn.expected_call.decision in ["call", "no_call"]
    
    return True


def check_tools():
    """Check tool catalog."""
    print("\nChecking tools...")
    from tools.catalog import ToolCatalog
    
    catalog = ToolCatalog()
    tools = catalog.get_all_tools()
    
    print(f"  ✓ Total tools: {len(tools)}")
    
    domains = {}
    for tool in tools:
        domains[tool.domain] = domains.get(tool.domain, 0) + 1
    
    for domain, count in domains.items():
        print(f"    - {domain}: {count} tools")
    
    return True


def check_policies():
    """Check policy documents."""
    print("\nChecking policies...")
    from tools.policy import PolicyDocument
    
    policy_doc = PolicyDocument()
    policies = policy_doc.get_all_policies()
    
    print(f"  ✓ Total policies: {len(policies)}")
    
    return True


def check_examples():
    """Check few-shot examples."""
    print("\nChecking few-shot examples...")
    from retriever.example_store import ExampleStore
    
    store = ExampleStore()
    print(f"  ✓ Total examples: {len(store.examples)}")
    
    # Count by domain
    call_examples = sum(1 for ex in store.examples if ex.tool_name)
    no_call_examples = sum(1 for ex in store.examples if not ex.tool_name)
    
    print(f"    - Tool call examples: {call_examples}")
    print(f"    - No-call examples: {no_call_examples}")
    
    return True


def check_config():
    """Check configuration."""
    print("\nChecking configuration...")
    import config
    
    if not config.OPENROUTER_API_KEY:
        print("  ⚠ OPENROUTER_API_KEY not set")
        print("    Set with: export OPENROUTER_API_KEY='your-key'")
    else:
        key_preview = config.OPENROUTER_API_KEY[:10] + "..."
        print(f"  ✓ API key set: {key_preview}")
    
    print(f"  ✓ Model: {config.DEFAULT_MODEL}")
    print(f"  ✓ Modes: {', '.join(config.MODES)}")
    print(f"  ✓ Accuracy threshold: {config.ACCURACY_THRESHOLD}")
    
    return True


def check_dependencies():
    """Check required packages."""
    print("\nChecking dependencies...")
    
    required = [
        "openai",
        "pandas",
        "matplotlib",
        "seaborn",
        "pydantic",
        "tqdm",
        "numpy",
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} (missing)")
            missing.append(package)
    
    if missing:
        print(f"\nInstall missing packages:")
        print(f"  pip install {' '.join(missing)}")
        return False
    
    return True


def main():
    """Run all checks."""
    print("=" * 60)
    print("Agent Reliability Benchmark - Setup Verification")
    print("=" * 60)
    
    checks = [
        ("Dependencies", check_dependencies),
        ("Imports", check_imports),
        ("Scenarios", check_scenarios),
        ("Tools", check_tools),
        ("Policies", check_policies),
        ("Examples", check_examples),
        ("Configuration", check_config),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            success = check_func()
            results.append((name, success))
        except Exception as e:
            print(f"\n✗ Error in {name}: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    
    for name, success in results:
        status = "✓" if success else "✗"
        print(f"{status} {name}")
    
    all_passed = all(success for _, success in results)
    
    if all_passed:
        print("\n✓ All checks passed! Ready to run benchmarks.")
        print("\nNext steps:")
        print("  1. Set OPENROUTER_API_KEY if not already set")
        print("  2. Run: python main.py")
        print("  3. Check results/ directory for output")
        return 0
    else:
        print("\n✗ Some checks failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
