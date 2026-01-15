from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import asyncio
import uuid
from datetime import datetime

from src.models.execution import Execution, ExecutionStatus
from src.core.vector_store import VectorStore


class BaseAgent(ABC):
    """Base class for all agents"""

    def __init__(self):
        self._vector_store = None
        self.execution_store: Dict[str, Execution] = {}

    @property
    def vector_store(self):
        """Lazy initialization of vector store"""
        if self._vector_store is None:
            self._vector_store = VectorStore()
        return self._vector_store

    @abstractmethod
    async def execute(
        self, execution_id: str, input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute the agent's main logic"""
        pass

    async def execute_async(self, execution_id: str, input_data: Dict[str, Any]):
        """Execute agent asynchronously with progress tracking"""
        try:
            # Update execution status to running
            await self._update_execution_status(execution_id, ExecutionStatus.RUNNING)

            # Execute the agent
            result = await self.execute(execution_id, input_data)

            # Update execution with results
            await self._update_execution_result(
                execution_id, result, ExecutionStatus.COMPLETED
            )

        except Exception as e:
            # Update execution with error
            await self._update_execution_error(
                execution_id, str(e), ExecutionStatus.FAILED
            )

    async def _update_execution_status(
        self, execution_id: str, status: ExecutionStatus
    ):
        """Update execution status"""
        if execution_id in self.execution_store:
            execution = self.execution_store[execution_id]
            execution.status = status
            if status == ExecutionStatus.RUNNING:
                execution.started_at = datetime.utcnow()
            elif status in [
                ExecutionStatus.COMPLETED,
                ExecutionStatus.FAILED,
                ExecutionStatus.CANCELLED,
            ]:
                execution.completed_at = datetime.utcnow()

    async def _update_execution_progress(self, execution_id: str, progress: float):
        """Update execution progress"""
        if execution_id in self.execution_store:
            self.execution_store[execution_id].progress = progress

    async def _update_execution_result(
        self, execution_id: str, result: Dict[str, Any], status: ExecutionStatus
    ):
        """Update execution with results"""
        if execution_id in self.execution_store:
            execution = self.execution_store[execution_id]
            execution.output_data = result
            execution.status = status
            execution.completed_at = datetime.utcnow()
            execution.progress = 100.0

    async def _update_execution_error(
        self, execution_id: str, error_message: str, status: ExecutionStatus
    ):
        """Update execution with error"""
        if execution_id in self.execution_store:
            execution = self.execution_store[execution_id]
            execution.error_message = error_message
            execution.status = status
            execution.completed_at = datetime.utcnow()
