"""Tests for retrieval engine."""
import pytest
from retriever.simple_retriever import SimpleRetriever


def test_retrieve_tools():
    """Test tool retrieval."""
    tool_chunks = [
        "Tool: create_claim\nDescription: Create insurance claim",
        "Tool: assess_risk\nDescription: Assess claim risk level",
        "Tool: send_email\nDescription: Send email notification"
    ]
    
    retriever = SimpleRetriever(tool_chunks=tool_chunks, policy_chunks=[])
    
    results = retriever.retrieve_tools("I need to create a new claim", top_k=2)
    
    assert len(results) > 0
    assert any("create_claim" in r for r in results)


def test_retrieve_policies():
    """Test policy retrieval."""
    policy_chunks = [
        "POLICY: Always mask PII before storage",
        "POLICY: Risk assessment requires damage amount",
        "POLICY: Email notifications for high priority"
    ]
    
    retriever = SimpleRetriever(tool_chunks=[], policy_chunks=policy_chunks)
    
    results = retriever.retrieve_policies("What about PII handling?", top_k=2)
    
    assert len(results) > 0
    assert any("PII" in r for r in results)


def test_keyword_extraction():
    """Test keyword extraction."""
    retriever = SimpleRetriever(tool_chunks=[], policy_chunks=[])
    
    keywords = retriever._extract_keywords("I need to create a new insurance claim")
    
    assert "create" in keywords
    assert "insurance" in keywords
    assert "claim" in keywords
    assert "the" not in keywords  # Stop word
