"""
Bot Router - Intelligent routing to specialized bots
"""

import asyncio
from typing import List, Tuple, Optional
from dataclasses import dataclass

from .base_bot import BaseBot, BotContext
from .bot_types import BotType


@dataclass
class RoutingDecision:
    """Result of routing decision"""
    selected_bot: BaseBot
    confidence: float
    all_scores: List[Tuple[str, float]]  # (bot_name, score)
    reasoning: str


class BotRouter:
    """
    Routes queries to the most appropriate specialized bot.
    Uses confidence scoring to select the best bot for each query.
    """
    
    def __init__(self, bots: List[BaseBot]):
        """
        Initialize router with available bots.
        
        Args:
            bots: List of specialized bots
        """
        self.bots = bots
        self.routing_history = []
        
    async def route(self, context: BotContext) -> RoutingDecision:
        """
        Route query to the most appropriate bot.
        
        Args:
            context: Bot context with query and metadata
            
        Returns:
            RoutingDecision with selected bot and confidence
        """
        # Get confidence scores from all bots in parallel
        scores = await self._get_all_scores(context)
        
        # Select bot with highest confidence
        selected_bot, confidence = self._select_best_bot(scores)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(scores, selected_bot)
        
        # Record routing decision
        decision = RoutingDecision(
            selected_bot=selected_bot,
            confidence=confidence,
            all_scores=[(bot.name, score) for bot, score in scores],
            reasoning=reasoning
        )
        
        self._record_routing(decision, context)
        
        return decision
    
    async def _get_all_scores(
        self, 
        context: BotContext
    ) -> List[Tuple[BaseBot, float]]:
        """
        Get confidence scores from all bots concurrently.
        
        Args:
            context: Bot context
            
        Returns:
            List of (bot, confidence_score) tuples
        """
        # Run all can_handle checks in parallel
        tasks = [bot.can_handle(context) for bot in self.bots]
        confidences = await asyncio.gather(*tasks)
        
        return list(zip(self.bots, confidences))
    
    def _select_best_bot(
        self, 
        scores: List[Tuple[BaseBot, float]]
    ) -> Tuple[BaseBot, float]:
        """
        Select the bot with highest confidence score.
        
        Args:
            scores: List of (bot, score) tuples
            
        Returns:
            (selected_bot, confidence) tuple
        """
        if not scores:
            raise ValueError("No bots available for routing")
        
        # Sort by confidence (descending)
        sorted_scores = sorted(scores, key=lambda x: x[1], reverse=True)
        
        best_bot, best_score = sorted_scores[0]
        
        # If all scores are very low, select conversational as fallback
        if best_score < 0.3:
            # Find conversational bot
            for bot, score in scores:
                if bot.bot_type == BotType.CONVERSATIONAL:
                    return bot, 0.5  # Moderate confidence for fallback
            # If no conversational bot, use first bot
            return sorted_scores[0]
        
        return best_bot, best_score
    
    def _generate_reasoning(
        self, 
        scores: List[Tuple[BaseBot, float]], 
        selected_bot: BaseBot
    ) -> str:
        """
        Generate human-readable reasoning for routing decision.
        
        Args:
            scores: All bot scores
            selected_bot: The selected bot
            
        Returns:
            Reasoning string
        """
        score_summary = ", ".join([
            f"{bot.name}: {score:.2f}" 
            for bot, score in sorted(scores, key=lambda x: x[1], reverse=True)
        ])
        
        return (
            f"Selected {selected_bot.name} ({selected_bot.bot_type.value}) "
            f"based on confidence scores: {score_summary}"
        )
    
    def _record_routing(self, decision: RoutingDecision, context: BotContext):
        """Record routing decision for analytics"""
        self.routing_history.append({
            "query": context.query[:100],  # First 100 chars
            "selected_bot": decision.selected_bot.name,
            "confidence": decision.confidence,
            "scores": decision.all_scores,
        })
        
        # Keep only last 1000 routings
        if len(self.routing_history) > 1000:
            self.routing_history = self.routing_history[-1000:]
    
    def get_routing_statistics(self) -> dict:
        """Get statistics about routing decisions"""
        if not self.routing_history:
            return {
                "total_routings": 0,
                "bot_usage": {},
                "avg_confidence": 0.0,
            }
        
        # Count bot usage
        bot_usage = {}
        total_confidence = 0.0
        
        for record in self.routing_history:
            bot_name = record["selected_bot"]
            bot_usage[bot_name] = bot_usage.get(bot_name, 0) + 1
            total_confidence += record["confidence"]
        
        return {
            "total_routings": len(self.routing_history),
            "bot_usage": bot_usage,
            "avg_confidence": total_confidence / len(self.routing_history),
            "bot_usage_percentage": {
                name: (count / len(self.routing_history)) * 100
                for name, count in bot_usage.items()
            }
        }
    
    async def get_multi_bot_consensus(
        self, 
        context: BotContext, 
        threshold: float = 0.7
    ) -> Optional[List[BaseBot]]:
        """
        Get multiple bots that can handle the query (for complex queries).
        
        Args:
            context: Bot context
            threshold: Minimum confidence threshold
            
        Returns:
            List of bots that can handle the query, or None
        """
        scores = await self._get_all_scores(context)
        
        # Filter bots above threshold
        capable_bots = [
            bot for bot, score in scores 
            if score >= threshold
        ]
        
        return capable_bots if len(capable_bots) > 1 else None
