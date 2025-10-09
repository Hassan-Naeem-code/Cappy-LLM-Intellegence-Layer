"""
Machine Learning Module

Provides ML capabilities including fine-tuning, training infrastructure,
and continuous learning.
"""

from .fine_tuning import LoRATrainer, QLoRATrainer, create_lora_trainer
from .continuous_learning import (
    FeedbackCollector,
    FeedbackEntry,
    OnlineLearner,
    create_online_learner
)

__all__ = [
    'LoRATrainer',
    'QLoRATrainer',
    'create_lora_trainer',
    'FeedbackCollector',
    'FeedbackEntry',
    'OnlineLearner',
    'create_online_learner'
]
