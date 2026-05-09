"""
Task module - Defines tasks and their lifecycle.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from datetime import datetime
import uuid


class TaskStatus(Enum):
    """Task lifecycle states."""
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class TaskResult:
    """Result of a completed task."""
    output: Any
    artifacts: Dict[str, Any] = field(default_factory=dict)
    metrics: Dict[str, float] = field(default_factory=dict)
    token_usage: int = 0


@dataclass
class Task:
    """
    Represents a unit of work to be executed by an agent.
    
    Tasks can be decomposed into subtasks, enabling parallel
    execution across multiple agents.
    """
    description: str
    task_type: str = "general"
    priority: int = 1
    context: Dict[str, Any] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)
    
    # Auto-generated fields
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    assigned_agent: Optional[str] = None
    result: Optional[TaskResult] = None
    error: Optional[str] = None
    subtasks: List['Task'] = field(default_factory=list)
    parent_id: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    
    def start(self, agent_id: str):
        """Mark task as started by an agent."""
        self.status = TaskStatus.IN_PROGRESS
        self.assigned_agent = agent_id
        self.started_at = datetime.now()
    
    def complete(self, result: TaskResult):
        """Mark task as completed with result."""
        self.status = TaskStatus.COMPLETED
        self.result = result
        self.completed_at = datetime.now()
    
    def fail(self, error: str):
        """Mark task as failed."""
        self.status = TaskStatus.FAILED
        self.error = error
        self.completed_at = datetime.now()
    
    def cancel(self):
        """Cancel the task."""
        self.status = TaskStatus.CANCELLED
        self.completed_at = datetime.now()
    
    def can_retry(self) -> bool:
        """Check if task can be retried."""
        return self.retry_count < self.max_retries
    
    @property
    def duration(self) -> Optional[float]:
        """Task duration in seconds."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None
    
    @property
    def is_terminal(self) -> bool:
        """Check if task is in a final state."""
        return self.status in (TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize task to dictionary."""
        return {
            "id": self.id,
            "description": self.description,
            "type": self.task_type,
            "status": self.status.value,
            "priority": self.priority,
            "agent": self.assigned_agent,
            "duration": self.duration,
            "token_usage": self.result.token_usage if self.result else 0,
            "subtasks": len(self.subtasks),
        }
    
    def __repr__(self):
        return f"Task(id={self.id}, status={self.status.value}, desc='{self.description[:30]}...')"
