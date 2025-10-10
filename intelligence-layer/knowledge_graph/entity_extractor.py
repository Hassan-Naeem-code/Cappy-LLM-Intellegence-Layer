"""
Entity and Relationship Extraction

Extracts entities and their relationships from text for knowledge graph construction.

Features:
- Named Entity Recognition (NER)
- Relationship extraction
- Entity linking
- Confidence scoring
- Multiple extraction strategies

Author: Cappy Intelligence Layer
Version: 1.0
"""

import logging
import re
from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple

logger = logging.getLogger(__name__)


class EntityType(Enum):
    """Types of entities"""

    PERSON = "person"
    ORGANIZATION = "organization"
    LOCATION = "location"
    DATE = "date"
    CONCEPT = "concept"
    TECHNOLOGY = "technology"
    PRODUCT = "product"
    EVENT = "event"
    UNKNOWN = "unknown"


class RelationType(Enum):
    """Types of relationships"""

    IS_A = "is_a"  # Type/subclass relationship
    PART_OF = "part_of"  # Component relationship
    LOCATED_IN = "located_in"  # Location relationship
    WORKS_AT = "works_at"  # Employment relationship
    CREATED_BY = "created_by"  # Authorship relationship
    RELATED_TO = "related_to"  # General relationship
    USES = "uses"  # Usage relationship
    DEPENDS_ON = "depends_on"  # Dependency relationship
    SIMILAR_TO = "similar_to"  # Similarity relationship


@dataclass
class Entity:
    """Extracted entity"""

    text: str  # Entity text as it appears
    type: EntityType  # Entity type
    confidence: float  # Extraction confidence (0-1)
    start_idx: int  # Start position in text
    end_idx: int  # End position in text
    canonical_form: Optional[str] = None  # Normalized form
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class Relationship:
    """Extracted relationship between entities"""

    source: str  # Source entity text
    relation: RelationType  # Relationship type
    target: str  # Target entity text
    confidence: float  # Extraction confidence (0-1)
    context: Optional[str] = None  # Surrounding context
    metadata: Optional[Dict[str, Any]] = None


