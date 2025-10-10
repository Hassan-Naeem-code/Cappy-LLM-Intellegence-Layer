"""
Graph-Based Reasoning

Reasoning over knowledge graphs to answer complex queries,
infer new knowledge, and perform multi-hop reasoning.

Features:
- Multi-hop reasoning
- Path-based inference
- Semantic similarity reasoning
- Rule-based inference
- Question answering over graphs

Author: Cappy Intelligence Layer
Version: 1.0
"""

import logging
from collections import defaultdict
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Set, Tuple

from .entity_extractor import EntityType, RelationType
from .graph_builder import GraphEdge, GraphNode, KnowledgeGraph

logger = logging.getLogger(__name__)


@dataclass
class ReasoningResult:
    """Result from reasoning process"""

    answer: str  # The answer or inference
    confidence: float  # Confidence in answer (0-1)
    evidence: List[str]  # Supporting evidence (paths, nodes, etc.)
    reasoning_type: str  # Type of reasoning used
    metadata: Optional[Dict[str, Any]] = None


class GraphReasoner:
    """Reasoning engine for knowledge graphs"""

    def __init__(self, graph: KnowledgeGraph, config: Optional[Dict[str, Any]] = None):
        """
        Initialize graph reasoner.

        Args:
            graph: Knowledge graph to reason over
            config: Optional configuration
        """
        self.graph = graph
        self.config = config or {}

        # Reasoning parameters
        self.max_hops = self.config.get("max_hops", 3)
        self.min_confidence = self.config.get("min_confidence", 0.5)

        logger.info(f"GraphReasoner initialized (max_hops={self.max_hops})")

    def answer_question(self, question: str) -> ReasoningResult:
        """
        Answer a question using the knowledge graph.

        Args:
            question: Natural language question

        Returns:
            Reasoning result
        """
        # Parse question to extract entities and intent
        entities, intent = self._parse_question(question)

        if not entities:
            return ReasoningResult(
                answer="Unable to find relevant entities in question",
                confidence=0.0,
                evidence=[],
                reasoning_type="failed",
            )

        # Route to appropriate reasoning method based on intent
        if intent == "what_is":
            return self._answer_what_is(entities)
        elif intent == "where":
            return self._answer_where(entities)
        elif intent == "who":
            return self._answer_who(entities)
        elif intent == "relationship":
            return self._answer_relationship(entities)
        else:
            return self._answer_generic(question, entities)

    def infer_relationships(
        self, source_text: str, target_text: str
    ) -> List[Tuple[str, float]]:
        """
        Infer possible relationships between two entities.

        Args:
            source_text: Source entity
            target_text: Target entity

        Returns:
            List of (relation_type, confidence) tuples
        """
        source_node = self.graph.get_node_by_text(source_text)
        target_node = self.graph.get_node_by_text(target_text)

        if not source_node or not target_node:
            return []

        inferred = []

        # Find paths between entities
        paths = self.graph.find_paths(
            source_node.id, target_node.id, max_length=self.max_hops
        )

        if paths:
            # Direct or short path exists
            for path in paths[:5]:  # Check first 5 paths
                # Analyze path to infer relationship
                relations = self._extract_relations_from_path(path)
                for rel, conf in relations:
                    inferred.append((rel, conf))

        # Infer based on shared neighbors
        source_neighbors = set(n.id for n in self.graph.get_neighbors(source_node.id))
        target_neighbors = set(n.id for n in self.graph.get_neighbors(target_node.id))

        shared = source_neighbors.intersection(target_neighbors)
        if shared:
            # Entities share connections - likely related
            inferred.append(("similar_to", 0.6))

        return inferred

    def find_similar_entities(
        self, entity_text: str, top_k: int = 5
    ) -> List[Tuple[GraphNode, float]]:
        """
        Find entities similar to the given entity.

        Args:
            entity_text: Entity to find similar to
            top_k: Number of results

        Returns:
            List of (node, similarity_score) tuples
        """
        entity_node = self.graph.get_node_by_text(entity_text)
        if not entity_node:
            return []

        similarities = []

        # Get entity neighbors and their types
        neighbors = self.graph.get_neighbors(entity_node.id, direction="both")
        neighbor_types = {n.type for n in neighbors}

        # Compare with other entities
        for node_id, node in self.graph.nodes.items():
            if node_id == entity_node.id:
                continue

            # Calculate similarity based on:
            # 1. Shared neighbor count
            # 2. Type similarity
            # 3. Relationship patterns

            node_neighbors = self.graph.get_neighbors(node_id, direction="both")
            node_neighbor_types = {n.type for n in node_neighbors}

            # Shared neighbors
            shared_neighbors = len(
                set(n.id for n in neighbors).intersection(
                    set(n.id for n in node_neighbors)
                )
            )

            # Type similarity
            type_match = 1.0 if node.type == entity_node.type else 0.5

            # Calculate similarity
            neighbor_sim = shared_neighbors / max(len(neighbors), 1)
            similarity = 0.6 * neighbor_sim + 0.4 * type_match

            if similarity > 0.1:
                similarities.append((node, similarity))

        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)

        return similarities[:top_k]

    def explain_relationship(
        self, source_text: str, target_text: str
    ) -> ReasoningResult:
        """
        Explain the relationship between two entities.

        Args:
            source_text: Source entity
            target_text: Target entity

        Returns:
            Reasoning result with explanation
        """
        source_node = self.graph.get_node_by_text(source_text)
        target_node = self.graph.get_node_by_text(target_text)

        if not source_node or not target_node:
            return ReasoningResult(
                answer=f"Entities not found in graph",
                confidence=0.0,
                evidence=[],
                reasoning_type="failed",
            )

        # Find paths
        paths = self.graph.find_paths(
            source_node.id, target_node.id, max_length=self.max_hops
        )

        if not paths:
            return ReasoningResult(
                answer=f"No direct relationship found between {source_text} and {target_text}",
                confidence=0.3,
                evidence=[],
                reasoning_type="no_path",
            )

        # Use shortest path
        shortest_path = min(paths, key=len)

        # Build explanation
        explanation_parts = []
        evidence = []

        for i in range(len(shortest_path) - 1):
            current_id = shortest_path[i]
            next_id = shortest_path[i + 1]

            current_node = self.graph.get_node(current_id)
            next_node = self.graph.get_node(next_id)

            # Find edge
            edge = next(
                (
                    e
                    for e in self.graph.outgoing.get(current_id, [])
                    if e.target_id == next_id
                ),
                None,
            )

            if edge and current_node and next_node:
                explanation_parts.append(
                    f"{current_node.text} {edge.relation.replace('_', ' ')} {next_node.text}"
                )
                evidence.append(
                    f"{current_node.text} --[{edge.relation}]--> {next_node.text}"
                )

        explanation = ". ".join(explanation_parts)

        return ReasoningResult(
            answer=explanation,
            confidence=0.8,
            evidence=evidence,
            reasoning_type="path_explanation",
        )

    def multi_hop_query(
        self, start_entity: str, relation_chain: List[str]
    ) -> List[GraphNode]:
        """
        Perform multi-hop query following a chain of relations.

        Example: "Python" -> ["created_by", "works_at"]
                 finds who created Python and where they work

        Args:
            start_entity: Starting entity
            relation_chain: List of relations to follow

        Returns:
            List of entities at end of chain
        """
        start_node = self.graph.get_node_by_text(start_entity)
        if not start_node:
            return []

        current_nodes = [start_node]

        # Follow relation chain
        for relation in relation_chain:
            next_nodes = []

            for node in current_nodes:
                # Find edges with this relation
                for edge in self.graph.outgoing.get(node.id, []):
                    if edge.relation == relation:
                        target_node = self.graph.get_node(edge.target_id)
                        if target_node:
                            next_nodes.append(target_node)

            current_nodes = next_nodes

            if not current_nodes:
                break

        return current_nodes

    def get_entity_context(
        self, entity_text: str, max_depth: int = 2
    ) -> Dict[str, Any]:
        """
        Get comprehensive context about an entity.

        Args:
            entity_text: Entity to get context for
            max_depth: Maximum depth for context gathering

        Returns:
            Context dictionary
        """
        entity_node = self.graph.get_node_by_text(entity_text)
        if not entity_node:
            return {}

        context = {
            "entity": entity_text,
            "type": entity_node.type,
            "properties": entity_node.properties,
            "direct_relationships": {},
            "related_entities": [],
            "inferred_facts": [],
        }

        # Get direct relationships
        for edge in self.graph.outgoing.get(entity_node.id, []):
            target = self.graph.get_node(edge.target_id)
            if target:
                relation = edge.relation
                if relation not in context["direct_relationships"]:
                    context["direct_relationships"][relation] = []
                context["direct_relationships"][relation].append(target.text)

        # Get related entities (multi-hop)
        related_nodes = self.graph.get_related_nodes(entity_node.id, max_hops=max_depth)
        context["related_entities"] = [
            {"text": n.text, "type": n.type} for n in related_nodes[:10]
        ]

        # Infer facts
        if entity_node.type == EntityType.TECHNOLOGY.value:
            # Infer who uses/created this technology
            creators = []
            for edge in self.graph.incoming.get(entity_node.id, []):
                if edge.relation in ["created_by", "developed_by"]:
                    source = self.graph.get_node(edge.source_id)
                    if source:
                        creators.append(source.text)

            if creators:
                context["inferred_facts"].append(
                    f"Created/developed by: {', '.join(creators)}"
                )

        return context

    def _parse_question(self, question: str) -> Tuple[List[str], str]:
        """Parse question to extract entities and intent"""
        question_lower = question.lower()

        # Extract entities (simple approach - match against known entities)
        entities = []
        for node in self.graph.nodes.values():
            if node.text.lower() in question_lower:
                entities.append(node.text)

        # Determine intent
        intent = "generic"
        if question_lower.startswith("what is") or "what is" in question_lower:
            intent = "what_is"
        elif question_lower.startswith("where") or "where is" in question_lower:
            intent = "where"
        elif (
            question_lower.startswith("who")
            or "who is" in question_lower
            or "who created" in question_lower
        ):
            intent = "who"
        elif "relationship" in question_lower or "related" in question_lower:
            intent = "relationship"

        return entities, intent

    def _answer_what_is(self, entities: List[str]) -> ReasoningResult:
        """Answer 'what is' questions"""
        if not entities:
            return ReasoningResult("Unknown", 0.0, [], "failed")

        entity_text = entities[0]
        entity_node = self.graph.get_node_by_text(entity_text)

        if not entity_node:
            return ReasoningResult("Entity not found", 0.0, [], "failed")

        # Build answer from context
        answer_parts = [f"{entity_text} is a {entity_node.type}"]

        # Add relationships
        for edge in self.graph.outgoing.get(entity_node.id, []):
            if edge.relation == "is_a":
                target = self.graph.get_node(edge.target_id)
                if target:
                    answer_parts.append(f"specifically a {target.text}")

        answer = ". ".join(answer_parts)

        return ReasoningResult(
            answer=answer,
            confidence=0.7,
            evidence=[f"Type: {entity_node.type}"],
            reasoning_type="definition",
        )

    def _answer_where(self, entities: List[str]) -> ReasoningResult:
        """Answer 'where' questions"""
        if not entities:
            return ReasoningResult("Unknown location", 0.0, [], "failed")

        entity_text = entities[0]
        entity_node = self.graph.get_node_by_text(entity_text)

        if not entity_node:
            return ReasoningResult("Entity not found", 0.0, [], "failed")

        # Look for location relationships
        for edge in self.graph.outgoing.get(entity_node.id, []):
            if edge.relation == "located_in":
                target = self.graph.get_node(edge.target_id)
                if target:
                    return ReasoningResult(
                        answer=f"{entity_text} is located in {target.text}",
                        confidence=0.8,
                        evidence=[f"located_in: {target.text}"],
                        reasoning_type="location",
                    )

        return ReasoningResult(
            answer=f"Location of {entity_text} not found in graph",
            confidence=0.2,
            evidence=[],
            reasoning_type="location_unknown",
        )

    def _answer_who(self, entities: List[str]) -> ReasoningResult:
        """Answer 'who' questions"""
        if not entities:
            return ReasoningResult("Unknown person", 0.0, [], "failed")

        entity_text = entities[0]
        entity_node = self.graph.get_node_by_text(entity_text)

        if not entity_node:
            return ReasoningResult("Entity not found", 0.0, [], "failed")

        # Look for person-related relationships
        for edge in self.graph.incoming.get(entity_node.id, []):
            if edge.relation in ["created_by", "developed_by"]:
                source = self.graph.get_node(edge.source_id)
                if source:
                    return ReasoningResult(
                        answer=f"{entity_text} was created by {source.text}",
                        confidence=0.8,
                        evidence=[f"{edge.relation}: {source.text}"],
                        reasoning_type="creator",
                    )

        return ReasoningResult(
            answer=f"Creator of {entity_text} not found in graph",
            confidence=0.2,
            evidence=[],
            reasoning_type="creator_unknown",
        )

    def _answer_relationship(self, entities: List[str]) -> ReasoningResult:
        """Answer relationship questions"""
        if len(entities) < 2:
            return ReasoningResult(
                "Need two entities for relationship", 0.0, [], "failed"
            )

        return self.explain_relationship(entities[0], entities[1])

    def _answer_generic(self, question: str, entities: List[str]) -> ReasoningResult:
        """Generic answer approach"""
        if not entities:
            return ReasoningResult("Unable to answer", 0.0, [], "failed")

        # Get context about first entity
        context = self.get_entity_context(entities[0])

        # Build answer from context
        answer = f"{entities[0]} is a {context.get('type', 'entity')}"

        if context.get("direct_relationships"):
            relations = []
            for rel, targets in context["direct_relationships"].items():
                relations.append(f"{rel.replace('_', ' ')}: {', '.join(targets[:2])}")
            answer += ". " + ". ".join(relations[:3])

        return ReasoningResult(
            answer=answer,
            confidence=0.5,
            evidence=list(context.get("inferred_facts", [])[:3]),
            reasoning_type="context_based",
        )

    def _extract_relations_from_path(self, path: List[str]) -> List[Tuple[str, float]]:
        """Extract and infer relations from a path"""
        relations = []

        for i in range(len(path) - 1):
            current_id = path[i]
            next_id = path[i + 1]

            # Find edge
            edge = next(
                (
                    e
                    for e in self.graph.outgoing.get(current_id, [])
                    if e.target_id == next_id
                ),
                None,
            )

            if edge:
                relations.append((edge.relation, edge.confidence))

        return relations


def create_graph_reasoner(
    graph: KnowledgeGraph, config: Optional[Dict[str, Any]] = None
) -> GraphReasoner:
    """
    Factory function to create graph reasoner.

    Args:
        graph: Knowledge graph
        config: Optional configuration

    Returns:
        GraphReasoner instance
    """
    return GraphReasoner(graph, config)
