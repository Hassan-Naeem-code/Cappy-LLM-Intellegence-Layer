"""
Multi-modal fusion networks for combining different types of information
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import List, Dict, Any


class MultiModalFusion(nn.Module):
    """
    Fuses multiple modalities (text, embeddings, metadata) into unified representation.
    """

    def __init__(
        self,
        text_dim: int,
        embedding_dim: int,
        metadata_dim: int,
        fusion_dim: int,
        dropout: float = 0.1
    ):
        """
        Initialize multi-modal fusion network.

        Args:
            text_dim: Dimension of text features
            embedding_dim: Dimension of embeddings
            metadata_dim: Dimension of metadata features
            fusion_dim: Output fusion dimension
            dropout: Dropout probability
        """
        super().__init__()

        # Individual modality projections
        self.text_proj = nn.Linear(text_dim, fusion_dim)
        self.embedding_proj = nn.Linear(embedding_dim, fusion_dim)
        self.metadata_proj = nn.Linear(metadata_dim, fusion_dim)

        # Fusion gate
        self.fusion_gate = nn.Sequential(
            nn.Linear(fusion_dim * 3, fusion_dim),
            nn.Tanh(),
            nn.Linear(fusion_dim, 3),
            nn.Softmax(dim=-1)
        )

        self.dropout = nn.Dropout(dropout)
        self.layer_norm = nn.LayerNorm(fusion_dim)

    def forward(
        self,
        text_features: torch.Tensor,
        embeddings: torch.Tensor,
        metadata: torch.Tensor
    ) -> torch.Tensor:
        """
        Fuse multiple modalities.

        Args:
            text_features: Text features (batch, text_dim)
            embeddings: Embedding vectors (batch, embedding_dim)
            metadata: Metadata features (batch, metadata_dim)

        Returns:
            Fused representation (batch, fusion_dim)
        """
        # Project each modality
        text_proj = self.text_proj(text_features)
        emb_proj = self.embedding_proj(embeddings)
        meta_proj = self.metadata_proj(metadata)

        # Concatenate for gating
        concat = torch.cat([text_proj, emb_proj, meta_proj], dim=-1)

        # Compute fusion weights
        weights = self.fusion_gate(concat)  # (batch, 3)

        # Weighted combination
        fused = (
            weights[:, 0].unsqueeze(-1) * text_proj +
            weights[:, 1].unsqueeze(-1) * emb_proj +
            weights[:, 2].unsqueeze(-1) * meta_proj
        )

        # Apply dropout and layer norm
        fused = self.dropout(fused)
        fused = self.layer_norm(fused)

        return fused


class HierarchicalFusion(nn.Module):
    """
    Hierarchical fusion for combining information at different levels.
    """

    def __init__(self, input_dims: List[int], fusion_dim: int):
        """
        Initialize hierarchical fusion.

        Args:
            input_dims: List of input dimensions for each level
            fusion_dim: Output fusion dimension
        """
        super().__init__()

        self.num_levels = len(input_dims)

        # Create projections for each level
        self.level_projections = nn.ModuleList([
            nn.Linear(dim, fusion_dim) for dim in input_dims
        ])

        # Hierarchical combination
        self.hierarchy_attention = nn.MultiheadAttention(
            fusion_dim,
            num_heads=4,
            batch_first=True
        )

        self.output_projection = nn.Linear(fusion_dim, fusion_dim)

    def forward(self, level_features: List[torch.Tensor]) -> torch.Tensor:
        """
        Fuse features hierarchically.

        Args:
            level_features: List of feature tensors, one per level

        Returns:
            Fused representation
        """
        # Project all levels to same dimension
        projected = []
        for features, projection in zip(level_features, self.level_projections):
            projected.append(projection(features))

        # Stack levels
        stacked = torch.stack(projected, dim=1)  # (batch, num_levels, fusion_dim)

        # Apply hierarchical attention
        attended, _ = self.hierarchy_attention(stacked, stacked, stacked)

        # Pool across levels
        pooled = attended.mean(dim=1)  # (batch, fusion_dim)

        # Final projection
        output = self.output_projection(pooled)

        return output
