"""
Feature engineering for ML models
"""

import re
from collections import Counter
from typing import Any, Dict, List, Tuple

import numpy as np


class FeatureEngineer:
    """
    Extract and engineer features from text and conversation data.
    """

    def __init__(self):
        """Initialize feature engineer"""
        print("✅ Feature Engineer initialized")

    def extract_text_features(self, text: str) -> Dict[str, float]:
        """
        Extract statistical features from text.

        Args:
            text: Input text

        Returns:
            Dictionary of features
        """
        words = text.split()
        sentences = re.split(r"[.!?]+", text)

        features = {
            # Length features
            "word_count": len(words),
            "char_count": len(text),
            "sentence_count": len([s for s in sentences if s.strip()]),
            "avg_word_length": np.mean([len(w) for w in words]) if words else 0,
            "avg_sentence_length": len(words) / max(len(sentences), 1),
            # Lexical diversity
            "unique_word_ratio": len(set(words)) / len(words) if words else 0,
            # Punctuation
            "question_marks": text.count("?"),
            "exclamation_marks": text.count("!"),
            "commas": text.count(","),
            # Case features
            "uppercase_ratio": (
                sum(1 for c in text if c.isupper()) / len(text) if text else 0
            ),
            "capitalized_words": sum(1 for w in words if w and w[0].isupper()),
            # Special characters
            "digit_count": sum(1 for c in text if c.isdigit()),
            "special_char_count": sum(
                1 for c in text if not c.isalnum() and not c.isspace()
            ),
        }

        return features

    def extract_conversation_features(
        self, conversation_history: List[Dict[str, Any]]
    ) -> Dict[str, float]:
        """
        Extract features from conversation history.

        Args:
            conversation_history: List of conversation turns

        Returns:
            Dictionary of conversation features
        """
        if not conversation_history:
            return {
                "turn_count": 0,
                "avg_user_message_length": 0,
                "avg_assistant_message_length": 0,
                "user_to_assistant_ratio": 0,
            }

        user_messages = [m for m in conversation_history if m.get("role") == "user"]
        assistant_messages = [
            m for m in conversation_history if m.get("role") == "assistant"
        ]

        user_lengths = [len(m.get("content", "").split()) for m in user_messages]
        assistant_lengths = [
            len(m.get("content", "").split()) for m in assistant_messages
        ]

        features = {
            "turn_count": len(conversation_history),
            "user_message_count": len(user_messages),
            "assistant_message_count": len(assistant_messages),
            "avg_user_message_length": np.mean(user_lengths) if user_lengths else 0,
            "avg_assistant_message_length": (
                np.mean(assistant_lengths) if assistant_lengths else 0
            ),
            "user_to_assistant_ratio": (
                len(user_messages) / len(assistant_messages)
                if assistant_messages
                else 0
            ),
            "conversation_depth": len(conversation_history),
            "user_engagement": (
                len(user_messages) / len(conversation_history)
                if conversation_history
                else 0
            ),
        }

        return features

    def extract_semantic_features(
        self, text: str, embeddings: np.ndarray
    ) -> Dict[str, float]:
        """
        Extract semantic features from text and embeddings.

        Args:
            text: Input text
            embeddings: Text embeddings

        Returns:
            Dictionary of semantic features
        """
        features = {
            "embedding_norm": np.linalg.norm(embeddings),
            "embedding_mean": np.mean(embeddings),
            "embedding_std": np.std(embeddings),
            "embedding_max": np.max(embeddings),
            "embedding_min": np.min(embeddings),
        }

        return features

    def create_feature_vector(
        self,
        text: str,
        conversation_history: List[Dict[str, Any]] = None,
        embeddings: np.ndarray = None,
    ) -> np.ndarray:
        """
        Create complete feature vector for ML models.

        Args:
            text: Input text
            conversation_history: Conversation context
            embeddings: Optional embeddings

        Returns:
            Feature vector as numpy array
        """
        features = {}

        # Text features
        features.update(self.extract_text_features(text))

        # Conversation features
        if conversation_history:
            features.update(self.extract_conversation_features(conversation_history))

        # Semantic features
        if embeddings is not None:
            features.update(self.extract_semantic_features(text, embeddings))

        # Convert to array
        feature_vector = np.array(list(features.values()))

        return feature_vector

    def extract_ngrams(
        self, text: str, n: int = 2, top_k: int = 10
    ) -> List[Tuple[str, int]]:
        """
        Extract top n-grams from text.

        Args:
            text: Input text
            n: N-gram size
            top_k: Number of top n-grams to return

        Returns:
            List of (ngram, count) tuples
        """
        words = text.lower().split()
        ngrams = [" ".join(words[i : i + n]) for i in range(len(words) - n + 1)]
        counter = Counter(ngrams)
        return counter.most_common(top_k)
