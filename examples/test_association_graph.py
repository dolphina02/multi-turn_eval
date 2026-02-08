#!/usr/bin/env python3
"""Example: Test tool association graph."""
from tools.catalog import ToolCatalog
from tools.association import ToolAssociationGraph


def main():
    print("=" * 80)
    print("Tool Association Graph Test")
    print("=" * 80)
    
    # Create catalog and graph
    catalog = ToolCatalog()
    graph = ToolAssociationGraph(catalog)
    
    # Print association matrix
    print("\n## Insurance Tools Association Matrix")
    insurance_tools = [t.name for t in catalog.get_tools_by_domain("insurance")]
    graph.print_association_matrix(insurance_tools)
    
    print("\n## ITSM Tools Association Matrix")
    itsm_tools = [t.name for t in catalog.get_tools_by_domain("itsm")]
    graph.print_association_matrix(itsm_tools)
    
    # Test association scoring
    print("\n## Example: Tools Associated with 'create_claim'")
    print("=" * 80)
    associated = graph.get_associated_tools("create_claim", top_k=5)
    for tool_name, score in associated:
        print(f"  {tool_name}: {score:.3f}")
    
    print("\n## Example: Tools Associated with 'assess_claim_risk'")
    print("=" * 80)
    associated = graph.get_associated_tools("assess_claim_risk", top_k=5)
    for tool_name, score in associated:
        print(f"  {tool_name}: {score:.3f}")
    
    print("\n## Example: Tools Associated with 'create_storage_request'")
    print("=" * 80)
    associated = graph.get_associated_tools("create_storage_request", top_k=5)
    for tool_name, score in associated:
        print(f"  {tool_name}: {score:.3f}")
    
    # Test candidate generation
    print("\n## Example: Candidate Generation")
    print("=" * 80)
    
    # Simulate query relevance scores
    query_relevance = [
        ("assess_claim_risk", 0.9),
        ("create_claim", 0.7),
        ("transcribe_audio", 0.5),
    ]
    
    # Simulate previous tools
    previous_tools = ["create_claim"]
    
    candidates = graph.generate_candidates(
        query_relevance_scores=query_relevance,
        previous_tools=previous_tools,
        top_n=8
    )
    
    print(f"Query relevance: {query_relevance}")
    print(f"Previous tools: {previous_tools}")
    print(f"\nGenerated candidates (top 8):")
    for i, tool_name in enumerate(candidates, 1):
        print(f"  {i}. {tool_name}")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()
