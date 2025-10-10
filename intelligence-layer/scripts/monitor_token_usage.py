"""
Token Usage Monitoring Script for Production

This script monitors and reports on token usage across users.
Run with: python scripts/monitor_token_usage.py
"""

import asyncio
import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.config import config
from core.processors.token_optimizer import TokenOptimizer


class TokenUsageMonitor:
    """Monitor and track token usage across the system"""

    def __init__(self):
        """Initialize monitor"""
        self.optimizer = TokenOptimizer(config)
        self.usage_log_path = Path("logs/token_usage.json")
        self.usage_log_path.parent.mkdir(parents=True, exist_ok=True)

        # Load existing usage data
        self.usage_data = self._load_usage_data()

        print("=" * 70)
        print("CAPPY INTELLIGENCE LAYER - TOKEN USAGE MONITOR")
        print("=" * 70)
        print()

    def _load_usage_data(self):
        """Load usage data from file"""
        if self.usage_log_path.exists():
            with open(self.usage_log_path, "r") as f:
                return json.load(f)
        return {"users": {}, "daily_totals": {}, "hourly_stats": []}

    def _save_usage_data(self):
        """Save usage data to file"""
        with open(self.usage_log_path, "w") as f:
            json.dump(self.usage_data, f, indent=2)

    def log_query(self, user_id: str, query: str, response: str, tokens_used: int):
        """Log a query and its token usage"""
        today = datetime.utcnow().date().isoformat()
        hour = datetime.utcnow().hour

        # Initialize user if not exists
        if user_id not in self.usage_data["users"]:
            self.usage_data["users"][user_id] = {
                "total_tokens": 0,
                "query_count": 0,
                "daily_usage": {},
            }

        # Initialize day if not exists
        if today not in self.usage_data["users"][user_id]["daily_usage"]:
            self.usage_data["users"][user_id]["daily_usage"][today] = {
                "tokens": 0,
                "queries": 0,
            }

        # Update user stats
        self.usage_data["users"][user_id]["total_tokens"] += tokens_used
        self.usage_data["users"][user_id]["query_count"] += 1
        self.usage_data["users"][user_id]["daily_usage"][today]["tokens"] += tokens_used
        self.usage_data["users"][user_id]["daily_usage"][today]["queries"] += 1

        # Update daily totals
        if today not in self.usage_data["daily_totals"]:
            self.usage_data["daily_totals"][today] = {
                "tokens": 0,
                "queries": 0,
                "users": set(),
            }

        self.usage_data["daily_totals"][today]["tokens"] += tokens_used
        self.usage_data["daily_totals"][today]["queries"] += 1

        # Hourly stats
        self.usage_data["hourly_stats"].append(
            {
                "timestamp": datetime.utcnow().isoformat(),
                "hour": hour,
                "user_id": user_id,
                "tokens": tokens_used,
            }
        )

        # Keep only last 1000 hourly stats
        if len(self.usage_data["hourly_stats"]) > 1000:
            self.usage_data["hourly_stats"] = self.usage_data["hourly_stats"][-1000:]

        self._save_usage_data()

    def get_user_stats(self, user_id: str) -> dict:
        """Get statistics for a specific user"""
        if user_id not in self.usage_data["users"]:
            return {
                "user_id": user_id,
                "total_tokens": 0,
                "query_count": 0,
                "daily_usage": {},
            }

        user_data = self.usage_data["users"][user_id]
        today = datetime.utcnow().date().isoformat()

        # Get today's usage
        today_usage = user_data["daily_usage"].get(today, {"tokens": 0, "queries": 0})

        # Calculate daily stats
        daily_limit = config.get("tokens", {}).get("daily_limit", 1000)
        today_tokens = today_usage["tokens"]

        return {
            "user_id": user_id,
            "total_tokens": user_data["total_tokens"],
            "total_queries": user_data["query_count"],
            "today_tokens": today_tokens,
            "today_queries": today_usage["queries"],
            "daily_limit": daily_limit,
            "tokens_remaining": max(0, daily_limit - today_tokens),
            "usage_percentage": round(
                (today_tokens / daily_limit * 100) if daily_limit > 0 else 0, 2
            ),
            "can_query": today_tokens < daily_limit,
        }

    def get_system_stats(self) -> dict:
        """Get overall system statistics"""
        today = datetime.utcnow().date().isoformat()

        # Get today's totals
        today_data = self.usage_data["daily_totals"].get(
            today, {"tokens": 0, "queries": 0}
        )

        # Calculate active users
        active_users_today = sum(
            1
            for user_id, user_data in self.usage_data["users"].items()
            if today in user_data["daily_usage"]
        )

        # Calculate total users
        total_users = len(self.usage_data["users"])

        return {
            "total_users": total_users,
            "active_users_today": active_users_today,
            "today_total_tokens": today_data["tokens"],
            "today_total_queries": today_data["queries"],
            "avg_tokens_per_query": (
                today_data["tokens"] / today_data["queries"]
                if today_data["queries"] > 0
                else 0
            ),
        }

    def get_top_users(self, n: int = 10, period: str = "all") -> list:
        """Get top users by token usage"""
        today = datetime.utcnow().date().isoformat()

        user_stats = []
        for user_id, user_data in self.usage_data["users"].items():
            if period == "today":
                tokens = user_data["daily_usage"].get(today, {}).get("tokens", 0)
            else:
                tokens = user_data["total_tokens"]

            user_stats.append(
                {
                    "user_id": user_id,
                    "tokens": tokens,
                    "queries": user_data["query_count"],
                }
            )

        # Sort by tokens
        user_stats.sort(key=lambda x: x["tokens"], reverse=True)

        return user_stats[:n]

    def generate_report(self):
        """Generate comprehensive usage report"""
        print("\n" + "=" * 70)
        print("TOKEN USAGE REPORT")
        print("=" * 70)
        print()

        # System stats
        system_stats = self.get_system_stats()
        print("System Overview:")
        print(f"  Total Users:        {system_stats['total_users']}")
        print(f"  Active Today:       {system_stats['active_users_today']}")
        print(f"  Today's Tokens:     {system_stats['today_total_tokens']}")
        print(f"  Today's Queries:    {system_stats['today_total_queries']}")
        print(f"  Avg Tokens/Query:   {system_stats['avg_tokens_per_query']:.1f}")
        print()

        # Top users today
        print("Top Users Today:")
        top_today = self.get_top_users(n=5, period="today")
        for i, user in enumerate(top_today, 1):
            print(
                f"  {i}. {user['user_id']}: {user['tokens']} tokens ({user['queries']} queries)"
            )
        print()

        # Top users all-time
        print("Top Users All-Time:")
        top_all = self.get_top_users(n=5, period="all")
        for i, user in enumerate(top_all, 1):
            print(
                f"  {i}. {user['user_id']}: {user['tokens']} tokens ({user['queries']} queries)"
            )
        print()

        # Daily limit analysis
        daily_limit = config.get("tokens", {}).get("daily_limit", 1000)
        users_at_limit = 0
        users_near_limit = 0

        for user_id in self.usage_data["users"].keys():
            stats = self.get_user_stats(user_id)
            if stats["today_tokens"] >= daily_limit:
                users_at_limit += 1
            elif stats["today_tokens"] >= daily_limit * 0.8:
                users_near_limit += 1

        print("Daily Limit Status:")
        print(f"  Daily Limit:        {daily_limit} tokens/user")
        print(f"  Users at Limit:     {users_at_limit}")
        print(f"  Users Near Limit:   {users_near_limit} (>80%)")
        print()

        print("=" * 70)


