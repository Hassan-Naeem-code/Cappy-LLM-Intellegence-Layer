"""
Custom attention mechanisms for enhanced intelligence processing
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import math
from typing import Optional, List


class MultiHeadCrossAttention(nn.Module):
    """
    Multi-head cross-attention for query-context interaction.
    Allows the query to attend to retrieved context.
    """

    def __init__(
        self,
        d_model: int,
        num_heads: int,
        dropout: float = 0.1
    ):
        """
        Initialize cross-attention layer.

        Args:
            d_model: Model dimension
            num_heads: Number of attention heads
            dropout: Dropout probability
        """
        super().__init__()

        assert d_model % num_heads == 0, "d_model must be divisible by num_heads"

        self.d_model = d_model
        self.num_heads = num_heads
        self.head_dim = d_model // num_heads
        self.scale = math.sqrt(self.head_dim)

        # Projection layers
        self.q_proj = nn.Linear(d_model, d_model)
        self.k_proj = nn.Linear(d_model, d_model)
        self.v_proj = nn.Linear(d_model, d_model)
        self.out_proj = nn.Linear(d_model, d_model)

        self.dropout = nn.Dropout(dropout)
        self.layer_norm = nn.LayerNorm(d_model)

    def forward(
        self,
        query: torch.Tensor,
        context: torch.Tensor,
        mask: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Forward pass for cross-attention.

        Args:
            query: Query tensor (batch_size, query_len, d_model)
            context: Context tensor (batch_size, context_len, d_model)
            mask: Optional attention mask

        Returns:
            Attended output (batch_size, query_len, d_model)
        """
        batch_size = query.size(0)
        residual = query

        # Project to Q, K, V
        Q = self.q_proj(query)
        K = self.k_proj(context)
        V = self.v_proj(context)

        # Reshape for multi-head attention
        Q = Q.view(batch_size, -1, self.num_heads, self.head_dim).transpose(1, 2)
        K = K.view(batch_size, -1, self.num_heads, self.head_dim).transpose(1, 2)
        V = V.view(batch_size, -1, self.num_heads, self.head_dim).transpose(1, 2)

        # Scaled dot-product attention
        attention_scores = torch.matmul(Q, K.transpose(-2, -1)) / self.scale

        if mask is not None:
            attention_scores = attention_scores.masked_fill(mask == 0, float('-inf'))

        attention_weights = F.softmax(attention_scores, dim=-1)
        attention_weights = self.dropout(attention_weights)

        # Apply attention to values
        attended = torch.matmul(attention_weights, V)

        # Reshape and project
        attended = attended.transpose(1, 2).contiguous()
        attended = attended.view(batch_size, -1, self.d_model)
        output = self.out_proj(attended)

        # Residual connection and layer norm
        output = self.layer_norm(residual + self.dropout(output))

        return output


class AdaptiveAttention(nn.Module):
    """
    Adaptive attention that learns to balance between different context sources.
    """

    def __init__(self, d_model: int, num_sources: int = 3):
        """
        Initialize adaptive attention.

        Args:
            d_model: Model dimension
            num_sources: Number of context sources to balance
        """
        super().__init__()

        self.d_model = d_model
        self.num_sources = num_sources

        # Learned gating mechanism
        self.gate_network = nn.Sequential(
            nn.Linear(d_model, d_model // 2),
            nn.ReLU(),
            nn.Linear(d_model // 2, num_sources),
            nn.Softmax(dim=-1)
        )

        self.source_projections = nn.ModuleList([
            nn.Linear(d_model, d_model) for _ in range(num_sources)
        ])

    def forward(
        self,
        query: torch.Tensor,
        sources: List[torch.Tensor]
    ) -> torch.Tensor:
        """
        Adaptively combine multiple context sources.

        Args:
            query: Query tensor (batch, query_len, d_model)
            sources: List of context tensors from different sources

        Returns:
            Combined context (batch, query_len, d_model)
        """
        # Compute gating weights based on query
        gate_weights = self.gate_network(query.mean(dim=1))  # (batch, num_sources)

        # Project and weight each source
        combined = torch.zeros_like(query)
        for i, (source, projection) in enumerate(zip(sources, self.source_projections)):
            projected = projection(source)
            weight = gate_weights[:, i].unsqueeze(1).unsqueeze(2)
            combined += weight * projected

        return combined


class SelfAttentionPooling(nn.Module):
    """
    Self-attention pooling for aggregating variable-length sequences.
    """

    def __init__(self, d_model: int):
        """
        Initialize self-attention pooling.

        Args:
            d_model: Model dimension
        """
        super().__init__()

        self.attention_weights = nn.Linear(d_model, 1)

    def forward(self, x: torch.Tensor, mask: Optional[torch.Tensor] = None) -> torch.Tensor:
        """
        Pool sequence using self-attention.

        Args:
            x: Input tensor (batch, seq_len, d_model)
            mask: Optional mask (batch, seq_len)

        Returns:
            Pooled output (batch, d_model)
        """
        # Compute attention scores
        scores = self.attention_weights(x).squeeze(-1)  # (batch, seq_len)

        if mask is not None:
            scores = scores.masked_fill(mask == 0, float('-inf'))

        # Softmax to get weights
        weights = F.softmax(scores, dim=-1).unsqueeze(-1)  # (batch, seq_len, 1)

        # Weighted sum
        pooled = (x * weights).sum(dim=1)  # (batch, d_model)

        return pooled
