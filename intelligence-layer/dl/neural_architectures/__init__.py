"""
Neural architectures for the intelligence layer
"""

from .attention_layers import MultiHeadCrossAttention, AdaptiveAttention, SelfAttentionPooling
from .memory_networks import MemoryAugmentedNetwork, EpisodicMemory
from .fusion_networks import MultiModalFusion, HierarchicalFusion

__all__ = [
    'MultiHeadCrossAttention',
    'AdaptiveAttention',
    'SelfAttentionPooling',
    'MemoryAugmentedNetwork',
    'EpisodicMemory',
    'MultiModalFusion',
    'HierarchicalFusion'
]
