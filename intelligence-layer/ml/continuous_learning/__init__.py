"""
Continuous Learning Module

Provides infrastructure for feedback collection, online learning,
and continuous model improvement.
"""

from .feedback_collector import FeedbackCollector, FeedbackEntry, FeedbackType
from .online_learner import OnlineLearner, create_online_learner

__all__ = [
    "FeedbackCollector",
    "FeedbackEntry",
    "FeedbackType",
    "OnlineLearner",
    "create_online_learner",
]
