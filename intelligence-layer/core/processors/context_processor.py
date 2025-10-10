"""
Context processing and assembly from multiple sources
"""

import re
from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class ProcessedContext:
    """Container for processed context"""

    text: str
    sources: List[Dict[str, Any]]
    entities: List[str]
    metadata: Dict[str, Any]


class ContextProcessor:
    """
    Processes and assembles context from multiple sources including
    RAG results, conversation history, and user context.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize context processor.

        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.max_context_length = config.get("tokens", {}).get(
            "max_context_length", 4000
        )

        print("✅ Context Processor initialized")

    async def build_context(
        self,
        query: str,
        retrieved_docs: List[Any],
        conversation_history: List[Dict[str, Any]],
        entities: List[Dict[str, Any]],
    ) -> ProcessedContext:
        """
        Build comprehensive context from all sources.

        Args:
            query: User query
            retrieved_docs: Retrieved documents from RAG
            conversation_history: Previous conversation turns
            entities: Extracted entities

        Returns:
            ProcessedContext object
        """
        context_parts = []
        sources = []

        # Add conversation history (recent turns)
        if conversation_history:
            history_text = self._format_conversation_history(
                conversation_history[-3:]  # Last 3 turns
            )
            if history_text:
                context_parts.append(f"## Conversation History\n{history_text}")

        # Add entity context if relevant
        if entities:
            entity_text = self._format_entities(entities)
            if entity_text:
                context_parts.append(f"## Key Entities\n{entity_text}")

        # Add retrieved documents
        if retrieved_docs:
            docs_text, doc_sources = self._format_retrieved_docs(retrieved_docs)
            if docs_text:
                context_parts.append(f"## Relevant Information\n{docs_text}")
                sources.extend(doc_sources)

        # Combine all parts
        full_context = "\n\n".join(context_parts)

        # Ensure context isn't too long
        if len(full_context) > self.max_context_length:
            full_context = full_context[: self.max_context_length] + "..."

        return ProcessedContext(
            text=full_context,
            sources=sources,
            entities=[e.get("text", "") for e in entities] if entities else [],
            metadata={
                "num_docs": len(retrieved_docs),
                "num_history_turns": len(conversation_history),
                "context_length": len(full_context),
                "has_entities": len(entities) > 0,
            },
        )

    def _format_conversation_history(self, history: List[Dict[str, Any]]) -> str:
        """Format conversation history for context"""
        formatted = []
        for turn in history:
            role = turn.get("role", "user")
            content = turn.get("content", "")
            formatted.append(f"{role.capitalize()}: {content}")

        return "\n".join(formatted)

    def _format_entities(self, entities: List[Dict[str, Any]]) -> str:
        """Format extracted entities"""
        if not entities:
            return ""

        # Group by entity type
        grouped = {}
        for entity in entities:
            ent_type = entity.get("type", "UNKNOWN")
            ent_text = entity.get("text", "")

            if ent_type not in grouped:
                grouped[ent_type] = []
            grouped[ent_type].append(ent_text)

        # Format as bullet points
        formatted = []
        for ent_type, texts in grouped.items():
            unique_texts = list(set(texts))
            formatted.append(f"- {ent_type}: {', '.join(unique_texts)}")

        return "\n".join(formatted)

    def _format_retrieved_docs(self, docs: List[Any]) -> tuple:
        """
        Format retrieved documents with source attribution.

        Returns:
            Tuple of (formatted_text, sources_list)
        """
        formatted = []
        sources = []

        for i, doc in enumerate(docs, 1):
            # Handle different doc formats
            if hasattr(doc, "content"):
                content = doc.content
                score = doc.score if hasattr(doc, "score") else 0.0
                metadata = doc.metadata if hasattr(doc, "metadata") else {}
            elif isinstance(doc, dict):
                content = doc.get("content", str(doc))
                score = doc.get("score", 0.0)
                metadata = doc.get("metadata", {})
            else:
                content = str(doc)
                score = 0.0
                metadata = {}

            # Clean content
            content = self._clean_text(content)

            # Add to formatted list
            formatted.append(f"[Source {i}] {content}")

            # Track source
            sources.append(
                {
                    "index": i,
                    "content": content[:200] + "..." if len(content) > 200 else content,
                    "score": float(score),
                    "metadata": metadata,
                }
            )

        return "\n\n".join(formatted), sources

    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove excessive whitespace
        text = re.sub(r"\s+", " ", text)
        # Remove special characters that might cause issues
        text = re.sub(r"[^\w\s.,!?;:()\-\'\"]", "", text)
        return text.strip()

    def merge_contexts(
        self, contexts: List[str], priorities: List[float] = None
    ) -> str:
        """
        Merge multiple context strings with optional priorities.

        Args:
            contexts: List of context strings
            priorities: Optional priority weights for each context

        Returns:
            Merged context string
        """
        if not contexts:
            return ""

        if priorities is None:
            priorities = [1.0] * len(contexts)

        # Sort by priority
        sorted_contexts = sorted(
            zip(contexts, priorities), key=lambda x: x[1], reverse=True
        )

        return "\n\n".join(ctx for ctx, _ in sorted_contexts)

    def extract_key_information(self, context: str, max_points: int = 5) -> List[str]:
        """
        Extract key information points from context.

        Args:
            context: Context text
            max_points: Maximum number of points to extract

        Returns:
            List of key information points
        """
        # Split into sentences
        sentences = re.split(r"[.!?]+", context)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]

        # Simple scoring based on length and keywords
        scored = []
        for sentence in sentences:
            score = len(sentence.split())  # Longer sentences might be more informative

            # Boost for certain keywords
            if any(
                word in sentence.lower()
                for word in ["important", "key", "critical", "main"]
            ):
                score *= 1.5

            scored.append((sentence, score))

        # Sort and select top points
        scored.sort(key=lambda x: x[1], reverse=True)
        return [s for s, _ in scored[:max_points]]