def simulate_usage():
    """Simulate some usage for demonstration"""
    monitor = TokenUsageMonitor()

    # Simulate some queries
    test_queries = [
        ("user1", "What is machine learning?", "ML is a subset of AI..."),
        ("user1", "Explain neural networks", "Neural networks are..."),
        ("user2", "What is Python?", "Python is a programming language..."),
        ("user3", "Explain AI", "AI stands for..."),
        (
            "user2",
            "How does deep learning work?",
            "Deep learning uses neural networks...",
        ),
    ]

    print("Simulating usage...")
    for user_id, query, response in test_queries:
        tokens = monitor.optimizer.count_tokens(query + " " + response)
        monitor.log_query(user_id, query, response, tokens)
        print(f"  Logged: {user_id} - {tokens} tokens")

    print("\nUsage simulated successfully!")

    # Generate report
    monitor.generate_report()

    # Show individual user stats
    print("\nIndividual User Statistics:")
    print("-" * 70)
    for user_id in ["user1", "user2", "user3"]:
        stats = monitor.get_user_stats(user_id)
        print(f"\n{user_id}:")
        print(
            f"  Today: {stats['today_tokens']}/{stats['daily_limit']} tokens ({stats['usage_percentage']}%)"
        )
        print(f"  Remaining: {stats['tokens_remaining']} tokens")
        print(
            f"  Can Query: {'✅ Yes' if stats['can_query'] else '❌ No (limit reached)'}"
        )


if __name__ == "__main__":
    try:
        simulate_usage()
    except KeyboardInterrupt:
        print("\n\nMonitoring stopped.")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback

        traceback.print_exc()
