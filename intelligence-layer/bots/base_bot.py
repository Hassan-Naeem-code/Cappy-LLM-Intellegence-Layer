"""
Base Bot Class - Foundation for all specialized bots
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from datetime import datetime

from .bot_types import BotType, BotProfile, BotCapability


@dataclass
class BotContext:
    """Context passed to bots for processing"""
    query: str
    user_id: str
    conversation_history: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    required_capabilities: List[BotCapability] = field(default_factory=list)


@dataclass
class BotResponse:
    """Response from a bot"""
    response: str
    bot_type: BotType
    confidence: float
    should_use_intelligence_layer: bool = True
    enhanced_context: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    processing_time: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)


class BaseBot(ABC):
    """
    Abstract base class for all specialized bots.
    Each bot can pre-process queries, add context, or handle queries directly.
    """
    
    def __init__(self, profile: BotProfile):
        """
        Initialize bot with profile.
        
        Args:
            profile: Bot profile with capabilities and metadata
        """
        self.profile = profile
        self.query_count = 0
        self.success_count = 0
        self.total_processing_time = 0.0
        
    @property
    def name(self) -> str:
        """Bot name"""
        return self.profile.name
    
    @property
    def bot_type(self) -> BotType:
        """Bot type"""
        return self.profile.bot_type
    
    @abstractmethod
    async def can_handle(self, context: BotContext) -> float:
        """
        Determine if this bot can handle the query.
        
        Args:
            context: Bot context with query and metadata
            
        Returns:
            Confidence score (0.0 to 1.0) - higher means better match
        """
        pass
    
    @abstractmethod
    async def process(self, context: BotContext) -> BotResponse:
        """
        Process the query and generate response.
        
        Args:
            context: Bot context with query and metadata
            
        Returns:
            BotResponse with processing results
        """
        pass
    
    async def enhance_context(self, context: BotContext) -> str:
        """
        Enhance the query context before passing to intelligence layer.
        Override this to add bot-specific context enrichment.
        
        Args:
            context: Bot context
            
        Returns:
            Enhanced context string
        """
        # Default implementation - no enhancement
        return ""
    
    def _should_use_intelligence_layer(self, context: BotContext) -> bool:
        """
        Decide if intelligence layer should be used.
        Override for bot-specific logic.
        
        Args:
            context: Bot context
            
        Returns:
            True if intelligence layer should be used
        """
        return True
    
    def _update_metrics(self, processing_time: float, success: bool = True):
        """Update bot metrics"""
        self.query_count += 1
        self.total_processing_time += processing_time
        if success:
            self.success_count += 1
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get bot statistics"""
        avg_time = (
            self.total_processing_time / self.query_count 
            if self.query_count > 0 
            else 0.0
        )
        success_rate = (
            self.success_count / self.query_count 
            if self.query_count > 0 
            else 0.0
        )
        
        return {
            "name": self.name,
            "type": self.bot_type.value,
            "queries_processed": self.query_count,
            "success_count": self.success_count,
            "success_rate": success_rate,
            "avg_processing_time": avg_time,
            "total_processing_time": self.total_processing_time,
            "capabilities": [cap.value for cap in self.profile.capabilities],
        }
