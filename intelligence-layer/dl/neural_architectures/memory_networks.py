"""
Memory-augmented neural networks for conversation context
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Tuple, Optional


class MemoryAugmentedNetwork(nn.Module):
    """
    External memory network for storing and retrieving conversation context.
    Implements differentiable read and write operations.
    """

    def __init__(
        self,
        memory_size: int,
        memory_dim: int,
        num_heads: int = 4
    ):
        """
        Initialize memory network.

        Args:
            memory_size: Number of memory slots
            memory_dim: Dimension of each memory slot
            num_heads: Number of attention heads for memory access
        """
        super().__init__()

        self.memory_size = memory_size
        self.memory_dim = memory_dim

        # Initialize memory
        self.memory = nn.Parameter(torch.randn(memory_size, memory_dim) * 0.1)

        # Attention mechanism for reading
        self.read_attention = nn.MultiheadAttention(
            memory_dim,
            num_heads,
            batch_first=True
        )

        # Write controller
        self.write_gate = nn.Sequential(
            nn.Linear(memory_dim, memory_dim),
            nn.Sigmoid()
        )

        self.write_projection = nn.Linear(memory_dim, memory_dim)

        # Erase gate for forgetting
        self.erase_gate = nn.Sequential(
            nn.Linear(memory_dim, memory_dim),
            nn.Sigmoid()
        )

    def read(
        self,
        query: torch.Tensor,
        mask: Optional[torch.Tensor] = None
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Read from memory using attention.

        Args:
            query: Query tensor (batch, seq_len, memory_dim)
            mask: Optional mask for memory slots

        Returns:
            read_output: Retrieved memory content
            attention_weights: Attention distribution over memory
        """
        batch_size = query.size(0)

        # Expand memory for batch
        memory_expanded = self.memory.unsqueeze(0).expand(batch_size, -1, -1)

        # Attend to memory
        read_output, attention_weights = self.read_attention(
            query,
            memory_expanded,
            memory_expanded,
            key_padding_mask=mask
        )

        return read_output, attention_weights

    def write(
        self,
        value: torch.Tensor,
        attention_weights: torch.Tensor
    ):
        """
        Write to memory with attention-based addressing.

        Args:
            value: Value to write (batch, seq_len, memory_dim)
            attention_weights: Where to write (batch, num_heads, seq_len, memory_size)
        """
        # Average across batch and sequence
        value_avg = value.mean(dim=[0, 1])  # (memory_dim,)
        weights_avg = attention_weights.mean(dim=[0, 1, 2])  # (memory_size,)

        # Compute write amount (gated)
        write_gate = self.write_gate(value_avg)
        write_value = self.write_projection(value_avg) * write_gate

        # Compute erase amount
        erase_gate = self.erase_gate(value_avg)

        # Update memory (differentiable)
        erase_pattern = weights_avg.unsqueeze(1) * erase_gate.unsqueeze(0)
        write_pattern = weights_avg.unsqueeze(1) * write_value.unsqueeze(0)

        self.memory.data = self.memory.data * (1 - erase_pattern) + write_pattern

    def reset_memory(self):
        """Reset memory to random initialization"""
        nn.init.normal_(self.memory, mean=0, std=0.1)

    def forward(
        self,
        query: torch.Tensor,
        update: bool = True
    ) -> torch.Tensor:
        """
        Forward pass: read from memory and optionally write.

        Args:
            query: Input query (batch, seq_len, memory_dim)
            update: Whether to update memory

        Returns:
            Memory output (batch, seq_len, memory_dim)
        """
        read_output, attention_weights = self.read(query)

        if update and self.training:
            self.write(query, attention_weights)

        return read_output


class EpisodicMemory(nn.Module):
    """
    Episodic memory for storing conversation episodes.
    """

    def __init__(self, memory_dim: int, max_episodes: int = 100):
        """
        Initialize episodic memory.

        Args:
            memory_dim: Dimension of memory vectors
            max_episodes: Maximum number of episodes to store
        """
        super().__init__()

        self.memory_dim = memory_dim
        self.max_episodes = max_episodes

        # Circular buffer for episodes
        self.register_buffer('episodes', torch.zeros(max_episodes, memory_dim))
        self.register_buffer('episode_ptr', torch.tensor(0, dtype=torch.long))
        self.register_buffer('episode_count', torch.tensor(0, dtype=torch.long))

    def add_episode(self, episode: torch.Tensor):
        """
        Add new episode to memory.

        Args:
            episode: Episode vector (memory_dim,)
        """
        ptr = self.episode_ptr.item()
        self.episodes[ptr] = episode.detach()

        self.episode_ptr = (self.episode_ptr + 1) % self.max_episodes
        self.episode_count = torch.min(
            self.episode_count + 1,
            torch.tensor(self.max_episodes)
        )

    def retrieve_similar(
        self,
        query: torch.Tensor,
        top_k: int = 5
    ) -> torch.Tensor:
        """
        Retrieve similar episodes using cosine similarity.

        Args:
            query: Query vector (memory_dim,)
            top_k: Number of episodes to retrieve

        Returns:
            Retrieved episodes (top_k, memory_dim)
        """
        count = self.episode_count.item()
        if count == 0:
            return torch.zeros(top_k, self.memory_dim)

        # Compute similarities
        valid_episodes = self.episodes[:count]
        similarities = F.cosine_similarity(
            query.unsqueeze(0),
            valid_episodes,
            dim=1
        )

        # Get top-k
        top_k = min(top_k, count)
        top_indices = similarities.topk(top_k).indices

        return valid_episodes[top_indices]
