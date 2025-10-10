"""
Advanced Tokenization Module

This module provides sophisticated tokenization capabilities beyond
standard tokenizers, including semantic analysis, token optimization,
and context-aware processing.
"""

import logging
import re
from collections import Counter
from typing import Any, Dict, List, Tuple

import spacy
import tiktoken

logger = logging.getLogger(__name__)


class AdvancedTokenizer:
    """
    Advanced tokenizer that provides semantic analysis and optimization
    """

    def __init__(self):
        # Initialize tokenizers
        self.tiktoken_encoder = tiktoken.encoding_for_model("gpt-3.5-turbo")
        self.nlp = spacy.load("en_core_web_sm")

        # Token optimization patterns
        self.optimization_patterns = [
            (r"\s+", " "),  # Multiple spaces to single space
            (r"\n+", "\n"),  # Multiple newlines to single newline
            (r"[.]{2,}", "..."),  # Multiple dots to ellipsis
        ]

    async def analyze(self, text: str) -> Dict[str, Any]:
        """
        Comprehensive token analysis of input text

        Args:
            text: Input text to analyze

        Returns:
            Dictionary containing detailed token analysis
        """
        try:
            # Basic token counting
            tiktoken_count = len(self.tiktoken_encoder.encode(text))
            word_count = len(text.split())
            char_count = len(text)

            # Advanced NLP analysis
            doc = self.nlp(text)

            # Extract linguistic features
            entities = [(ent.text, ent.label_) for ent in doc.ents]
            pos_tags = [(token.text, token.pos_) for token in doc]
            dependencies = [(token.text, token.dep_, token.head.text) for token in doc]

            # Semantic analysis
            semantic_complexity = self._calculate_semantic_complexity(doc)
            readability_score = self._calculate_readability(text)

            # Token optimization suggestions
            optimized_text, optimization_savings = self._optimize_tokens(text)

            # Intent detection
            intent = self._detect_intent(doc)

            # Emotional tone analysis
            emotional_tone = self._analyze_emotional_tone(doc)

            return {
                "token_counts": {
                    "tiktoken": tiktoken_count,
                    "words": word_count,
                    "characters": char_count,
                },
                "linguistic_features": {
                    "entities": entities,
                    "pos_distribution": self._get_pos_distribution(pos_tags),
                    "dependency_types": list(set([dep[1] for dep in dependencies])),
                },
                "semantic_analysis": {
                    "complexity_score": semantic_complexity,
                    "readability_score": readability_score,
                    "abstract_concepts": self._extract_abstract_concepts(doc),
                    "key_topics": self._extract_key_topics(doc),
                },
                "optimization": {
                    "original_tokens": tiktoken_count,
                    "optimized_tokens": len(
                        self.tiktoken_encoder.encode(optimized_text)
                    ),
                    "token_savings": optimization_savings,
                    "optimized_text": (
                        optimized_text if optimization_savings > 0 else None
                    ),
                },
                "intent_analysis": {
                    "primary_intent": intent,
                    "confidence": self._calculate_intent_confidence(doc, intent),
                },
                "emotional_analysis": {
                    "tone": emotional_tone,
                    "sentiment_polarity": self._calculate_sentiment_polarity(doc),
                },
            }

        except Exception as e:
            logger.error(f"Error in token analysis: {e}")
            return {"error": str(e)}

    def _calculate_semantic_complexity(self, doc) -> float:
        """Calculate semantic complexity score (0-1)"""
        factors = {
            "avg_word_length": sum(len(token.text) for token in doc) / len(doc),
            "unique_words_ratio": len(set(token.lemma_ for token in doc)) / len(doc),
            "entity_density": len(doc.ents) / len(doc),
            "subordinate_clauses": sum(
                1 for token in doc if token.dep_ in ["ccomp", "xcomp", "advcl"]
            ),
        }

        # Normalize and combine factors
        complexity = (
            min(factors["avg_word_length"] / 7, 1) * 0.3
            + factors["unique_words_ratio"] * 0.3
            + min(factors["entity_density"] * 10, 1) * 0.2
            + min(factors["subordinate_clauses"] / len(doc) * 10, 1) * 0.2
        )

        return round(complexity, 3)

    def _calculate_readability(self, text: str) -> float:
        """Calculate readability score using simplified Flesch formula"""
        sentences = len(re.findall(r"[.!?]+", text))
        words = len(text.split())
        syllables = sum(self._count_syllables(word) for word in text.split())

        if sentences == 0 or words == 0:
            return 0

        # Simplified Flesch Reading Ease
        score = 206.835 - (1.015 * words / sentences) - (84.6 * syllables / words)
        return max(0, min(100, score)) / 100  # Normalize to 0-1

    def _count_syllables(self, word: str) -> int:
        """Count syllables in a word (simplified)"""
        word = word.lower()
        vowels = "aeiouy"
        count = 0
        prev_was_vowel = False

        for char in word:
            is_vowel = char in vowels
            if is_vowel and not prev_was_vowel:
                count += 1
            prev_was_vowel = is_vowel

        return max(1, count)

    def _optimize_tokens(self, text: str) -> Tuple[str, int]:
        """Optimize text to reduce token count"""
        original_tokens = len(self.tiktoken_encoder.encode(text))
        optimized_text = text

        # Apply optimization patterns
        for pattern, replacement in self.optimization_patterns:
            optimized_text = re.sub(pattern, replacement, optimized_text)

        # Remove redundant words and phrases
        optimized_text = self._remove_redundancy(optimized_text)

        optimized_tokens = len(self.tiktoken_encoder.encode(optimized_text))
        savings = original_tokens - optimized_tokens

        return optimized_text, savings

    def _remove_redundancy(self, text: str) -> str:
        """Remove redundant phrases and filler words"""
        # Common filler words and phrases
        fillers = [
            r"\b(um|uh|well|you know|like|actually|basically|literally)\b",
            r"\b(I mean|you see|in fact|to be honest)\b",
        ]

        optimized = text
        for filler in fillers:
            optimized = re.sub(filler, "", optimized, flags=re.IGNORECASE)

        # Clean up extra spaces
        optimized = re.sub(r"\s+", " ", optimized).strip()

        return optimized

    def _get_pos_distribution(self, pos_tags: List[Tuple[str, str]]) -> Dict[str, int]:
        """Get distribution of part-of-speech tags"""
        pos_counter = Counter([pos for _, pos in pos_tags])
        return dict(pos_counter.most_common(10))

    def _extract_abstract_concepts(self, doc) -> List[str]:
        """Extract abstract concepts from text"""
        abstract_concepts = []

        for token in doc:
            # Look for abstract nouns and concepts
            if (
                token.pos_ == "NOUN"
                and token.lemma_ not in ["person", "place", "thing", "time"]
                and not token.like_num
                and len(token.lemma_) > 4
            ):
                abstract_concepts.append(token.lemma_)

        return list(set(abstract_concepts))[:10]

    def _extract_key_topics(self, doc) -> List[str]:
        """Extract key topics using noun phrases and entities"""
        topics = []

        # Add named entities
        topics.extend([ent.text for ent in doc.ents])

        # Add noun phrases
        topics.extend(
            [chunk.text for chunk in doc.noun_chunks if len(chunk.text.split()) > 1]
        )

        # Filter and deduplicate
        topics = list(
            set([topic.lower().strip() for topic in topics if len(topic) > 3])
        )

        return topics[:10]

    def _detect_intent(self, doc) -> str:
        """Detect primary intent of the text"""
        intent_patterns = {
            "question": ["?", "what", "how", "why", "when", "where", "who"],
            "request": ["please", "can you", "could you", "would you", "help me"],
            "command": ["do", "make", "create", "generate", "write", "explain"],
            "information": [
                "tell me",
                "show me",
                "I want to know",
                "information about",
            ],
            "complaint": [
                "problem",
                "issue",
                "wrong",
                "error",
                "broken",
                "not working",
            ],
            "compliment": ["great", "awesome", "excellent", "amazing", "wonderful"],
        }

        text_lower = doc.text.lower()
        intent_scores = {}

        for intent, keywords in intent_patterns.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            intent_scores[intent] = score

        # Return the intent with highest score
        primary_intent = max(intent_scores, key=intent_scores.get)
        return primary_intent if intent_scores[primary_intent] > 0 else "general"

    def _calculate_intent_confidence(self, doc, intent: str) -> float:
        """Calculate confidence score for detected intent"""
        # Simple confidence based on keyword matches and sentence structure
        confidence = 0.5  # Base confidence

        # Boost confidence based on specific patterns
        if intent == "question" and "?" in doc.text:
            confidence += 0.3
        elif intent == "request" and any(
            word in doc.text.lower() for word in ["please", "can you"]
        ):
            confidence += 0.3
        elif intent == "command" and doc[0].pos_ == "VERB":
            confidence += 0.2

        return min(1.0, confidence)

    def _analyze_emotional_tone(self, doc) -> str:
        """Analyze emotional tone of the text"""
        positive_words = [
            "good",
            "great",
            "excellent",
            "amazing",
            "wonderful",
            "happy",
            "love",
        ]
        negative_words = [
            "bad",
            "terrible",
            "awful",
            "hate",
            "sad",
            "angry",
            "frustrated",
        ]
        neutral_words = ["okay", "fine", "normal", "standard", "regular"]

        text_lower = doc.text.lower()

        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        neutral_count = sum(1 for word in neutral_words if word in text_lower)

        if positive_count > negative_count and positive_count > neutral_count:
            return "positive"
        elif negative_count > positive_count and negative_count > neutral_count:
            return "negative"
        else:
            return "neutral"

    def _calculate_sentiment_polarity(self, doc) -> float:
        """Calculate sentiment polarity score (-1 to 1)"""
        # Simplified sentiment calculation
        positive_indicators = 0
        negative_indicators = 0

        for token in doc:
            if token.sentiment > 0:
                positive_indicators += 1
            elif token.sentiment < 0:
                negative_indicators += 1

        total_indicators = positive_indicators + negative_indicators
        if total_indicators == 0:
            return 0.0

        polarity = (positive_indicators - negative_indicators) / total_indicators
        return round(polarity, 3)
