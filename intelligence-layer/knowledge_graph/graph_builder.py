"""
Knowledge Graph Builder

Builds and manages knowledge graphs from extracted entities and relationships.

Features:
- Graph construction from entities and relationships
- Node and edge management
- Graph querying
- Subgraph extraction
- Graph persistence (JSON export/import)

Author: Cappy Intelligence Layer
Version: 1.0
"""

import json
from typing import Dict, Any, List, Optional, Set, Tuple
from pathlib import Path
from dataclasses import dataclass, asdict
from collections import defaultdict
import logging

from .entity_extractor import Entity, Relationship, EntityType, RelationType

logger = logging.getLogger(__name__)


@dataclass
class GraphNode:
    """Node in knowledge graph"""
    id: str  # Unique identifier
    text: str  # Display text
    type: str  # Entity type
    properties: Dict[str, Any]  # Additional properties
    confidence: float = 1.0


@dataclass
class GraphEdge:
    """Edge in knowledge graph"""
    source_id: str  # Source node ID
    target_id: str  # Target node ID
    relation: str  # Relation type
    properties: Dict[str, Any]  # Additional properties
    confidence: float = 1.0


class KnowledgeGraph:
    """Knowledge graph structure"""

    def __init__(self):
        """Initialize empty knowledge graph"""
        self.nodes: Dict[str, GraphNode] = {}  # node_id -> GraphNode
        self.edges: List[GraphEdge] = []  # List of edges
        self.node_text_to_id: Dict[str, str] = {}  # text -> node_id mapping

        # Adjacency lists for efficient querying
        self.outgoing: Dict[str, List[GraphEdge]] = defaultdict(list)
        self.incoming: Dict[str, List[GraphEdge]] = defaultdict(list)

    def add_node(
        self,
        text: str,
        entity_type: str,
        properties: Optional[Dict[str, Any]] = None,
        confidence: float = 1.0
    ) -> str:
        """
        Add node to graph.

        Args:
            text: Node text
            entity_type: Entity type
            properties: Additional properties
            confidence: Confidence score

        Returns:
            Node ID
        """
        # Check if node already exists
        text_lower = text.lower()
        if text_lower in self.node_text_to_id:
            return self.node_text_to_id[text_lower]

        # Create new node
        node_id = f"node_{len(self.nodes)}"
        node = GraphNode(
            id=node_id,
            text=text,
            type=entity_type,
            properties=properties or {},
            confidence=confidence
        )

        self.nodes[node_id] = node
        self.node_text_to_id[text_lower] = node_id

        return node_id

    def add_edge(
        self,
        source_text: str,
        target_text: str,
        relation: str,
        properties: Optional[Dict[str, Any]] = None,
        confidence: float = 1.0
    ):
        """
        Add edge to graph.

        Args:
            source_text: Source node text
            target_text: Target node text
            relation: Relation type
            properties: Additional properties
            confidence: Confidence score
        """
        # Get or create nodes
        source_id = self.node_text_to_id.get(source_text.lower())
        target_id = self.node_text_to_id.get(target_text.lower())

        if not source_id or not target_id:
            logger.warning(f"Cannot add edge: nodes not found ({source_text} -> {target_text})")
            return

        # Create edge
        edge = GraphEdge(
            source_id=source_id,
            target_id=target_id,
            relation=relation,
            properties=properties or {},
            confidence=confidence
        )

        self.edges.append(edge)
        self.outgoing[source_id].append(edge)
        self.incoming[target_id].append(edge)

    def get_node(self, node_id: str) -> Optional[GraphNode]:
        """Get node by ID"""
        return self.nodes.get(node_id)

    def get_node_by_text(self, text: str) -> Optional[GraphNode]:
        """Get node by text"""
        node_id = self.node_text_to_id.get(text.lower())
        return self.nodes.get(node_id) if node_id else None

    def get_neighbors(self, node_id: str, direction: str = 'outgoing') -> List[GraphNode]:
        """
        Get neighboring nodes.

        Args:
            node_id: Node ID
            direction: 'outgoing', 'incoming', or 'both'

        Returns:
            List of neighbor nodes
        """
        neighbors = []

        if direction in ['outgoing', 'both']:
            for edge in self.outgoing.get(node_id, []):
                neighbor = self.nodes.get(edge.target_id)
                if neighbor:
                    neighbors.append(neighbor)

        if direction in ['incoming', 'both']:
            for edge in self.incoming.get(node_id, []):
                neighbor = self.nodes.get(edge.source_id)
                if neighbor:
                    neighbors.append(neighbor)

        return neighbors

    def get_related_nodes(
        self,
        node_id: str,
        relation: Optional[str] = None,
        max_hops: int = 1
    ) -> List[GraphNode]:
        """
        Get nodes related to a given node.

        Args:
            node_id: Starting node ID
            relation: Filter by relation type
            max_hops: Maximum number of hops

        Returns:
            List of related nodes
        """
        if max_hops == 0:
            return []

        visited = {node_id}
        current_level = {node_id}
        related = []

        for hop in range(max_hops):
            next_level = set()

            for current_id in current_level:
                # Get outgoing edges
                for edge in self.outgoing.get(current_id, []):
                    if relation and edge.relation != relation:
                        continue

                    if edge.target_id not in visited:
                        visited.add(edge.target_id)
                        next_level.add(edge.target_id)
                        node = self.nodes.get(edge.target_id)
                        if node:
                            related.append(node)

                # Get incoming edges
                for edge in self.incoming.get(current_id, []):
                    if relation and edge.relation != relation:
                        continue

                    if edge.source_id not in visited:
                        visited.add(edge.source_id)
                        next_level.add(edge.source_id)
                        node = self.nodes.get(edge.source_id)
                        if node:
                            related.append(node)

            current_level = next_level

        return related

    def find_paths(
        self,
        source_id: str,
        target_id: str,
        max_length: int = 3
    ) -> List[List[str]]:
        """
        Find paths between two nodes.

        Args:
            source_id: Source node ID
            target_id: Target node ID
            max_length: Maximum path length

        Returns:
            List of paths (each path is list of node IDs)
        """
        paths = []

        def dfs(current: str, target: str, path: List[str], visited: Set[str]):
            if len(path) > max_length:
                return

            if current == target:
                paths.append(path[:])
                return

            for edge in self.outgoing.get(current, []):
                if edge.target_id not in visited:
                    visited.add(edge.target_id)
                    path.append(edge.target_id)
                    dfs(edge.target_id, target, path, visited)
                    path.pop()
                    visited.remove(edge.target_id)

        dfs(source_id, target_id, [source_id], {source_id})

        return paths

    def to_dict(self) -> Dict[str, Any]:
        """Export graph to dictionary"""
        return {
            'nodes': [asdict(node) for node in self.nodes.values()],
            'edges': [asdict(edge) for edge in self.edges]
        }

    def from_dict(self, data: Dict[str, Any]):
        """Import graph from dictionary"""
        self.nodes.clear()
        self.edges.clear()
        self.node_text_to_id.clear()
        self.outgoing.clear()
        self.incoming.clear()

        # Load nodes
        for node_data in data.get('nodes', []):
            node = GraphNode(**node_data)
            self.nodes[node.id] = node
            self.node_text_to_id[node.text.lower()] = node.id

        # Load edges
        for edge_data in data.get('edges', []):
            edge = GraphEdge(**edge_data)
            self.edges.append(edge)
            self.outgoing[edge.source_id].append(edge)
            self.incoming[edge.target_id].append(edge)

    def get_stats(self) -> Dict[str, Any]:
        """Get graph statistics"""
        return {
            'num_nodes': len(self.nodes),
            'num_edges': len(self.edges),
            'node_types': self._count_by_type(),
            'avg_degree': self._average_degree()
        }

    def _count_by_type(self) -> Dict[str, int]:
        """Count nodes by type"""
        counts = defaultdict(int)
        for node in self.nodes.values():
            counts[node.type] += 1
        return dict(counts)

    def _average_degree(self) -> float:
        """Calculate average node degree"""
        if not self.nodes:
            return 0.0

        total_degree = sum(
            len(self.outgoing.get(node_id, [])) + len(self.incoming.get(node_id, []))
            for node_id in self.nodes
        )

        return total_degree / len(self.nodes)


