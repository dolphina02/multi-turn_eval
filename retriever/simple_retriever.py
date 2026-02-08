"""Simple retrieval implementation using keyword matching."""
from typing import List, Dict, Any
import re
from collections import Counter


class SimpleRetriever:
    """Simple keyword-based retriever for tool catalog and policies."""
    
    def __init__(self, tool_chunks: List[str], policy_chunks: List[str]):
        self.tool_chunks = tool_chunks
        self.policy_chunks = policy_chunks
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text."""
        # Convert to lowercase and split
        words = re.findall(r'\b\w+\b', text.lower())
        # Filter out common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                     'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'be', 'been',
                     'i', 'you', 'we', 'they', 'it', 'this', 'that', 'can', 'need'}
        return [w for w in words if w not in stop_words and len(w) > 2]
    
    def _score_chunk(self, chunk: str, query_keywords: List[str]) -> float:
        """Score a chunk based on keyword overlap."""
        chunk_keywords = self._extract_keywords(chunk)
        chunk_counter = Counter(chunk_keywords)
        
        score = 0.0
        for keyword in query_keywords:
            if keyword in chunk_counter:
                # TF-like scoring
                score += chunk_counter[keyword]
        
        return score
    
    def retrieve_tools(self, query: str, top_k: int = 5) -> List[str]:
        """Retrieve relevant tool chunks."""
        query_keywords = self._extract_keywords(query)
        
        # Score all chunks
        scored_chunks = [
            (chunk, self._score_chunk(chunk, query_keywords))
            for chunk in self.tool_chunks
        ]
        
        # Sort by score and return top-k
        scored_chunks.sort(key=lambda x: x[1], reverse=True)
        return [chunk for chunk, score in scored_chunks[:top_k] if score > 0]
    
    def retrieve_policies(self, query: str, top_k: int = 3) -> List[str]:
        """Retrieve relevant policy chunks."""
        query_keywords = self._extract_keywords(query)
        
        # Score all chunks
        scored_chunks = [
            (chunk, self._score_chunk(chunk, query_keywords))
            for chunk in self.policy_chunks
        ]
        
        # Sort by score and return top-k
        scored_chunks.sort(key=lambda x: x[1], reverse=True)
        return [chunk for chunk, score in scored_chunks[:top_k] if score > 0]
    
    def retrieve_combined(self, query: str, top_k_tools: int = 5, 
                         top_k_policies: int = 3) -> Dict[str, List[str]]:
        """Retrieve both tools and policies."""
        return {
            "tools": self.retrieve_tools(query, top_k_tools),
            "policies": self.retrieve_policies(query, top_k_policies)
        }
