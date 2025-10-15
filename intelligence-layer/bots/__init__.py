"""
3-Bot Layer - Specialized Bot System
Provides intelligent query routing and specialized processing before intelligence layer
"""

from .bot_types import BotType, BotCapability
from .base_bot import BaseBot
from .specialist_bots import TechnicalBot, ConversationalBot, AnalyticalBot
from .bot_router import BotRouter
from .bot_orchestrator import BotOrchestrator

__all__ = [
    'BotType',
    'BotCapability',
    'BaseBot',
    'TechnicalBot',
    'ConversationalBot',
    'AnalyticalBot',
    'BotRouter',
    'BotOrchestrator'
]