class GraphBuilder:
    """Builds knowledge graphs from extracted entities and relationships"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize graph builder.

        Args:
            config: Optional configuration
        """
        self.config = config or {}
        self.graph = KnowledgeGraph()

        logger.info("GraphBuilder initialized")

    def build_from_entities_and_relations(
        self,
        entities: List[Entity],
        relationships: List[Relationship]
    ) -> KnowledgeGraph:
        """
        Build knowledge graph from entities and relationships.

        Args:
            entities: List of extracted entities
            relationships: List of extracted relationships

        Returns:
            Knowledge graph
        """
        # Add entities as nodes
        for entity in entities:
            self.graph.add_node(
                text=entity.text,
                entity_type=entity.type.value,
                properties={
                    'canonical_form': entity.canonical_form,
                    'metadata': entity.metadata
                },
                confidence=entity.confidence
            )

        # Add relationships as edges
        for rel in relationships:
            self.graph.add_edge(
                source_text=rel.source,
                target_text=rel.target,
                relation=rel.relation.value,
                properties={
                    'context': rel.context,
                    'metadata': rel.metadata
                },
                confidence=rel.confidence
            )

        logger.info(
            f"Built graph with {len(self.graph.nodes)} nodes "
            f"and {len(self.graph.edges)} edges"
        )

        return self.graph

    def build_from_text(
        self,
        text: str,
        entity_extractor
    ) -> KnowledgeGraph:
        """
        Build knowledge graph from text.

        Args:
            text: Input text
            entity_extractor: EntityExtractor instance

        Returns:
            Knowledge graph
        """
        # Extract entities and relationships
        entities = entity_extractor.extract_entities(text)
        relationships = entity_extractor.extract_relationships(text, entities)

        # Build graph
        return self.build_from_entities_and_relations(entities, relationships)

    def merge_graphs(self, other_graph: KnowledgeGraph):
        """
        Merge another graph into this one.

        Args:
            other_graph: Graph to merge
        """
        # Add nodes
        for node in other_graph.nodes.values():
            if node.text.lower() not in self.graph.node_text_to_id:
                self.graph.nodes[node.id] = node
                self.graph.node_text_to_id[node.text.lower()] = node.id

        # Add edges
        for edge in other_graph.edges:
            # Check if edge already exists
            exists = any(
                e.source_id == edge.source_id and
                e.target_id == edge.target_id and
                e.relation == edge.relation
                for e in self.graph.edges
            )

            if not exists:
                self.graph.edges.append(edge)
                self.graph.outgoing[edge.source_id].append(edge)
                self.graph.incoming[edge.target_id].append(edge)

    def save_graph(self, file_path: str):
        """
        Save graph to file.

        Args:
            file_path: Path to save file
        """
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, 'w') as f:
            json.dump(self.graph.to_dict(), f, indent=2)

        logger.info(f"Graph saved to {file_path}")

    def load_graph(self, file_path: str):
        """
        Load graph from file.

        Args:
            file_path: Path to load from
        """
        with open(file_path, 'r') as f:
            data = json.load(f)

        self.graph.from_dict(data)

        logger.info(f"Graph loaded from {file_path}")

    def query_graph(
        self,
        query_text: str,
        max_results: int = 10
    ) -> List[GraphNode]:
        """
        Query graph for relevant nodes.

        Args:
            query_text: Query text
            max_results: Maximum results to return

        Returns:
            List of matching nodes
        """
        query_lower = query_text.lower()

        # Simple text matching
        matches = []

        for node in self.graph.nodes.values():
            if query_lower in node.text.lower():
                matches.append(node)

        # Sort by confidence
        matches.sort(key=lambda n: n.confidence, reverse=True)

        return matches[:max_results]

    def get_subgraph(
        self,
        center_node_id: str,
        max_hops: int = 2
    ) -> KnowledgeGraph:
        """
        Extract subgraph around a node.

        Args:
            center_node_id: Center node ID
            max_hops: Maximum hops from center

        Returns:
            Subgraph
        """
        subgraph = KnowledgeGraph()

        # Get all nodes within max_hops
        visited = set()
        current_level = {center_node_id}

        for _ in range(max_hops + 1):
            next_level = set()

            for node_id in current_level:
                if node_id not in visited:
                    visited.add(node_id)

                    # Add node to subgraph
                    node = self.graph.nodes.get(node_id)
                    if node:
                        subgraph.nodes[node_id] = node
                        subgraph.node_text_to_id[node.text.lower()] = node_id

                    # Get neighbors
                    for edge in self.graph.outgoing.get(node_id, []):
                        next_level.add(edge.target_id)

                    for edge in self.graph.incoming.get(node_id, []):
                        next_level.add(edge.source_id)

            current_level = next_level

        # Add edges between visited nodes
        for edge in self.graph.edges:
            if edge.source_id in visited and edge.target_id in visited:
                subgraph.edges.append(edge)
                subgraph.outgoing[edge.source_id].append(edge)
                subgraph.incoming[edge.target_id].append(edge)

        return subgraph


def create_graph_builder(config: Optional[Dict[str, Any]] = None) -> GraphBuilder:
    """
    Factory function to create graph builder.

    Args:
        config: Optional configuration

    Returns:
        GraphBuilder instance
    """
    return GraphBuilder(config)
