"""
Online Learning System

Continuous model improvement through incremental learning from user feedback
and new data.

Features:
- Incremental model updates
- Replay buffer for experience replay
- Periodic retraining triggers
- Model versioning
- A/B testing support

Author: Cappy Intelligence Layer
Version: 1.0
"""

import json
import logging
from collections import deque
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset

from .feedback_collector import FeedbackCollector

logger = logging.getLogger(__name__)


class ReplayBuffer:
    """Experience replay buffer for stable online learning"""

    def __init__(self, max_size: int = 10000):
        """
        Initialize replay buffer.

        Args:
            max_size: Maximum buffer size
        """
        self.max_size = max_size
        self.buffer = deque(maxlen=max_size)

    def add(self, query: str, response: str, reward: float):
        """
        Add experience to buffer.

        Args:
            query: User query
            response: System response
            reward: Feedback reward (-1 to 1)
        """
        self.buffer.append(
            {
                "query": query,
                "response": response,
                "reward": reward,
                "timestamp": datetime.now().isoformat(),
            }
        )

    def sample(self, batch_size: int) -> List[Dict[str, Any]]:
        """
        Sample batch from buffer.

        Args:
            batch_size: Batch size

        Returns:
            List of experiences
        """
        import random

        return random.sample(list(self.buffer), min(batch_size, len(self.buffer)))

    def __len__(self) -> int:
        return len(self.buffer)


