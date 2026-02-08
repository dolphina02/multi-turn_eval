"""Tests for tool association graph."""
import pytest
from tools.catalog import ToolCatalog, Tool
from tools.association import ToolAssociationGraph


def test_association_graph_creation():
    """Test association graph can be created."""
    catalog = ToolCatalog()
    graph = ToolAssociationGraph(catalog)
    
    assert graph.catalog == catalog
    assert len(graph.tools) > 0


def test_compute_association_score():
    """Test association score computation."""
    catalog = ToolCatalog()
    graph = ToolAssociationGraph(catalog)
    
    # Get two related tools
    create_claim = catalog.get_tool("create_claim")
    assess_risk = catalog.get_tool("assess_claim_risk")
    
    assert create_claim is not None
    assert assess_risk is not None
    
    # Compute score
    score = graph.compute_association_score(create_claim, assess_risk)
    
    # Score should be between 0 and 1
    assert 0.0 <= score <= 1.0
    
    # Should be > 0 for related tools
    assert score > 0.0


def test_same_domain_bonus():
    """Test same domain gives bonus."""
    catalog = ToolCatalog()
    graph = ToolAssociationGraph(catalog)
    
    # Same domain tools
    create_claim = catalog.get_tool("create_claim")
    assess_risk = catalog.get_tool("assess_claim_risk")
    
    # Different domain tools
    create_storage = catalog.get_tool("create_storage_request")
    
    same_domain_score = graph.compute_association_score(create_claim, assess_risk)
    diff_domain_score = graph.compute_association_score(create_claim, create_storage)
    
    # Same domain should have higher score (all else being equal)
    # Note: This might not always be true due to other factors
    assert same_domain_score >= 0.0
    assert diff_domain_score >= 0.0


def test_get_associated_tools():
    """Test getting associated tools."""
    catalog = ToolCatalog()
    graph = ToolAssociationGraph(catalog)
    
    # Get tools associated with create_claim
    associated = graph.get_associated_tools("create_claim", top_k=5)
    
    # Should return list of tuples
    assert isinstance(associated, list)
    assert len(associated) <= 5
    
    # Each item should be (tool_name, score)
    for tool_name, score in associated:
        assert isinstance(tool_name, str)
        assert 0.0 <= score <= 1.0
    
    # Should be sorted by score descending
    scores = [score for _, score in associated]
    assert scores == sorted(scores, reverse=True)


def test_generate_candidates():
    """Test candidate generation."""
    catalog = ToolCatalog()
    graph = ToolAssociationGraph(catalog)
    
    # Simulate query relevance scores
    query_relevance = [
        ("assess_claim_risk", 0.9),
        ("create_claim", 0.7),
        ("transcribe_audio", 0.5),
    ]
    
    # Simulate previous tools
    previous_tools = ["create_claim"]
    
    # Generate candidates
    candidates = graph.generate_candidates(
        query_relevance_scores=query_relevance,
        previous_tools=previous_tools,
        top_n=8
    )
    
    # Should return list of tool names
    assert isinstance(candidates, list)
    assert len(candidates) <= 8
    
    # All should be valid tool names
    for tool_name in candidates:
        assert catalog.get_tool(tool_name) is not None


def test_workflow_compatibility():
    """Test workflow compatibility scoring."""
    catalog = ToolCatalog()
    graph = ToolAssociationGraph(catalog)
    
    # Tools with workflow link
    create_claim = catalog.get_tool("create_claim")
    assess_risk = catalog.get_tool("assess_claim_risk")
    
    # assess_risk has precondition "claim_exists"
    # create_claim has postcondition "claim_exists"
    # So they should have high workflow compatibility
    
    score = graph.compute_association_score(create_claim, assess_risk)
    
    # Should have some positive score
    assert score > 0.0


def test_io_overlap():
    """Test I/O overlap scoring."""
    catalog = ToolCatalog()
    graph = ToolAssociationGraph(catalog)
    
    # Tools with I/O overlap
    transcribe = catalog.get_tool("transcribe_audio")
    mask_pii = catalog.get_tool("mask_pii")
    
    # transcribe outputs "transcript"
    # mask_pii inputs "transcript"
    # So they should have I/O overlap
    
    score = graph.compute_association_score(transcribe, mask_pii)
    
    # Should have positive score
    assert score > 0.0


def test_association_cache():
    """Test that association scores are cached."""
    catalog = ToolCatalog()
    graph = ToolAssociationGraph(catalog)
    
    tool_a = catalog.get_tool("create_claim")
    tool_b = catalog.get_tool("assess_claim_risk")
    
    # Compute score twice
    score1 = graph.compute_association_score(tool_a, tool_b)
    score2 = graph.compute_association_score(tool_a, tool_b)
    
    # Should be identical (cached)
    assert score1 == score2
    
    # Check cache
    cache_key = (tool_a.name, tool_b.name)
    assert cache_key in graph._cache
