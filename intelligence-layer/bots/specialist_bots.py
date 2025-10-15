"""
Specialized Bot Implementations
"""

import re
import time
from typing import Dict, Any

from .base_bot import BaseBot, BotContext, BotResponse
from .bot_types import (
    BotType, 
    TECHNICAL_BOT_PROFILE, 
    CONVERSATIONAL_BOT_PROFILE, 
    ANALYTICAL_BOT_PROFILE,
    BotCapability
)


class TechnicalBot(BaseBot):
    """
    Specialized bot for technical queries:
    - Code generation and debugging
    - Technical explanations
    - API documentation
    - System architecture
    """
    
    def __init__(self):
        super().__init__(TECHNICAL_BOT_PROFILE)
        
        # Technical keywords
        self.code_keywords = {
            'code', 'function', 'class', 'method', 'bug', 'error', 'debug',
            'implement', 'algorithm', 'syntax', 'compile', 'runtime', 'api',
            'library', 'framework', 'package', 'module', 'import', 'install',
            'python', 'javascript', 'java', 'c++', 'typescript', 'sql',
            'git', 'docker', 'kubernetes', 'aws', 'database', 'backend', 'frontend'
        }
        
        self.technical_patterns = [
            r'\b(how to|how do i)\s+(code|implement|create|build)\b',
            r'\b(fix|solve|debug)\s+.*(error|bug|issue|problem)\b',
            r'\b(write|create|generate)\s+.*(function|class|script|code)\b',
            r'\b(explain|what is|what does)\s+.*(algorithm|data structure|pattern)\b',
        ]
    
    async def can_handle(self, context: BotContext) -> float:
        """Determine if this is a technical query"""
        query_lower = context.query.lower()
        
        # Check for code blocks
        if '```' in context.query or 'def ' in context.query or 'function ' in context.query:
            return 0.95
        
        # Check technical keywords
        keyword_matches = sum(1 for keyword in self.code_keywords if keyword in query_lower)
        keyword_score = min(keyword_matches * 0.15, 0.7)
        
        # Check technical patterns
        pattern_matches = sum(1 for pattern in self.technical_patterns if re.search(pattern, query_lower))
        pattern_score = min(pattern_matches * 0.25, 0.5)
        
        total_score = keyword_score + pattern_score
        
        # Boost if contains programming language names
        if any(lang in query_lower for lang in ['python', 'javascript', 'java', 'c++', 'sql']):
            total_score = min(total_score + 0.2, 1.0)
        
        return min(total_score, 1.0)
    
    async def process(self, context: BotContext) -> BotResponse:
        """Process technical query"""
        start_time = time.time()
        
        try:
            # Analyze query type
            query_type = self._classify_technical_query(context.query)
            
            # Add technical context
            enhanced_context = await self.enhance_context(context)
            
            # For simple queries, provide direct response
            if query_type == "simple_definition":
                response = await self._handle_simple_definition(context)
                should_use_intel = False
            else:
                # Complex queries go to intelligence layer
                response = ""
                should_use_intel = True
            
            processing_time = time.time() - start_time
            self._update_metrics(processing_time, success=True)
            
            return BotResponse(
                response=response,
                bot_type=self.bot_type,
                confidence=0.85,
                should_use_intelligence_layer=should_use_intel,
                enhanced_context=enhanced_context,
                metadata={
                    "query_type": query_type,
                    "technical_keywords_found": self._extract_keywords(context.query)
                },
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            self._update_metrics(processing_time, success=False)
            
            return BotResponse(
                response="",
                bot_type=self.bot_type,
                confidence=0.5,
                should_use_intelligence_layer=True,
                enhanced_context="",
                metadata={"error": str(e)},
                processing_time=processing_time
            )
    
    async def enhance_context(self, context: BotContext) -> str:
        """Add technical context"""
        keywords = self._extract_keywords(context.query)
        
        context_parts = [
            "🔧 TECHNICAL CONTEXT:",
            f"This is a technical query about: {', '.join(keywords) if keywords else 'programming/development'}.",
            "Focus on: accuracy, code examples, best practices, error handling.",
            "Format: Use code blocks with syntax highlighting where applicable.",
        ]
        
        return "\n".join(context_parts)
    
    def _classify_technical_query(self, query: str) -> str:
        """Classify type of technical query"""
        query_lower = query.lower()
        
        if re.search(r'\b(what is|define|explain)\b.*\b(briefly|simple|quick)\b', query_lower):
            return "simple_definition"
        elif re.search(r'\b(implement|create|build|write)\b', query_lower):
            return "code_generation"
        elif re.search(r'\b(fix|debug|solve|error|bug)\b', query_lower):
            return "debugging"
        elif re.search(r'\b(how|why|when)\b', query_lower):
            return "explanation"
        else:
            return "general_technical"
    
    def _extract_keywords(self, query: str) -> list:
        """Extract technical keywords from query"""
        query_lower = query.lower()
        return [kw for kw in self.code_keywords if kw in query_lower]
    
    async def _handle_simple_definition(self, context: BotContext) -> str:
        """Handle simple technical definitions"""
        # This is a placeholder - in production, you might have a knowledge base
        return ""  # Let intelligence layer handle it


class ConversationalBot(BaseBot):
    """
    Specialized bot for conversational queries:
    - Casual chat and greetings
    - Personal questions
    - Storytelling and creative content
    - Emotional support
    """
    
    def __init__(self):
        super().__init__(CONVERSATIONAL_BOT_PROFILE)
        
        self.casual_keywords = {
            'hello', 'hi', 'hey', 'thanks', 'thank you', 'bye', 'goodbye',
            'how are you', 'what\'s up', 'tell me', 'story', 'joke',
            'feeling', 'think', 'opinion', 'like', 'love', 'hate',
            'favorite', 'prefer', 'enjoy', 'fun', 'interesting'
        }
        
        self.greeting_patterns = [
            r'^(hi|hello|hey|greetings|good\s+(morning|afternoon|evening))',
            r'\b(how are you|how\'s it going|what\'s up)\b',
        ]
        
        self.question_words = {'who', 'what', 'where', 'when', 'why', 'how'}
    
    async def can_handle(self, context: BotContext) -> float:
        """Determine if this is a conversational query"""
        query_lower = context.query.lower()
        query_words = set(query_lower.split())
        
        # Check for greetings
        for pattern in self.greeting_patterns:
            if re.search(pattern, query_lower):
                return 0.9
        
        # Check casual keywords
        keyword_matches = sum(1 for keyword in self.casual_keywords if keyword in query_lower)
        keyword_score = min(keyword_matches * 0.2, 0.6)
        
        # Short queries are often conversational
        if len(context.query.split()) <= 5:
            keyword_score = min(keyword_score + 0.2, 0.8)
        
        # Personal pronouns indicate conversational
        personal_pronouns = {'i', 'me', 'my', 'you', 'your'}
        if query_words & personal_pronouns:
            keyword_score = min(keyword_score + 0.15, 0.85)
        
        return min(keyword_score, 1.0)
    
    async def process(self, context: BotContext) -> BotResponse:
        """Process conversational query"""
        start_time = time.time()
        
        try:
            query_type = self._classify_conversational_query(context.query)
            
            # Handle greetings directly
            if query_type == "greeting":
                response = self._generate_greeting_response(context)
                should_use_intel = False
            # Handle simple acknowledgments
            elif query_type == "acknowledgment":
                response = self._generate_acknowledgment_response(context)
                should_use_intel = False
            else:
                # Complex conversational queries go to intelligence layer
                response = ""
                should_use_intel = True
            
            enhanced_context = await self.enhance_context(context)
            
            processing_time = time.time() - start_time
            self._update_metrics(processing_time, success=True)
            
            return BotResponse(
                response=response,
                bot_type=self.bot_type,
                confidence=0.8,
                should_use_intelligence_layer=should_use_intel,
                enhanced_context=enhanced_context,
                metadata={"query_type": query_type},
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            self._update_metrics(processing_time, success=False)
            
            return BotResponse(
                response="",
                bot_type=self.bot_type,
                confidence=0.5,
                should_use_intelligence_layer=True,
                enhanced_context="",
                metadata={"error": str(e)},
                processing_time=processing_time
            )
    
    async def enhance_context(self, context: BotContext) -> str:
        """Add conversational context"""
        context_parts = [
            "💬 CONVERSATIONAL CONTEXT:",
            "This is a casual conversation or personal query.",
            "Tone: Friendly, warm, and engaging.",
            "Style: Natural, conversational, with personality.",
        ]
        
        return "\n".join(context_parts)
    
    def _classify_conversational_query(self, query: str) -> str:
        """Classify conversational query type"""
        query_lower = query.lower().strip()
        
        # Greetings
        if any(re.match(pattern, query_lower) for pattern in self.greeting_patterns):
            return "greeting"
        
        # Acknowledgments
        if query_lower in ['thanks', 'thank you', 'ok', 'okay', 'got it', 'bye']:
            return "acknowledgment"
        
        # Personal questions
        if any(word in query_lower for word in ['you', 'your', 'yourself']):
            return "personal_question"
        
        return "general_conversation"
    
    def _generate_greeting_response(self, context: BotContext) -> str:
        """Generate greeting response"""
        greetings = [
            "Hello! How can I help you today?",
            "Hi there! What can I do for you?",
            "Hey! Great to see you. What's on your mind?",
            "Greetings! How may I assist you?",
        ]
        import random
        return random.choice(greetings)
    
    def _generate_acknowledgment_response(self, context: BotContext) -> str:
        """Generate acknowledgment response"""
        responses = [
            "You're welcome! Anything else I can help with?",
            "Happy to help! Let me know if you need anything else.",
            "No problem! Feel free to ask if you have more questions.",
            "Glad I could help! What else can I do for you?",
        ]
        import random
        return random.choice(responses)


class AnalyticalBot(BaseBot):
    """
    Specialized bot for analytical queries:
    - Data analysis and statistics
    - Research and knowledge synthesis
    - Complex reasoning and problem-solving
    - Multi-step analysis
    """
    
    def __init__(self):
        super().__init__(ANALYTICAL_BOT_PROFILE)
        
        self.analytical_keywords = {
            'analyze', 'analysis', 'compare', 'contrast', 'evaluate',
            'assess', 'research', 'study', 'investigate', 'examine',
            'data', 'statistics', 'trends', 'patterns', 'insights',
            'calculate', 'compute', 'measure', 'quantify', 'estimate',
            'why', 'because', 'reason', 'cause', 'effect', 'impact',
            'pros', 'cons', 'advantages', 'disadvantages', 'tradeoffs'
        }
        
        self.analytical_patterns = [
            r'\b(analyze|analyse|break down|examine)\b',
            r'\b(compare|contrast|difference between)\b',
            r'\b(why|what causes|reason for)\b',
            r'\b(calculate|compute|determine)\b',
            r'\b(research|investigate|study)\b',
        ]
    
    async def can_handle(self, context: BotContext) -> float:
        """Determine if this is an analytical query"""
        query_lower = context.query.lower()
        
        # Check analytical keywords
        keyword_matches = sum(1 for keyword in self.analytical_keywords if keyword in query_lower)
        keyword_score = min(keyword_matches * 0.15, 0.7)
        
        # Check analytical patterns
        pattern_matches = sum(1 for pattern in self.analytical_patterns if re.search(pattern, query_lower))
        pattern_score = min(pattern_matches * 0.2, 0.6)
        
        # Complex queries (longer) are often analytical
        word_count = len(context.query.split())
        if word_count > 15:
            length_bonus = 0.15
        else:
            length_bonus = 0.0
        
        # Questions with multiple parts are analytical
        if '?' in context.query and context.query.count('?') > 1:
            length_bonus += 0.1
        
        total_score = keyword_score + pattern_score + length_bonus
        
        return min(total_score, 1.0)
    
    async def process(self, context: BotContext) -> BotResponse:
        """Process analytical query"""
        start_time = time.time()
        
        try:
            query_type = self._classify_analytical_query(context.query)
            enhanced_context = await self.enhance_context(context)
            
            # All analytical queries go to intelligence layer
            # (they require knowledge graph, RAG, and neural processing)
            
            processing_time = time.time() - start_time
            self._update_metrics(processing_time, success=True)
            
            return BotResponse(
                response="",
                bot_type=self.bot_type,
                confidence=0.9,
                should_use_intelligence_layer=True,  # Always use intelligence layer
                enhanced_context=enhanced_context,
                metadata={
                    "query_type": query_type,
                    "requires_deep_analysis": True,
                    "analytical_keywords_found": self._extract_keywords(context.query)
                },
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            self._update_metrics(processing_time, success=False)
            
            return BotResponse(
                response="",
                bot_type=self.bot_type,
                confidence=0.5,
                should_use_intelligence_layer=True,
                enhanced_context="",
                metadata={"error": str(e)},
                processing_time=processing_time
            )
    
    async def enhance_context(self, context: BotContext) -> str:
        """Add analytical context"""
        keywords = self._extract_keywords(context.query)
        
        context_parts = [
            "🔬 ANALYTICAL CONTEXT:",
            f"This query requires deep analysis about: {', '.join(keywords) if keywords else 'complex reasoning'}.",
            "Approach: Use knowledge graph reasoning, multi-hop inference, and data synthesis.",
            "Output: Structured analysis with evidence, citations, and logical reasoning.",
            "Format: Clear sections, bullet points, and step-by-step explanations.",
        ]
        
        return "\n".join(context_parts)
    
    def _classify_analytical_query(self, query: str) -> str:
        """Classify analytical query type"""
        query_lower = query.lower()
        
        if re.search(r'\b(compare|contrast|difference)\b', query_lower):
            return "comparison"
        elif re.search(r'\b(why|reason|cause|because)\b', query_lower):
            return "causal_analysis"
        elif re.search(r'\b(calculate|compute|measure)\b', query_lower):
            return "quantitative"
        elif re.search(r'\b(pros|cons|advantages|disadvantages)\b', query_lower):
            return "evaluation"
        elif re.search(r'\b(research|study|investigate)\b', query_lower):
            return "research"
        else:
            return "general_analysis"
    
    def _extract_keywords(self, query: str) -> list:
        """Extract analytical keywords from query"""
        query_lower = query.lower()
        return [kw for kw in self.analytical_keywords if kw in query_lower]