class EntityExtractor:
    """Extract entities and relationships from text"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize entity extractor.

        Args:
            config: Optional configuration
        """
        self.config = config or {}

        # Entity patterns (simple rule-based for now)
        self._entity_patterns = self._build_entity_patterns()

        # Relationship patterns
        self._relation_patterns = self._build_relation_patterns()

        # Known entities cache
        self._entity_cache = {}

        logger.info("EntityExtractor initialized")

    def extract_entities(self, text: str) -> List[Entity]:
        """
        Extract entities from text.

        Args:
            text: Input text

        Returns:
            List of extracted entities
        """
        entities = []

        # Strategy 1: Pattern-based extraction
        pattern_entities = self._extract_by_patterns(text)
        entities.extend(pattern_entities)

        # Strategy 2: Capitalization-based extraction (proper nouns)
        cap_entities = self._extract_by_capitalization(text)
        entities.extend(cap_entities)

        # Strategy 3: Context-based extraction (technical terms)
        context_entities = self._extract_by_context(text)
        entities.extend(context_entities)

        # Deduplicate and merge overlapping entities
        entities = self._deduplicate_entities(entities)

        # Normalize and score
        for entity in entities:
            entity.canonical_form = self._normalize_entity(entity.text)

        logger.info(f"Extracted {len(entities)} entities")

        return entities

    def extract_relationships(
        self, text: str, entities: Optional[List[Entity]] = None
    ) -> List[Relationship]:
        """
        Extract relationships between entities.

        Args:
            text: Input text
            entities: Pre-extracted entities (will extract if None)

        Returns:
            List of extracted relationships
        """
        if entities is None:
            entities = self.extract_entities(text)

        relationships = []

        # Create entity lookup
        entity_texts = {e.text.lower(): e for e in entities}

        # Strategy 1: Pattern-based relationship extraction
        pattern_rels = self._extract_relations_by_patterns(text, entity_texts)
        relationships.extend(pattern_rels)

        # Strategy 2: Co-occurrence based relationships
        cooccur_rels = self._extract_relations_by_cooccurrence(text, entities)
        relationships.extend(cooccur_rels)

        # Strategy 3: Syntactic pattern relationships
        syntactic_rels = self._extract_relations_by_syntax(text, entities)
        relationships.extend(syntactic_rels)

        # Deduplicate
        relationships = self._deduplicate_relationships(relationships)

        logger.info(f"Extracted {len(relationships)} relationships")

        return relationships

    def extract_knowledge_triples(self, text: str) -> List[Tuple[str, str, str]]:
        """
        Extract knowledge as (subject, predicate, object) triples.

        Args:
            text: Input text

        Returns:
            List of (subject, relation, object) tuples
        """
        entities = self.extract_entities(text)
        relationships = self.extract_relationships(text, entities)

        triples = [
            (rel.source, rel.relation.value, rel.target) for rel in relationships
        ]

        return triples

    def _extract_by_patterns(self, text: str) -> List[Entity]:
        """Extract entities using regex patterns"""
        entities = []

        for entity_type, patterns in self._entity_patterns.items():
            for pattern in patterns:
                for match in re.finditer(pattern, text, re.IGNORECASE):
                    entity = Entity(
                        text=match.group(0),
                        type=entity_type,
                        confidence=0.8,  # Pattern-based are fairly confident
                        start_idx=match.start(),
                        end_idx=match.end(),
                    )
                    entities.append(entity)

        return entities

    def _extract_by_capitalization(self, text: str) -> List[Entity]:
        """Extract entities based on capitalization (proper nouns)"""
        entities = []

        # Find sequences of capitalized words
        pattern = r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b"

        for match in re.finditer(pattern, text):
            entity_text = match.group(0)

            # Skip common words that are often capitalized
            if entity_text.lower() in {"the", "a", "an", "this", "that", "i"}:
                continue

            # Determine type based on context
            entity_type = self._classify_entity_type(entity_text, text)

            entity = Entity(
                text=entity_text,
                type=entity_type,
                confidence=0.6,  # Lower confidence for capitalization-based
                start_idx=match.start(),
                end_idx=match.end(),
            )
            entities.append(entity)

        return entities

    def _extract_by_context(self, text: str) -> List[Entity]:
        """Extract entities based on context (technical terms, concepts)"""
        entities = []

        # Technical terms patterns
        tech_patterns = [
            r"\b(?:AI|ML|DL|NLP|LLM|RAG|API|HTTP|REST|GraphQL)\b",
            r"\b(?:machine learning|deep learning|neural network|transformer)\b",
            r"\b(?:Python|JavaScript|Java|C\+\+|Rust)\b",
        ]

        for pattern in tech_patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                entity = Entity(
                    text=match.group(0),
                    type=EntityType.TECHNOLOGY,
                    confidence=0.9,
                    start_idx=match.start(),
                    end_idx=match.end(),
                )
                entities.append(entity)

        return entities

    def _extract_relations_by_patterns(
        self, text: str, entity_texts: Dict[str, Entity]
    ) -> List[Relationship]:
        """Extract relationships using patterns"""
        relationships = []

        for relation_type, patterns in self._relation_patterns.items():
            for pattern in patterns:
                for match in re.finditer(pattern, text, re.IGNORECASE):
                    groups = match.groups()
                    if len(groups) >= 2:
                        source = groups[0].strip()
                        target = groups[-1].strip()

                        # Check if source and target are recognized entities
                        if (
                            source.lower() in entity_texts
                            or target.lower() in entity_texts
                        ):
                            rel = Relationship(
                                source=source,
                                relation=relation_type,
                                target=target,
                                confidence=0.7,
                                context=match.group(0),
                            )
                            relationships.append(rel)

        return relationships

    def _extract_relations_by_cooccurrence(
        self, text: str, entities: List[Entity]
    ) -> List[Relationship]:
        """Extract relationships based on entity co-occurrence"""
        relationships = []

        # Find entities that appear close together
        window_size = 100  # characters

        for i, entity1 in enumerate(entities):
            for entity2 in entities[i + 1 :]:
                # Check if entities are within window
                distance = abs(entity1.start_idx - entity2.start_idx)

                if distance < window_size:
                    # Create generic relationship
                    rel = Relationship(
                        source=entity1.text,
                        relation=RelationType.RELATED_TO,
                        target=entity2.text,
                        confidence=0.4,  # Low confidence for co-occurrence
                        context=text[
                            max(0, entity1.start_idx - 20) : min(
                                len(text), entity2.end_idx + 20
                            )
                        ],
                    )
                    relationships.append(rel)

        return relationships

    def _extract_relations_by_syntax(
        self, text: str, entities: List[Entity]
    ) -> List[Relationship]:
        """Extract relationships using simple syntactic patterns"""
        relationships = []

        # Simple patterns: "X is a Y", "X uses Y", etc.
        syntactic_patterns = [
            (r"(\w+(?:\s+\w+)*)\s+is\s+a\s+(\w+(?:\s+\w+)*)", RelationType.IS_A),
            (r"(\w+(?:\s+\w+)*)\s+uses?\s+(\w+(?:\s+\w+)*)", RelationType.USES),
            (
                r"(\w+(?:\s+\w+)*)\s+created?\s+(?:by\s+)?(\w+(?:\s+\w+)*)",
                RelationType.CREATED_BY,
            ),
        ]

        entity_texts = {e.text.lower() for e in entities}

        for pattern, rel_type in syntactic_patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                source = match.group(1).strip()
                target = match.group(2).strip()

                # Check if at least one is a recognized entity
                if source.lower() in entity_texts or target.lower() in entity_texts:
                    rel = Relationship(
                        source=source,
                        relation=rel_type,
                        target=target,
                        confidence=0.6,
                        context=match.group(0),
                    )
                    relationships.append(rel)

        return relationships

    def _deduplicate_entities(self, entities: List[Entity]) -> List[Entity]:
        """Remove duplicate and overlapping entities"""
        if not entities:
            return []

        # Sort by start position
        sorted_entities = sorted(entities, key=lambda e: (e.start_idx, -e.confidence))

        deduplicated = []
        used_spans = set()

        for entity in sorted_entities:
            span = (entity.start_idx, entity.end_idx)

            # Check for overlap
            overlaps = False
            for used_span in used_spans:
                if entity.start_idx < used_span[1] and entity.end_idx > used_span[0]:
                    overlaps = True
                    break

            if not overlaps:
                deduplicated.append(entity)
                used_spans.add(span)

        return deduplicated

    def _deduplicate_relationships(
        self, relationships: List[Relationship]
    ) -> List[Relationship]:
        """Remove duplicate relationships"""
        seen = set()
        deduplicated = []

        for rel in relationships:
            key = (rel.source.lower(), rel.relation.value, rel.target.lower())
            if key not in seen:
                seen.add(key)
                deduplicated.append(rel)

        return deduplicated

    def _normalize_entity(self, text: str) -> str:
        """Normalize entity text"""
        # Lowercase and remove extra whitespace
        normalized = " ".join(text.lower().split())
        return normalized

    def _classify_entity_type(self, entity_text: str, context: str) -> EntityType:
        """Classify entity type based on context"""
        text_lower = entity_text.lower()

        # Simple heuristics
        if any(
            word in text_lower
            for word in ["inc", "corp", "llc", "company", "organization"]
        ):
            return EntityType.ORGANIZATION

        if any(word in text_lower for word in ["city", "country", "state", "street"]):
            return EntityType.LOCATION

        if any(word in text_lower for word in ["mr", "mrs", "dr", "prof"]):
            return EntityType.PERSON

        # Check context
        context_lower = context.lower()
        before_entity = context_lower[: context_lower.find(text_lower)]

        if any(
            word in before_entity[-50:]
            for word in ["founded", "company", "corporation"]
        ):
            return EntityType.ORGANIZATION

        if any(word in before_entity[-50:] for word in ["person", "people", "named"]):
            return EntityType.PERSON

        return EntityType.CONCEPT

    def _build_entity_patterns(self) -> Dict[EntityType, List[str]]:
        """Build regex patterns for entity types"""
        return {
            EntityType.DATE: [
                r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
                r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b",
                r"\b\d{4}\b",  # Years
            ],
            EntityType.ORGANIZATION: [
                r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Inc|Corp|LLC|Ltd|Co)\b",
            ],
            EntityType.TECHNOLOGY: [
                r"\b(?:Python|JavaScript|Java|C\+\+|Rust|Go|TypeScript)\b",
                r"\b(?:AI|ML|DL|NLP|API|REST|GraphQL|SQL)\b",
            ],
        }

    def _build_relation_patterns(self) -> Dict[RelationType, List[str]]:
        """Build regex patterns for relationships"""
        return {
            RelationType.WORKS_AT: [
                r"(\w+(?:\s+\w+)*)\s+works?\s+at\s+(\w+(?:\s+\w+)*)",
                r"(\w+(?:\s+\w+)*)\s+employed\s+by\s+(\w+(?:\s+\w+)*)",
            ],
            RelationType.LOCATED_IN: [
                r"(\w+(?:\s+\w+)*)\s+(?:is\s+)?located\s+in\s+(\w+(?:\s+\w+)*)",
                r"(\w+(?:\s+\w+)*)\s+in\s+(\w+(?:\s+\w+)*)",
            ],
            RelationType.CREATED_BY: [
                r"(\w+(?:\s+\w+)*)\s+created\s+by\s+(\w+(?:\s+\w+)*)",
                r"(\w+(?:\s+\w+)*)\s+developed\s+by\s+(\w+(?:\s+\w+)*)",
            ],
        }


def create_entity_extractor(config: Optional[Dict[str, Any]] = None) -> EntityExtractor:
    """
    Factory function to create entity extractor.

    Args:
        config: Optional configuration

    Returns:
        EntityExtractor instance
    """
    return EntityExtractor(config)
