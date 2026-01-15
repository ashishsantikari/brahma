import sqlite3
import json
import asyncio
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager
from dateutil import parser

from src.models.execution import Execution, ExecutionStatus
from src.models.candidate import Candidate


class Database:
    """Simple SQLite database for storing execution and candidate data"""

    def __init__(self, db_path: str = "my_agents.db"):
        self.db_path = db_path
        self._create_tables()

    def _create_tables(self):
        """Create necessary database tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)

        # Create executions table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS executions (
                id TEXT PRIMARY KEY,
                agent_type TEXT,
                status TEXT,
                input_data JSON,
                output_data JSON,
                error_message TEXT,
                progress REAL,
                created_at TIMESTAMP,
                started_at TIMESTAMP,
                completed_at TIMESTAMP
            )
        """)

        # Create candidates table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS candidates (
                id TEXT PRIMARY KEY,
                name TEXT,
                email TEXT,
                phone TEXT,
                location TEXT,
                linkedin_url TEXT,
                github_url TEXT,
                portfolio_url TEXT,
                summary TEXT,
                skills JSON,
                experience_count INTEGER DEFAULT 0,
                education_count INTEGER DEFAULT 0,
                project_count INTEGER DEFAULT 0,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        """)

        conn.commit()
        conn.close()

    @asynccontextmanager
    async def get_connection(self):
        """Async context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    async def create_execution(self, execution_data: Dict[str, Any]) -> str:
        """Create a new execution record"""
        async with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO executions 
                   (id, agent_type, status, input_data, created_at) 
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    execution_data["id"],
                    execution_data["agent_type"],
                    execution_data["status"],
                    json.dumps(execution_data["input_data"]),
                    execution_data.get("created_at", datetime.utcnow().isoformat()),
                ),
            )
            conn.commit()
            return execution_data["id"]

    async def get_executions(self) -> List[Dict[str, Any]]:
        """Get all execution records"""
        async with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM executions ORDER BY created_at DESC")
            rows = cursor.fetchall()

            executions = []
            for row in rows:
                execution = dict(row)
                # Parse JSON fields if they exist
                try:
                    if execution["input_data"] and isinstance(
                        execution["input_data"], str
                    ):
                        execution["input_data"] = json.loads(execution["input_data"])
                    if execution["output_data"] and isinstance(
                        execution["output_data"], str
                    ):
                        execution["output_data"] = json.loads(execution["output_data"])
                except (json.JSONDecodeError, TypeError):
                    pass  # Keep original data if parsing fails
                executions.append(execution)
            return executions

    async def get_execution(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific execution by ID"""
        async with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM executions WHERE id = ?", (execution_id,))
            row = cursor.fetchone()
            if not row:
                return None

            execution = dict(row)
            # Parse JSON fields if they exist
            try:
                if execution["input_data"] and isinstance(execution["input_data"], str):
                    execution["input_data"] = json.loads(execution["input_data"])
                if execution["output_data"] and isinstance(
                    execution["output_data"], str
                ):
                    execution["output_data"] = json.loads(execution["output_data"])
            except (json.JSONDecodeError, TypeError):
                pass  # Keep original data if parsing fails

            return execution

    async def update_execution_status(
        self,
        execution_id: str,
        status: str,
        progress: float = None,
        output_data: Dict[str, Any] = None,
        error_message: str = None,
    ):
        """Update execution status and related fields"""
        async with self.get_connection() as conn:
            cursor = conn.cursor()

            # Build dynamic update query
            updates = ["status = ?"]
            values = [status]

            if progress is not None:
                updates.append("progress = ?")
                values.append(progress)

            if output_data is not None:
                updates.append("output_data = ?")
                values.append(json.dumps(output_data))

            if error_message is not None:
                updates.append("error_message = ?")
                values.append(error_message)

            # Add timestamp based on status
            if status in [
                ExecutionStatus.COMPLETED,
                ExecutionStatus.FAILED,
                ExecutionStatus.CANCELLED,
            ]:
                updates.append("completed_at = ?")
                values.append(datetime.utcnow().isoformat())
            elif status == ExecutionStatus.RUNNING:
                updates.append("started_at = ?")
                values.append(datetime.utcnow().isoformat())

            values.append(execution_id)  # Add execution_id for WHERE clause

            query = f"UPDATE executions SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, values)
            conn.commit()

    async def create_candidate(self, candidate_data: Dict[str, Any]) -> str:
        """Create a new candidate record"""
        async with self.get_connection() as conn:
            cursor = conn.cursor()
            candidate_id = candidate_data["id"]

            cursor.execute(
                """INSERT INTO candidates 
                   (id, name, email, phone, location, linkedin_url, github_url, 
                    portfolio_url, summary, skills, created_at, updated_at) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    candidate_id,
                    candidate_data.get("name"),
                    candidate_data.get("email"),
                    candidate_data.get("phone"),
                    candidate_data.get("location"),
                    candidate_data.get("linkedin_url"),
                    candidate_data.get("github_url"),
                    candidate_data.get("portfolio_url"),
                    candidate_data.get("summary"),
                    json.dumps(candidate_data.get("skills", [])),
                    datetime.utcnow().isoformat(),
                    datetime.utcnow().isoformat(),
                ),
            )
            conn.commit()
            return candidate_id

    async def get_candidates(self) -> List[Dict[str, Any]]:
        """Get all candidate records"""
        async with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM candidates ORDER BY created_at DESC")
            rows = cursor.fetchall()

            candidates = []
            for row in rows:
                candidate = dict(row)
                # Parse datetime strings back to datetime objects and JSON fields
                try:
                    if candidate["created_at"]:
                        candidate["created_at"] = parser.parse(candidate["created_at"])
                    if candidate["updated_at"]:
                        candidate["updated_at"] = parser.parse(candidate["updated_at"])
                    # Parse skills JSON string back to list
                    if candidate["skills"] and isinstance(candidate["skills"], str):
                        candidate["skills"] = json.loads(candidate["skills"])
                except Exception:
                    pass  # Keep original format if parsing fails
                candidates.append(candidate)
            return candidates

    async def get_candidate(self, candidate_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific candidate by ID"""
        async with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM candidates WHERE id = ?", (candidate_id,))
            row = cursor.fetchone()
            if not row:
                return None

            candidate = dict(row)
            # Parse datetime strings back to datetime objects and JSON fields
            try:
                if candidate["created_at"]:
                    candidate["created_at"] = parser.parse(candidate["created_at"])
                if candidate["updated_at"]:
                    candidate["updated_at"] = parser.parse(candidate["updated_at"])
                # Parse skills JSON string back to list
                if candidate["skills"] and isinstance(candidate["skills"], str):
                    candidate["skills"] = json.loads(candidate["skills"])
            except Exception:
                pass  # Keep original format if parsing fails

            return candidate

    async def update_candidate(self, candidate_id: str, updates: Dict[str, Any]):
        """Update candidate information"""
        async with self.get_connection() as conn:
            cursor = conn.cursor()

            if not updates:
                return

            # Build dynamic update query
            update_fields = []
            values = []

            for field, value in updates.items():
                if field == "skills":
                    value = json.dumps(value)  # Convert list to JSON
                update_fields.append(f"{field} = ?")
                values.append(value)

            values.append(datetime.utcnow().isoformat())  # updated_at
            update_fields.append("updated_at = ?")

            query = f"UPDATE candidates SET {', '.join(update_fields)} WHERE id = ?"
            cursor.execute(query, values + [candidate_id])
            conn.commit()

    async def delete_candidate(self, candidate_id: str):
        """Delete a candidate by ID"""
        async with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))
            conn.commit()


# Global database instance
db = Database()
