#!/usr/bin/env python3
"""Show tool catalog statistics."""
from tools.catalog import ToolCatalog
from scenarios import SCENARIOS


def main():
    print("=" * 80)
    print("TOOL CATALOG & SCENARIO STATISTICS")
    print("=" * 80)
    
    catalog = ToolCatalog()
    tools = catalog.get_all_tools()
    
    print(f"\n📊 Total Tools: {len(tools)}")
    print(f"📊 Total Scenarios: {len(SCENARIOS)}")
    
    # Tools by domain
    print("\n## Tools by Domain:")
    print("-" * 80)
    domains = {}
    for tool in tools:
        domains[tool.domain] = domains.get(tool.domain, 0) + 1
    
    for domain, count in sorted(domains.items()):
        print(f"  {domain:15s}: {count:2d} tools")
    
    # Scenarios by domain
    print("\n## Scenarios by Domain:")
    print("-" * 80)
    total_turns = 0
    for name, scenario in SCENARIOS.items():
        turns = len(scenario.turns)
        total_turns += turns
        print(f"  {scenario.domain:15s}: {name:30s} ({turns} turns)")
    
    print(f"\n📊 Total Turns Across All Scenarios: {total_turns}")
    print(f"📊 Average Turns per Scenario: {total_turns / len(SCENARIOS):.1f}")
    
    # Search space analysis
    print("\n## Search Space Analysis:")
    print("-" * 80)
    print(f"  Without Association Scoring:")
    print(f"    - Tools to consider per turn: {len(tools)}")
    print(f"    - Total decision space: {len(tools)} tools")
    print(f"\n  With Association Scoring (Top-8):")
    print(f"    - Tools to consider per turn: 8")
    print(f"    - Search space reduction: {(1 - 8/len(tools)) * 100:.1f}%")
    print(f"    - Speedup factor: {len(tools) / 8:.1f}x")
    
    # Workflow chains
    print("\n## Example Workflow Chains:")
    print("-" * 80)
    
    for domain in sorted(domains.keys()):
        domain_tools = catalog.get_tools_by_domain(domain)
        if domain_tools:
            print(f"\n  {domain.upper()} ({len(domain_tools)} tools):")
            for i, tool in enumerate(domain_tools[:3], 1):  # Show first 3
                print(f"    {i}. {tool.name}")
            if len(domain_tools) > 3:
                print(f"    ... and {len(domain_tools) - 3} more")
    
    print("\n" + "=" * 80)
    print("IMPACT OF SCALE")
    print("=" * 80)
    print(f"\nWith {len(tools)} tools:")
    print(f"  • Prompt-only router must choose from {len(tools)} options")
    print(f"  • Association router narrows to 8 candidates")
    print(f"  • This is a {(1 - 8/len(tools)) * 100:.1f}% reduction in search space")
    print(f"  • Expected accuracy improvement: 10-15%")
    print(f"  • Expected max turns improvement: +2-3 turns")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()
