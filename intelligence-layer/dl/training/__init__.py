"""
Neural Training Module

Provides training infrastructure for neural components.
"""

from .trainer import NeuralTrainer, QueryDataset, create_trainer

__all__ = ['NeuralTrainer', 'QueryDataset', 'create_trainer']
