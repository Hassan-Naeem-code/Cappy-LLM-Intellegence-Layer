"""
Simple monitoring and metrics
"""

import json
import time
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict


@dataclass
class Metrics:
    """Simple metrics container"""

    total_queries: int = 0
    total_tokens: int = 0
    total_errors: int = 0
    query_times: list = field(default_factory=list)
    queries_by_user: Dict[str, int] = field(default_factory=lambda: defaultdict(int))

    def record_query(self, user_id: str, tokens: int, duration: float):
        """Record a query"""
        self.total_queries += 1
        self.total_tokens += tokens
        self.query_times.append(duration)
        self.queries_by_user[user_id] += 1

    def record_error(self):
        """Record an error"""
        self.total_errors += 1

    def get_stats(self) -> Dict[str, Any]:
        """Get current statistics"""
        avg_time = (
            sum(self.query_times) / len(self.query_times) if self.query_times else 0
        )
        avg_tokens = (
            self.total_tokens / self.total_queries if self.total_queries > 0 else 0
        )

        return {
            "total_queries": self.total_queries,
            "total_tokens": self.total_tokens,
            "total_errors": self.total_errors,
            "avg_query_time": round(avg_time, 3),
            "avg_tokens_per_query": round(avg_tokens, 1),
            "unique_users": len(self.queries_by_user),
            "timestamp": datetime.utcnow().isoformat(),
        }

    def save_to_file(self, filepath: str):
        """Save metrics to file"""
        with open(filepath, "w") as f:
            json.dump(self.get_stats(), f, indent=2)


# Global metrics instance
metrics = Metrics()
