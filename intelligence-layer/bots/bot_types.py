"""
Bot Types and Capabilities Definitions
"""

from enum import Enum
from dataclasses import dataclass
from typing import List, Set


class BotType(Enum):
    """Types of specialized bots"""
    TECHNICAL = "technical"       # Code, debugging, technical queries
    CONVERSATIONAL = "conversational"  # General chat, casual questions
    ANALYTICAL = "analytical"      # Data analysis, reasoning, complex queries


class BotCapability(Enum):
    """Bot capabilities"""
    # Technical capabilities
    CODE_GENERATION = "code_generation"
    CODE_DEBUGGING = "code_debugging"
    TECHNICAL_EXPLANATION = "technical_explanation"
    API_DOCUMENTATION = "api_documentation"
    
    # Conversational capabilities
    CASUAL_CHAT = "casual_chat"
    STORYTELLING = "storytelling"
    CREATIVE_WRITING = "creative_writing"
    EMOTIONAL_SUPPORT = "emotional_support"
    
    # Analytical capabilities
    DATA_ANALYSIS = "data_analysis"
    REASONING = "reasoning"
    RESEARCH = "research"
    PROBLEM_SOLVING = "problem_solving"
    KNOWLEDGE_SYNTHESIS = "knowledge_synthesis"


@dataclass
class BotProfile:
    """Profile for a bot"""
    bot_type: BotType
    name: str
    description: str
    capabilities: Set[BotCapability]
    specialization_score: float = 1.0  # How specialized (0-1, higher = more specialized)
    
    def can_handle(self, capability: BotCapability) -> bool:
        """Check if bot can handle a capability"""
        return capability in self.capabilities
    
    def get_capability_score(self, required_capabilities: Set[BotCapability]) -> float:
        """Calculate how well bot matches required capabilities"""
        if not required_capabilities:
            return 0.0
        
        matching = len(self.capabilities & required_capabilities)
        return matching / len(required_capabilities)


# Predefined bot profiles
TECHNICAL_BOT_PROFILE = BotProfile(
    bot_type=BotType.TECHNICAL,
    name="TechBot",
    description="Specialized in code, debugging, and technical explanations",
    capabilities={
        BotCapability.CODE_GENERATION,
        BotCapability.CODE_DEBUGGING,
        BotCapability.TECHNICAL_EXPLANATION,
        BotCapability.API_DOCUMENTATION,
        BotCapability.PROBLEM_SOLVING,
    },
    specialization_score=0.9
)

CONVERSATIONAL_BOT_PROFILE = BotProfile(
    bot_type=BotType.CONVERSATIONAL,
    name="ChatBot",
    description="Specialized in casual conversation and creative content",
    capabilities={
        BotCapability.CASUAL_CHAT,
        BotCapability.STORYTELLING,
        BotCapability.CREATIVE_WRITING,
        BotCapability.EMOTIONAL_SUPPORT,
    },
    specialization_score=0.8
)

ANALYTICAL_BOT_PROFILE = BotProfile(
    bot_type=BotType.ANALYTICAL,
    name="AnalystBot",
    description="Specialized in data analysis, research, and complex reasoning",
    capabilities={
        BotCapability.DATA_ANALYSIS,
        BotCapability.REASONING,
        BotCapability.RESEARCH,
        BotCapability.PROBLEM_SOLVING,
        BotCapability.KNOWLEDGE_SYNTHESIS,
    },
    specialization_score=0.85
)
