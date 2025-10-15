"""
Bot Orchestrator - Coordinates bot layer and intelligence layer
"""

import time
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

from .base_bot import BaseBot, BotContext, BotResponse
from .specialist_bots import TechnicalBot, ConversationalBot, AnalyticalBot
from .bot_router import BotRouter, RoutingDecision


@dataclass
class OrchestratorResponse:
    """Response from bot orchestrator"""
    final_response: str
    bot_used: str
    bot_type: str
    routing_confidence: float
    bot_confidence: float
    intelligence_layer_used: bool
    bot_processing_time: float
    total_processing_time: float
    metadata: Dict[str, Any]


class BotOrchestrator:
    """
    Main orchestrator for the 3-bot layer.
    Coordinates routing, bot processing, and intelligence layer integration.
    """
    
    def __init__(self, intelligence_orchestrator=None):
        """
        Initialize bot orchestrator.
        
        Args:
            intelligence_orchestrator: Optional intelligence layer orchestrator
        """
        # Initialize the 3 specialized bots
        self.bots = [
            TechnicalBot(),
            ConversationalBot(),
            AnalyticalBot(),
        ]
        
        # Initialize router
        self.router = BotRouter(self.bots)
        
        # Intelligence layer (will be set later if needed)
        self.intelligence_orchestrator = intelligence_orchestrator
        
        # Statistics
        self.query_count = 0
        self.bot_handled_count = 0
        self.intelligence_layer_count = 0
        
        print("🤖 3-Bot Layer initialized:")
        for bot in self.bots:
            print(f"   ✅ {bot.name} ({bot.bot_type.value})")
    
    async def process_query(
        self,
        query: str,
        user_id: str,
        conversation_history: Optional[List[Dict[str, Any]]] = None,
        max_tokens: Optional[int] = None,
    ) -> OrchestratorResponse:
        """
        Process query through bot layer and intelligence layer.
        
        Args:
            query: User query
            user_id: User identifier
            conversation_history: Optional conversation history
            max_tokens: Optional token limit
            
        Returns:
            OrchestratorResponse with complete processing results
        """
        start_time = time.time()
        self.query_count += 1
        
        # Create bot context
        context = BotContext(
            query=query,
            user_id=user_id,
            conversation_history=conversation_history or [],
            metadata={"max_tokens": max_tokens} if max_tokens else {}
        )
        
        # Stage 1: Route to appropriate bot
        routing_decision = await self.router.route(context)
        selected_bot = routing_decision.selected_bot
        
        print(f"🎯 Routed to {selected_bot.name}: {routing_decision.reasoning}")
        
        # Stage 2: Bot processes query
        bot_response = await selected_bot.process(context)
        bot_processing_time = bot_response.processing_time
        
        # Stage 3: Decide if intelligence layer is needed
        if bot_response.should_use_intelligence_layer and self.intelligence_orchestrator:
            # Use intelligence layer for complex processing
            final_response = await self._use_intelligence_layer(
                query=query,
                user_id=user_id,
                conversation_history=conversation_history,
                max_tokens=max_tokens,
                bot_context=bot_response.enhanced_context
            )
            intelligence_used = True
            self.intelligence_layer_count += 1
            
            print(f"🧠 Intelligence layer enhanced response")
            
        else:
            # Bot handled query directly
            final_response = bot_response.response
            intelligence_used = False
            self.bot_handled_count += 1
            
            print(f"✅ {selected_bot.name} handled query directly")
        
        total_time = time.time() - start_time
        
        # Create orchestrator response
        return OrchestratorResponse(
            final_response=final_response,
            bot_used=selected_bot.name,
            bot_type=selected_bot.bot_type.value,
            routing_confidence=routing_decision.confidence,
            bot_confidence=bot_response.confidence,
            intelligence_layer_used=intelligence_used,
            bot_processing_time=bot_processing_time,
            total_processing_time=total_time,
            metadata={
                "routing_decision": {
                    "all_scores": routing_decision.all_scores,
                    "reasoning": routing_decision.reasoning,
                },
                "bot_metadata": bot_response.metadata,
                "query_number": self.query_count,
            }
        )
    
    async def _use_intelligence_layer(
        self,
        query: str,
        user_id: str,
        conversation_history: Optional[List[Dict[str, Any]]],
        max_tokens: Optional[int],
        bot_context: Optional[str] = None
    ) -> str:
        """
        Use intelligence layer for complex processing.
        
        Args:
            query: Original query
            user_id: User ID
            conversation_history: Conversation history
            max_tokens: Token limit
            bot_context: Additional context from bot
            
        Returns:
            Enhanced response from intelligence layer
        """
        if not self.intelligence_orchestrator:
            return "Intelligence layer not available."
        
        # Enhance query with bot context
        enhanced_query = query
        if bot_context:
            enhanced_query = f"{bot_context}\n\nUser Query: {query}"
        
        # Process through intelligence layer
        result = await self.intelligence_orchestrator.process_query(
            query=enhanced_query,
            user_id=user_id,
            conversation_history=conversation_history,
            max_tokens=max_tokens
        )
        
        return result.response
    
    def set_intelligence_orchestrator(self, orchestrator):
        """
        Set intelligence layer orchestrator after initialization.
        
        Args:
            orchestrator: IntelligenceOrchestrator instance
        """
        self.intelligence_orchestrator = orchestrator
        print("🔗 Intelligence layer connected to bot orchestrator")
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics"""
        # Get bot statistics
        bot_stats = {
            bot.name: bot.get_statistics() 
            for bot in self.bots
        }
        
        # Get routing statistics
        routing_stats = self.router.get_routing_statistics()
        
        # Calculate percentages
        bot_handled_pct = (
            (self.bot_handled_count / self.query_count * 100)
            if self.query_count > 0
            else 0.0
        )
        intelligence_pct = (
            (self.intelligence_layer_count / self.query_count * 100)
            if self.query_count > 0
            else 0.0
        )
        
        return {
            "orchestrator": {
                "total_queries": self.query_count,
                "bot_handled_directly": self.bot_handled_count,
                "intelligence_layer_used": self.intelligence_layer_count,
                "bot_handled_percentage": bot_handled_pct,
                "intelligence_layer_percentage": intelligence_pct,
            },
            "bots": bot_stats,
            "routing": routing_stats,
        }
    
    async def get_bot_by_type(self, bot_type: str) -> Optional[BaseBot]:
        """
        Get bot by type name.
        
        Args:
            bot_type: Bot type (technical, conversational, analytical)
            
        Returns:
            Bot instance or None
        """
        for bot in self.bots:
            if bot.bot_type.value == bot_type:
                return bot
        return None
    
    async def shutdown(self):
        """Graceful shutdown"""
        print("🛑 Shutting down Bot Orchestrator...")
        
        # Print final statistics
        stats = await self.get_statistics()
        print(f"   Total queries processed: {stats['orchestrator']['total_queries']}")
        print(f"   Bot-handled: {stats['orchestrator']['bot_handled_directly']}")
        print(f"   Intelligence layer: {stats['orchestrator']['intelligence_layer_used']}")
        
        print("✅ Bot Orchestrator shutdown complete")
