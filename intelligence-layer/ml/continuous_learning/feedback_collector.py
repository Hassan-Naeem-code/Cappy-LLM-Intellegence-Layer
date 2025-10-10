"""
Feedback Collection System

Collects user feedback, query-response pairs, and performance metrics
for continuous learning and model improvement.

Features:
- User feedback collection (thumbs up/down, ratings, corrections)
- Query-response pair logging
- Performance metrics tracking
- Data export for retraining
- Privacy-aware storage

Author: Cappy Intelligence Layer
Version: 1.0
"""

import json
import logging
import sqlite3
from dataclasses import asdict, dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)


class FeedbackType(Enum):
    """Types of user feedback"""

    THUMBS_UP = "thumbs_up"
    THUMBS_DOWN = "thumbs_down"
    RATING = "rating"  # 1-5 stars
    CORRECTION = "correction"  # User-provided correction
    REPORT = "report"  # Issue report
    PREFERENCE = "preference"  # User preference


@dataclass
class FeedbackEntry:
    """Container for a feedback entry"""

    feedback_id: str
    timestamp: str
    query: str
    response: str
    feedback_type: str
    feedback_value: Any  # True/False for thumbs, 1-5 for rating, text for correction
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None


class FeedbackCollector:
    """Collects and stores user feedback for continuous learning"""

    def __init__(
        self, storage_path: str = "data/feedback.db", enable_privacy_mode: bool = True
    ):
        """
        Initialize feedback collector.

        Args:
            storage_path: Path to SQLite database for storing feedback
            enable_privacy_mode: If True, anonymize user data
        """
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.enable_privacy_mode = enable_privacy_mode

        # Initialize database
        self._init_database()

        logger.info(f"FeedbackCollector initialized (storage: {storage_path})")

    def _init_database(self):
        """Initialize SQLite database schema"""
        conn = sqlite3.connect(self.storage_path)
        cursor = conn.cursor()

        # Create feedback table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS feedback (
                feedback_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                query TEXT NOT NULL,
                response TEXT NOT NULL,
                feedback_type TEXT NOT NULL,
                feedback_value TEXT,
                user_id TEXT,
                session_id TEXT,
                context TEXT,
                metadata TEXT
            )
        """
        )

        # Create metrics table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS metrics (
                metric_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                metric_name TEXT NOT NULL,
                metric_value REAL NOT NULL,
                context TEXT
            )
        """
        )

        # Create query_logs table for retraining
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS query_logs (
                log_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                query TEXT NOT NULL,
                response TEXT NOT NULL,
                user_id TEXT,
                session_id TEXT,
                success BOOLEAN,
                metadata TEXT
            )
        """
        )

        conn.commit()
        conn.close()

        logger.info("Database schema initialized")

    def add_feedback(
        self,
        query: str,
        response: str,
        feedback_type: FeedbackType,
        feedback_value: Any,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Add user feedback.

        Args:
            query: Original query
            response: System response
            feedback_type: Type of feedback
            feedback_value: Feedback value (varies by type)
            user_id: Optional user identifier
            session_id: Optional session identifier
            context: Optional context information
            metadata: Optional metadata

        Returns:
            Feedback ID
        """
        # Generate feedback ID
        feedback_id = f"fb_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"

        # Anonymize if privacy mode enabled
        if self.enable_privacy_mode:
            user_id = self._anonymize_user_id(user_id) if user_id else None

        # Create feedback entry
        entry = FeedbackEntry(
            feedback_id=feedback_id,
            timestamp=datetime.now().isoformat(),
            query=query,
            response=response,
            feedback_type=feedback_type.value,
            feedback_value=feedback_value,
            user_id=user_id,
            session_id=session_id,
            context=context,
            metadata=metadata,
        )

        # Store in database
        self._store_feedback(entry)

        logger.info(f"Feedback added: {feedback_id} ({feedback_type.value})")

        return feedback_id

    def log_query(
        self,
        query: str,
        response: str,
        success: bool = True,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Log query-response pair for retraining.

        Args:
            query: User query
            response: System response
            success: Whether query was successful
            user_id: Optional user identifier
            session_id: Optional session identifier
            metadata: Optional metadata

        Returns:
            Log ID
        """
        log_id = f"log_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"

        # Anonymize if privacy mode enabled
        if self.enable_privacy_mode:
            user_id = self._anonymize_user_id(user_id) if user_id else None

        conn = sqlite3.connect(self.storage_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO query_logs
            (log_id, timestamp, query, response, user_id, session_id, success, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                log_id,
                datetime.now().isoformat(),
                query,
                response,
                user_id,
                session_id,
                success,
                json.dumps(metadata) if metadata else None,
            ),
        )

        conn.commit()
        conn.close()

        return log_id

    def record_metric(
        self,
        metric_name: str,
        metric_value: float,
        context: Optional[Dict[str, Any]] = None,
    ):
        """
        Record performance metric.

        Args:
            metric_name: Name of metric (e.g., 'response_time', 'accuracy')
            metric_value: Metric value
            context: Optional context information
        """
        metric_id = f"metric_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"

        conn = sqlite3.connect(self.storage_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO metrics
            (metric_id, timestamp, metric_name, metric_value, context)
            VALUES (?, ?, ?, ?, ?)
        """,
            (
                metric_id,
                datetime.now().isoformat(),
                metric_name,
                metric_value,
                json.dumps(context) if context else None,
            ),
        )

        conn.commit()
        conn.close()

    def get_feedback(
        self,
        feedback_type: Optional[FeedbackType] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 100,
    ) -> List[FeedbackEntry]:
        """
        Retrieve feedback entries.

        Args:
            feedback_type: Filter by feedback type
            start_date: Filter by start date (ISO format)
            end_date: Filter by end date (ISO format)
            limit: Maximum number of entries to return

        Returns:
            List of feedback entries
        """
        conn = sqlite3.connect(self.storage_path)
        cursor = conn.cursor()

        query = "SELECT * FROM feedback WHERE 1=1"
        params = []

        if feedback_type:
            query += " AND feedback_type = ?"
            params.append(feedback_type.value)

        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date)

        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date)

        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        # Convert to FeedbackEntry objects
        entries = []
        for row in rows:
            entry = FeedbackEntry(
                feedback_id=row[0],
                timestamp=row[1],
                query=row[2],
                response=row[3],
                feedback_type=row[4],
                feedback_value=json.loads(row[5]) if row[5] else None,
                user_id=row[6],
                session_id=row[7],
                context=json.loads(row[8]) if row[8] else None,
                metadata=json.loads(row[9]) if row[9] else None,
            )
            entries.append(entry)

        return entries

    def get_training_data(
        self,
        include_positive_only: bool = False,
        min_rating: Optional[int] = None,
        limit: int = 1000,
    ) -> List[Dict[str, str]]:
        """
        Get query-response pairs for retraining.

        Args:
            include_positive_only: Only include positively-rated responses
            min_rating: Minimum rating threshold (1-5)
            limit: Maximum number of pairs to return

        Returns:
            List of {query, response} dicts
        """
        conn = sqlite3.connect(self.storage_path)
        cursor = conn.cursor()

        if include_positive_only or min_rating:
            # Get from feedback table (filtered)
            query = """
                SELECT DISTINCT query, response, feedback_type, feedback_value
                FROM feedback
                WHERE 1=1
            """
            params = []

            if include_positive_only:
                query += " AND (feedback_type = ? OR (feedback_type = ? AND CAST(feedback_value AS INTEGER) >= ?))"
                params.extend(["thumbs_up", "rating", min_rating or 4])

            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            rows = cursor.fetchall()

            training_data = [{"query": row[0], "response": row[1]} for row in rows]
        else:
            # Get from query logs
            cursor.execute(
                """
                SELECT query, response
                FROM query_logs
                WHERE success = 1
                ORDER BY timestamp DESC
                LIMIT ?
            """,
                (limit,),
            )
            rows = cursor.fetchall()

            training_data = [{"query": row[0], "response": row[1]} for row in rows]

        conn.close()

        logger.info(f"Retrieved {len(training_data)} training pairs")

        return training_data

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get feedback statistics.

        Returns:
            Dictionary with statistics
        """
        conn = sqlite3.connect(self.storage_path)
        cursor = conn.cursor()

        stats = {}

        # Total feedback count
        cursor.execute("SELECT COUNT(*) FROM feedback")
        stats["total_feedback"] = cursor.fetchone()[0]

        # Feedback by type
        cursor.execute(
            """
            SELECT feedback_type, COUNT(*)
            FROM feedback
            GROUP BY feedback_type
        """
        )
        stats["by_type"] = dict(cursor.fetchall())

        # Average rating
        cursor.execute(
            """
            SELECT AVG(CAST(feedback_value AS REAL))
            FROM feedback
            WHERE feedback_type = 'rating'
        """
        )
        avg_rating = cursor.fetchone()[0]
        stats["average_rating"] = float(avg_rating) if avg_rating else 0.0

        # Total queries logged
        cursor.execute("SELECT COUNT(*) FROM query_logs")
        stats["total_queries"] = cursor.fetchone()[0]

        # Success rate
        cursor.execute(
            """
            SELECT
                SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) * 1.0 / COUNT(*) * 100
            FROM query_logs
        """
        )
        success_rate = cursor.fetchone()[0]
        stats["success_rate"] = float(success_rate) if success_rate else 0.0

        conn.close()

        return stats

    def export_for_retraining(self, output_path: str, format: str = "jsonl"):
        """
        Export data for retraining.

        Args:
            output_path: Path to export file
            format: Export format ('jsonl', 'json', 'csv')
        """
        training_data = self.get_training_data(include_positive_only=True, limit=10000)

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if format == "jsonl":
            with open(output_path, "w") as f:
                for item in training_data:
                    f.write(json.dumps(item) + "\n")
        elif format == "json":
            with open(output_path, "w") as f:
                json.dump(training_data, f, indent=2)
        elif format == "csv":
            import csv

            with open(output_path, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=["query", "response"])
                writer.writeheader()
                writer.writerows(training_data)

        logger.info(f"Exported {len(training_data)} samples to {output_path}")

    def _store_feedback(self, entry: FeedbackEntry):
        """Store feedback entry in database"""
        conn = sqlite3.connect(self.storage_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO feedback
            (feedback_id, timestamp, query, response, feedback_type,
             feedback_value, user_id, session_id, context, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                entry.feedback_id,
                entry.timestamp,
                entry.query,
                entry.response,
                entry.feedback_type,
                json.dumps(entry.feedback_value),
                entry.user_id,
                entry.session_id,
                json.dumps(entry.context) if entry.context else None,
                json.dumps(entry.metadata) if entry.metadata else None,
            ),
        )

        conn.commit()
        conn.close()

    def _anonymize_user_id(self, user_id: str) -> str:
        """Anonymize user ID for privacy"""
        import hashlib

        return hashlib.sha256(user_id.encode()).hexdigest()[:16]


def create_feedback_collector(
    storage_path: str = "data/feedback.db", enable_privacy_mode: bool = True
) -> FeedbackCollector:
    """
    Factory function to create feedback collector.

    Args:
        storage_path: Path to feedback database
        enable_privacy_mode: Enable privacy mode

    Returns:
        FeedbackCollector instance
    """
    return FeedbackCollector(storage_path, enable_privacy_mode)
