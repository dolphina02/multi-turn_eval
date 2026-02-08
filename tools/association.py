"""Tool association graph for candidate generation."""
from typing import Dict, List, Tuple, Set
from .catalog import Tool, ToolCatalog


class ToolAssociationGraph:
    """Computes association scores between tools for candidate narrowing."""
    
    def __init__(self, catalog: ToolCatalog):
        self.catalog = catalog
        self.tools = catalog.get_all_tools()
        self._cache: Dict[Tuple[str, str], float] = {}
    
    def compute_association_score(self, tool_a: Tool, tool_b: Tool) -> float:
        """
        Compute association score between two tools.
        
        Score is in [0, 1] based on:
        - Shared inputs/outputs overlap (0.3 weight)
        - Same domain bonus (0.2 weight)
        - Tag similarity (0.2 weight)
        - Pre->post compatibility (0.3 weight)
        
        Returns:
            float: Association score in [0, 1]
        """
        # Check cache
        cache_key = (tool_a.name, tool_b.name)
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        score = 0.0
        
        # 1. Input/Output overlap (0.3 weight)
        io_score = self._compute_io_overlap(tool_a, tool_b)
        score += 0.3 * io_score
        
        # 2. Same domain bonus (0.2 weight)
        domain_score = 1.0 if tool_a.domain == tool_b.domain else 0.0
        score += 0.2 * domain_score
        
        # 3. Tag similarity (0.2 weight)
        tag_score = self._compute_tag_similarity(tool_a, tool_b)
        score += 0.2 * tag_score
        
        # 4. Pre->post compatibility (0.3 weight)
        workflow_score = self._compute_workflow_compatibility(tool_a, tool_b)
        score += 0.3 * workflow_score
        
        # Cache result
        self._cache[cache_key] = score
        
        return score
    
    def _compute_io_overlap(self, tool_a: Tool, tool_b: Tool) -> float:
        """Compute input/output overlap score."""
        # Check if A's outputs match B's inputs (workflow link)
        a_outputs = set(tool_a.outputs)
        b_inputs = set(tool_b.inputs)
        
        if not a_outputs or not b_inputs:
            return 0.0
        
        overlap = len(a_outputs & b_inputs)
        max_possible = max(len(a_outputs), len(b_inputs))
        
        return overlap / max_possible if max_possible > 0 else 0.0
    
    def _compute_tag_similarity(self, tool_a: Tool, tool_b: Tool) -> float:
        """Compute tag similarity using Jaccard index."""
        tags_a = set(tool_a.tags)
        tags_b = set(tool_b.tags)
        
        if not tags_a or not tags_b:
            return 0.0
        
        intersection = len(tags_a & tags_b)
        union = len(tags_a | tags_b)
        
        return intersection / union if union > 0 else 0.0
    
    def _compute_workflow_compatibility(self, tool_a: Tool, tool_b: Tool) -> float:
        """Compute workflow compatibility based on pre/postconditions."""
        # Check if A's postconditions satisfy B's preconditions
        a_postconds = set(tool_a.postconditions)
        b_preconds = set(tool_b.preconditions)
        
        if not a_postconds or not b_preconds:
            return 0.0
        
        satisfied = len(a_postconds & b_preconds)
        required = len(b_preconds)
        
        return satisfied / required if required > 0 else 0.0
    
    def get_associated_tools(
        self,
        previous_tool: str,
        top_k: int = 8,
        min_score: float = 0.1
    ) -> List[Tuple[str, float]]:
        """
        Get tools associated with a previous tool.
        
        Args:
            previous_tool: Name of the previous tool
            top_k: Number of top associated tools to return
            min_score: Minimum association score threshold
            
        Returns:
            List of (tool_name, score) tuples, sorted by score descending
        """
        prev_tool_obj = self.catalog.get_tool(previous_tool)
        if not prev_tool_obj:
            return []
        
        scores = []
        for tool in self.tools:
            if tool.name == previous_tool:
                continue
            
            score = self.compute_association_score(prev_tool_obj, tool)
            if score >= min_score:
                scores.append((tool.name, score))
        
        # Sort by score descending
        scores.sort(key=lambda x: x[1], reverse=True)
        
        return scores[:top_k]
    
    def generate_candidates(
        self,
        query_relevance_scores: List[Tuple[str, float]],
        previous_tools: List[str],
        top_n: int = 8,
        query_weight: float = 0.6,
        assoc_weight: float = 0.4
    ) -> List[str]:
        """
        Generate candidate tools combining query relevance and association.
        
        Args:
            query_relevance_scores: List of (tool_name, relevance_score) from retriever
            previous_tools: List of previously used tool names in conversation
            top_n: Number of candidates to return
            query_weight: Weight for query relevance (default 0.6)
            assoc_weight: Weight for association score (default 0.4)
            
        Returns:
            List of candidate tool names
        """
        # Start with query relevance scores
        combined_scores: Dict[str, float] = {}
        
        for tool_name, relevance in query_relevance_scores:
            combined_scores[tool_name] = query_weight * relevance
        
        # Add association boost from previous tools
        if previous_tools:
            most_recent = previous_tools[-1]
            associated = self.get_associated_tools(most_recent, top_k=top_n * 2)
            
            for tool_name, assoc_score in associated:
                if tool_name in combined_scores:
                    combined_scores[tool_name] += assoc_weight * assoc_score
                else:
                    combined_scores[tool_name] = assoc_weight * assoc_score
        
        # Sort and return top-N
        sorted_tools = sorted(
            combined_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [tool_name for tool_name, _ in sorted_tools[:top_n]]
    
    def print_association_matrix(self, tools: List[str] = None):
        """Print association matrix for debugging."""
        if tools is None:
            tools = [t.name for t in self.tools[:8]]  # First 8 tools
        
        print("\nTool Association Matrix:")
        print("=" * 80)
        
        # Header
        print(f"{'Tool':<25}", end="")
        for tool_name in tools:
            print(f"{tool_name[:10]:>12}", end="")
        print()
        print("-" * 80)
        
        # Rows
        for tool_a_name in tools:
            tool_a = self.catalog.get_tool(tool_a_name)
            print(f"{tool_a_name:<25}", end="")
            
            for tool_b_name in tools:
                tool_b = self.catalog.get_tool(tool_b_name)
                if tool_a and tool_b:
                    score = self.compute_association_score(tool_a, tool_b)
                    print(f"{score:>12.3f}", end="")
                else:
                    print(f"{'N/A':>12}", end="")
            print()
        
        print("=" * 80)