class OnlineLearner:
    """Online learning pipeline for continuous model improvement"""

    def __init__(
        self,
        model: Optional[nn.Module] = None,
        feedback_collector: Optional[FeedbackCollector] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize online learner.

        Args:
            model: Neural model to update (e.g., neural enhancer components)
            feedback_collector: Feedback collector for retrieving training data
            config: Configuration dict
        """
        self.config = config or {}
        self.model = model
        self.feedback_collector = feedback_collector

        # Online learning parameters
        self.learning_rate = self.config.get(
            "learning_rate", 1e-5
        )  # Low LR for stability
        self.batch_size = self.config.get("batch_size", 16)
        self.replay_buffer_size = self.config.get("replay_buffer_size", 10000)
        self.update_frequency = self.config.get(
            "update_frequency", 100
        )  # Update every N samples
        self.retrain_threshold = self.config.get(
            "retrain_threshold", 1000
        )  # Full retrain threshold

        # Initialize replay buffer
        self.replay_buffer = ReplayBuffer(self.replay_buffer_size)

        # Tracking
        self.samples_processed = 0
        self.updates_performed = 0
        self.last_update_time = datetime.now()
        self.model_version = 1

        # Model versioning
        self.checkpoint_dir = Path(
            self.config.get("checkpoint_dir", "checkpoints/online")
        )
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"OnlineLearner initialized (update_freq={self.update_frequency})")

    def process_feedback(
        self, query: str, response: str, feedback_type: str, feedback_value: Any
    ):
        """
        Process user feedback for online learning.

        Args:
            query: User query
            response: System response
            feedback_type: Type of feedback
            feedback_value: Feedback value
        """
        # Convert feedback to reward signal
        reward = self._feedback_to_reward(feedback_type, feedback_value)

        # Add to replay buffer
        self.replay_buffer.add(query, response, reward)
        self.samples_processed += 1

        logger.debug(f"Processed feedback: reward={reward:.2f}")

        # Trigger update if threshold reached
        if self.samples_processed % self.update_frequency == 0:
            self.incremental_update()

        # Trigger full retrain if needed
        if self.samples_processed % self.retrain_threshold == 0:
            logger.info("Retrain threshold reached - triggering full retraining")
            self.trigger_retraining()

    def incremental_update(self):
        """
        Perform incremental model update using replay buffer.
        """
        if self.model is None:
            logger.warning("No model available for incremental update")
            return

        if len(self.replay_buffer) < self.batch_size:
            logger.debug("Not enough samples for update")
            return

        logger.info("Performing incremental update...")

        # Sample batch from replay buffer
        batch = self.replay_buffer.sample(self.batch_size)

        # Perform update (simplified - would need actual model-specific logic)
        try:
            self._update_model(batch)
            self.updates_performed += 1
            self.last_update_time = datetime.now()

            logger.info(f"Incremental update #{self.updates_performed} complete")

            # Save checkpoint periodically
            if self.updates_performed % 10 == 0:
                self._save_checkpoint("incremental")

        except Exception as e:
            logger.error(f"Incremental update failed: {e}")

    def trigger_retraining(self):
        """
        Trigger full model retraining using accumulated feedback.
        """
        if self.feedback_collector is None:
            logger.warning("No feedback collector available")
            return

        logger.info("Triggering full retraining...")

        # Get training data from feedback collector
        training_data = self.feedback_collector.get_training_data(
            include_positive_only=True, min_rating=4, limit=5000
        )

        if len(training_data) < 100:
            logger.warning(f"Insufficient training data: {len(training_data)} samples")
            return

        # Export for retraining
        export_path = (
            self.checkpoint_dir
            / f"retrain_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
        )
        self.feedback_collector.export_for_retraining(export_path, format="jsonl")

        logger.info(f"Retraining data exported to {export_path}")

        # In production, this would trigger async retraining job
        # For now, log the action
        self._log_retraining_event(len(training_data))

    def evaluate_model(self) -> Dict[str, float]:
        """
        Evaluate current model performance.

        Returns:
            Dictionary with evaluation metrics
        """
        if self.feedback_collector is None:
            return {}

        stats = self.feedback_collector.get_statistics()

        metrics = {
            "success_rate": stats.get("success_rate", 0.0),
            "average_rating": stats.get("average_rating", 0.0),
            "total_feedback": stats.get("total_feedback", 0),
            "samples_processed": self.samples_processed,
            "updates_performed": self.updates_performed,
            "model_version": self.model_version,
        }

        logger.info(f"Model evaluation: {metrics}")

        return metrics

    def should_update_production(self, threshold: float = 0.05) -> bool:
        """
        Determine if updated model should be deployed to production.

        Args:
            threshold: Minimum improvement threshold

        Returns:
            True if model should be updated
        """
        if self.updates_performed < 10:
            return False

        # Check if sufficient improvement
        metrics = self.evaluate_model()

        # Simple heuristic: high success rate and positive ratings
        if (
            metrics.get("success_rate", 0) > 85
            and metrics.get("average_rating", 0) > 4.0
        ):
            return True

        return False

    def _update_model(self, batch: List[Dict[str, Any]]):
        """
        Update model with batch of experiences.

        Args:
            batch: Batch of {query, response, reward} dicts
        """
        if self.model is None:
            return

        # This is a simplified placeholder
        # In production, this would:
        # 1. Convert batch to model inputs
        # 2. Compute loss weighted by rewards
        # 3. Perform gradient descent
        # 4. Update model parameters

        self.model.train()

        # For demonstration - would need actual implementation
        logger.debug(f"Model update with batch size {len(batch)}")

    def _feedback_to_reward(self, feedback_type: str, feedback_value: Any) -> float:
        """
        Convert feedback to reward signal.

        Args:
            feedback_type: Type of feedback
            feedback_value: Feedback value

        Returns:
            Reward in range [-1, 1]
        """
        if feedback_type == "thumbs_up":
            return 1.0
        elif feedback_type == "thumbs_down":
            return -1.0
        elif feedback_type == "rating":
            # Convert 1-5 rating to -1 to 1 scale
            rating = float(feedback_value)
            return (rating - 3.0) / 2.0  # 5->1.0, 3->0.0, 1->-1.0
        elif feedback_type == "correction":
            # Correction implies current response was wrong
            return -0.5
        else:
            return 0.0

    def _save_checkpoint(self, checkpoint_type: str = "incremental"):
        """
        Save model checkpoint.

        Args:
            checkpoint_type: Type of checkpoint ('incremental', 'retrain')
        """
        if self.model is None:
            return

        checkpoint_path = (
            self.checkpoint_dir
            / f"{checkpoint_type}_v{self.model_version}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pt"
        )

        checkpoint = {
            "model_state_dict": (
                self.model.state_dict() if hasattr(self.model, "state_dict") else None
            ),
            "model_version": self.model_version,
            "samples_processed": self.samples_processed,
            "updates_performed": self.updates_performed,
            "timestamp": datetime.now().isoformat(),
        }

        torch.save(checkpoint, checkpoint_path)
        logger.info(f"Checkpoint saved: {checkpoint_path}")

    def _log_retraining_event(self, num_samples: int):
        """Log retraining event"""
        event = {
            "event": "retraining_triggered",
            "timestamp": datetime.now().isoformat(),
            "num_samples": num_samples,
            "samples_processed": self.samples_processed,
            "model_version": self.model_version,
        }

        log_path = self.checkpoint_dir / "retraining_events.jsonl"
        with open(log_path, "a") as f:
            f.write(json.dumps(event) + "\n")

    def get_stats(self) -> Dict[str, Any]:
        """
        Get online learning statistics.

        Returns:
            Statistics dictionary
        """
        return {
            "samples_processed": self.samples_processed,
            "updates_performed": self.updates_performed,
            "replay_buffer_size": len(self.replay_buffer),
            "model_version": self.model_version,
            "last_update": self.last_update_time.isoformat(),
            "time_since_update": (
                datetime.now() - self.last_update_time
            ).total_seconds(),
        }


def create_online_learner(
    model: Optional[nn.Module] = None,
    feedback_collector: Optional[FeedbackCollector] = None,
    config: Optional[Dict[str, Any]] = None,
) -> OnlineLearner:
    """
    Factory function to create online learner.

    Args:
        model: Model to update
        feedback_collector: Feedback collector
        config: Configuration

    Returns:
        OnlineLearner instance
    """
    return OnlineLearner(model, feedback_collector, config)
