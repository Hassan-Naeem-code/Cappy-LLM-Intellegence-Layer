"""
Context Manager

Manages conversation context, user context, and session state
for intelligent conversation handling.
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json

from neo4j import GraphDatabase
import redis

logger = logging.getLogger(__name__)

class ContextManager:
    """
    Manages context for intelligent conversation processing
    """
    
    def __init__(self, neo4j_uri: str, neo4j_user: str, neo4j_password: str, redis_url: str):
        self.neo4j_driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password))
        self.redis_client = redis.from_url(redis_url)
        self.context_cache = {}
    
    async def build_context(
        self,
        query: str,
        user_id: str,
        conversation_history: List[Dict[str, Any]] = None,
        attached_files: List[str] = None,
        token_analysis: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Build comprehensive context for query processing
        
        Args:
            query: User's current query
            user_id: User identifier
            conversation_history: Previous messages
            attached_files: Attached file IDs
            token_analysis: Advanced token analysis results
            
        Returns:
            Comprehensive context dictionary
        """
        try:
            # Get user profile and preferences
            user_context = await self._get_user_context(user_id)
            
            # Analyze current conversation
            conversation_context = await self._analyze_conversation_context(
                conversation_history or []
            )
            
            # Get relevant relationships from knowledge graph
            relationship_context = await self._get_relationship_context(
                query, user_id, conversation_context
            )
            
            # Process attached files context
            file_context = await self._get_file_context(attached_files or [])
            
            # Calculate context relevance and priority
            relevance_score = self._calculate_context_relevance(
                query, conversation_context, token_analysis
            )
            
            # Build temporal context
            temporal_context = self._build_temporal_context(conversation_history)
            
            context = {
                "user": user_context,
                "conversation": conversation_context,
                "relationships": relationship_context,
                "files": file_context,
                "temporal": temporal_context,
                "relevance_score": relevance_score,
                "query_analysis": token_analysis,
                "context_type": self._determine_context_type(query, token_analysis),
                "priority_factors": self._identify_priority_factors(
                    query, conversation_context, user_context
                ),
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Cache context for future use
            await self._cache_context(user_id, context)
            
            return context
            
        except Exception as e:
            logger.error(f"Error building context: {e}")
            return {"error": str(e)}
    
    async def _get_user_context(self, user_id: str) -> Dict[str, Any]:
        """Get user profile and interaction patterns"""
        try:
            # Check cache first
            cached_context = self.redis_client.get(f"user_context:{user_id}")
            if cached_context:
                return json.loads(cached_context)
            
            with self.neo4j_driver.session() as session:
                # Get user profile
                user_query = """
                MATCH (u:User {id: $user_id})
                OPTIONAL MATCH (u)-[:HAS_PREFERENCE]->(p:Preference)
                OPTIONAL MATCH (u)-[:INTERESTED_IN]->(t:Topic)
                RETURN u, collect(p) as preferences, collect(t) as interests
                """
                
                result = session.run(user_query, user_id=user_id)
                record = result.single()
                
                if not record:
                    return {"user_id": user_id, "preferences": [], "interests": []}
                
                user_data = record["u"]
                preferences = [dict(p) for p in record["preferences"]]
                interests = [dict(t) for t in record["interests"]]
                
                # Get interaction patterns
                interaction_query = """
                MATCH (u:User {id: $user_id})-[:PARTICIPATED_IN]->(c:Conversation)
                MATCH (c)-[:CONTAINS]->(m:Message)
                RETURN count(c) as total_conversations,
                       count(m) as total_messages,
                       avg(size(m.content)) as avg_message_length,
                       collect(DISTINCT m.intent) as common_intents
                ORDER BY c.created_at DESC
                LIMIT 100
                """
                
                interaction_result = session.run(interaction_query, user_id=user_id)
                interaction_record = interaction_result.single()
                
                context = {
                    "user_id": user_id,
                    "profile": dict(user_data) if user_data else {},
                    "preferences": preferences,
                    "interests": interests,
                    "interaction_patterns": dict(interaction_record) if interaction_record else {},
                    "cached_at": datetime.utcnow().isoformat()
                }
                
                # Cache for 1 hour
                self.redis_client.setex(
                    f"user_context:{user_id}",
                    3600,
                    json.dumps(context)
                )
                
                return context
                
        except Exception as e:
            logger.error(f"Error getting user context: {e}")
            return {"user_id": user_id, "error": str(e)}
    
    async def _analyze_conversation_context(
        self, 
        conversation_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze conversation flow and patterns"""
        if not conversation_history:
            return {"message_count": 0, "topics": [], "sentiment_trend": "neutral"}
        
        # Extract topics and entities
        topics = []
        sentiments = []
        question_count = 0
        avg_message_length = 0
        
        for message in conversation_history:
            content = message.get("content", "")
            
            # Simple topic extraction (in production, use more sophisticated NLP)
            if len(content) > 50:
                topics.append(content[:50] + "...")
            
            # Count questions
            if "?" in content:
                question_count += 1
            
            # Average message length
            avg_message_length += len(content.split())
        
        if conversation_history:
            avg_message_length /= len(conversation_history)
        
        # Determine conversation phase
        phase = "exploration"
        if len(conversation_history) > 10:
            phase = "deep_discussion"
        elif question_count / len(conversation_history) > 0.5:
            phase = "information_seeking"
        
        return {
            "message_count": len(conversation_history),
            "topics": list(set(topics))[:5],
            "question_count": question_count,
            "avg_message_length": avg_message_length,
            "conversation_phase": phase,
            "last_message_time": conversation_history[-1].get("timestamp") if conversation_history else None,
            "dominant_role": self._get_dominant_role(conversation_history)
        }
    
    async def _get_relationship_context(
        self,
        query: str,
        user_id: str,
        conversation_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get relevant relationships from knowledge graph"""
        try:
            with self.neo4j_driver.session() as session:
                # Find entities and concepts related to the query
                relationship_query = """
                MATCH (u:User {id: $user_id})-[:INTERESTED_IN|DISCUSSED]->(concept)
                WHERE concept.name CONTAINS $query_keyword
                OPTIONAL MATCH (concept)-[r]-(related)
                RETURN concept, type(r) as relationship_type, related
                LIMIT 20
                """
                
                # Extract key terms from query (simplified)
                query_terms = query.lower().split()[:3]
                relationships = []
                
                for term in query_terms:
                    result = session.run(relationship_query, 
                                       user_id=user_id, 
                                       query_keyword=term)
                    
                    for record in result:
                        relationships.append({
                            "concept": dict(record["concept"]) if record["concept"] else None,
                            "relationship": record["relationship_type"],
                            "related": dict(record["related"]) if record["related"] else None
                        })
                
                return {
                    "relationships": relationships[:10],
                    "relationship_count": len(relationships),
                    "query_terms": query_terms
                }
                
        except Exception as e:
            logger.error(f"Error getting relationship context: {e}")
            return {"relationships": [], "error": str(e)}
    
    async def _get_file_context(self, file_ids: List[str]) -> Dict[str, Any]:
        """Get context from attached files"""
        if not file_ids:
            return {"files": [], "total_files": 0}
        
        # In production, this would query the file database
        # and extract relevant content from each file
        file_contexts = []
        
        for file_id in file_ids:
            # Placeholder for file context extraction
            file_contexts.append({
                "file_id": file_id,
                "content_preview": f"Content from file {file_id}",
                "file_type": "document",
                "relevance": 0.8
            })
        
        return {
            "files": file_contexts,
            "total_files": len(file_contexts),
            "has_attachments": True
        }
    
    def _build_temporal_context(
        self, 
        conversation_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Build temporal context from conversation timing"""
        if not conversation_history:
            return {"session_duration": 0, "message_frequency": 0}
        
        timestamps = []
        for msg in conversation_history:
            timestamp = msg.get("timestamp")
            if timestamp:
                try:
                    # Handle both string and datetime objects
                    if isinstance(timestamp, str):
                        timestamps.append(datetime.fromisoformat(timestamp.replace('Z', '+00:00')))
                    else:
                        timestamps.append(timestamp)
                except:
                    continue
        
        if len(timestamps) < 2:
            return {"session_duration": 0, "message_frequency": 0}
        
        session_duration = (timestamps[-1] - timestamps[0]).total_seconds()
        message_frequency = len(timestamps) / max(session_duration / 60, 1)  # messages per minute
        
        return {
            "session_duration": session_duration,
            "message_frequency": message_frequency,
            "time_since_last": (datetime.utcnow() - timestamps[-1]).total_seconds() if timestamps else 0,
            "conversation_pace": "fast" if message_frequency > 2 else "normal" if message_frequency > 0.5 else "slow"
        }
    
    def _calculate_context_relevance(
        self,
        query: str,
        conversation_context: Dict[str, Any],
        token_analysis: Dict[str, Any]
    ) -> float:
        """Calculate overall context relevance score"""
        relevance = 0.5  # Base relevance
        
        # Boost for longer conversations
        message_count = conversation_context.get("message_count", 0)
        if message_count > 5:
            relevance += 0.2
        
        # Boost for semantic complexity
        if token_analysis and token_analysis.get("semantic_analysis", {}).get("complexity_score", 0) > 0.7:
            relevance += 0.2
        
        # Boost for questions
        if conversation_context.get("question_count", 0) > 0:
            relevance += 0.1
        
        return min(1.0, relevance)
    
    def _determine_context_type(
        self, 
        query: str, 
        token_analysis: Dict[str, Any]
    ) -> str:
        """Determine the type of context needed"""
        if not token_analysis:
            return "general"
        
        intent = token_analysis.get("intent_analysis", {}).get("primary_intent", "general")
        
        context_mapping = {
            "question": "informational",
            "request": "task_oriented", 
            "command": "action_required",
            "complaint": "problem_solving",
            "compliment": "social"
        }
        
        return context_mapping.get(intent, "general")
    
    def _identify_priority_factors(
        self,
        query: str,
        conversation_context: Dict[str, Any],
        user_context: Dict[str, Any]
    ) -> List[str]:
        """Identify factors that should be prioritized in response"""
        factors = []
        
        # User preferences
        preferences = user_context.get("preferences", [])
        if preferences:
            factors.append("user_preferences")
        
        # Conversation continuity
        if conversation_context.get("message_count", 0) > 3:
            factors.append("conversation_continuity")
        
        # Urgency indicators
        urgent_words = ["urgent", "immediately", "asap", "emergency", "help"]
        if any(word in query.lower() for word in urgent_words):
            factors.append("urgency")
        
        # Complexity
        if len(query.split()) > 20:
            factors.append("complexity")
        
        return factors
    
    def _get_dominant_role(self, conversation_history: List[Dict[str, Any]]) -> str:
        """Determine which role (user/assistant) is more active"""
        role_counts = {"user": 0, "assistant": 0}
        
        for message in conversation_history:
            role = message.get("role", "")
            if role in role_counts:
                role_counts[role] += 1
        
        return max(role_counts, key=role_counts.get)
    
    async def _cache_context(self, user_id: str, context: Dict[str, Any]):
        """Cache context for future use"""
        try:
            cache_key = f"context:{user_id}:{datetime.utcnow().strftime('%Y%m%d%H')}"
            self.redis_client.setex(cache_key, 3600, json.dumps(context))
        except Exception as e:
            logger.error(f"Error caching context: {e}")
    
    async def get_conversation_context(
        self, 
        conversation_id: str, 
        user_id: str
    ) -> Dict[str, Any]:
        """Get context for a specific conversation"""
        try:
            with self.neo4j_driver.session() as session:
                query = """
                MATCH (u:User {id: $user_id})-[:PARTICIPATED_IN]->(c:Conversation {id: $conversation_id})
                MATCH (c)-[:CONTAINS]->(m:Message)
                RETURN c, collect(m) as messages
                ORDER BY m.timestamp ASC
                """
                
                result = session.run(query, user_id=user_id, conversation_id=conversation_id)
                record = result.single()
                
                if not record:
                    return None
                
                conversation = dict(record["c"])
                messages = [dict(m) for m in record["messages"]]
                
                return {
                    "conversation": conversation,
                    "messages": messages,
                    "message_count": len(messages),
                    "last_updated": conversation.get("updated_at")
                }
                
        except Exception as e:
            logger.error(f"Error getting conversation context: {e}")
            return None