"""
Test the 3-Bot Layer
"""

import asyncio
import sys
from pathlib import Path

# Add intelligence layer to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from bots.bot_orchestrator import BotOrchestrator
from bots.base_bot import BotContext


async def test_bot_routing():
    """Test bot routing with different query types"""
    
    # Initialize bot orchestrator (without intelligence layer for testing)
    orchestrator = BotOrchestrator(intelligence_orchestrator=None)
    
    # Test queries
    test_queries = [
        # Technical queries
        ("How do I implement a binary search algorithm in Python?", "TechBot"),
        ("I'm getting a TypeError in my code, can you help debug?", "TechBot"),
        ("What's the difference between REST and GraphQL APIs?", "TechBot"),
        
        # Conversational queries
        ("Hello! How are you today?", "ChatBot"),
        ("Tell me a joke about programming", "ChatBot"),
        ("Thanks for your help!", "ChatBot"),
        
        # Analytical queries
        ("Compare and contrast machine learning and deep learning", "AnalystBot"),
        ("Why is Python more popular than Ruby for data science?", "AnalystBot"),
        ("Analyze the pros and cons of microservices architecture", "AnalystBot"),
    ]
    
    print("🧪 Testing 3-Bot Layer Routing\n")
    print("=" * 80)
    
    for query, expected_bot in test_queries:
        print(f"\n📝 Query: {query}")
        print(f"   Expected: {expected_bot}")
        
        # Create context
        context = BotContext(
            query=query,
            user_id="test_user",
            conversation_history=[]
        )
        
        # Route query
        routing_decision = await orchestrator.router.route(context)
        
        print(f"   Selected: {routing_decision.selected_bot.name}")
        print(f"   Confidence: {routing_decision.confidence:.2f}")
        print(f"   Scores: {', '.join([f'{name}: {score:.2f}' for name, score in routing_decision.all_scores])}")
        
        # Check if routing is correct
        if routing_decision.selected_bot.name == expected_bot:
            print("   ✅ CORRECT")
        else:
            print("   ❌ INCORRECT")
    
    print("\n" + "=" * 80)
    print("\n📊 Routing Statistics:")
    stats = orchestrator.router.get_routing_statistics()
    print(f"   Total routings: {stats['total_routings']}")
    print(f"   Bot usage: {stats['bot_usage']}")
    print(f"   Average confidence: {stats['avg_confidence']:.2f}")
    print(f"   Usage percentages:")
    for bot, pct in stats['bot_usage_percentage'].items():
        print(f"      {bot}: {pct:.1f}%")


async def test_bot_processing():
    """Test full bot processing (without intelligence layer)"""
    
    orchestrator = BotOrchestrator(intelligence_orchestrator=None)
    
    print("\n\n🧪 Testing Bot Processing (Direct Responses)\n")
    print("=" * 80)
    
    # Test simple queries that bots can handle directly
    simple_queries = [
        "Hello!",
        "Thanks!",
        "Good morning",
    ]
    
    for query in simple_queries:
        print(f"\n📝 Query: {query}")
        
        result = await orchestrator.process_query(
            query=query,
            user_id="test_user",
            conversation_history=[],
            max_tokens=500
        )
        
        print(f"   Bot: {result.bot_used} ({result.bot_type})")
        print(f"   Response: {result.final_response}")
        print(f"   Intelligence Layer Used: {result.intelligence_layer_used}")
        print(f"   Processing Time: {result.bot_processing_time:.4f}s")
    
    print("\n" + "=" * 80)


async def main():
    """Run all tests"""
    try:
        await test_bot_routing()
        await test_bot_processing()
        
        print("\n✅ All tests completed!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
