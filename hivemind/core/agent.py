"""
Agent module - Base agent class and agent registry.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from datetime import datetime
import uuid
import time

from hivemind.core.task import Task, TaskResult, TaskStatus


@dataclass
class AgentMetrics:
    """Performance metrics for an agent."""
    tasks_completed: int = 0
    tasks_failed: int = 0
    total_tokens_used: int = 0
    total_duration: float = 0.0
    avg_duration: float = 0.0
    success_rate: float = 0.0
    
    def update(self, task: Task):
        """Update metrics based on completed task."""
        if task.status == TaskStatus.COMPLETED:
            self.tasks_completed += 1
            if task.result:
                self.total_tokens_used += task.result.token_usage
                if task.duration:
                    self.total_duration += task.duration
                    self.avg_duration = self.total_duration / self.tasks_completed
        elif task.status == TaskStatus.FAILED:
            self.tasks_failed += 1
        
        total = self.tasks_completed + self.tasks_failed
        self.success_rate = self.tasks_completed / total if total > 0 else 0.0


class Agent(ABC):
    """
    Base class for all AI agents in the HiveMind system.
    
    Agents are specialized workers that execute specific types of tasks.
    Each agent has capabilities, metrics, and can process tasks independently.
    """
    
    def __init__(
        self,
        name: str,
        capabilities: List[str],
        model: str = "default",
        max_concurrent: int = 1,
    ):
        self.id = str(uuid.uuid4())[:8]
        self.name = name
        self.capabilities = capabilities
        self.model = model
        self.max_concurrent = max_concurrent
        self.metrics = AgentMetrics()
        self.is_busy = False
        self.current_tasks: List[str] = []
        self.created_at = datetime.now()
        self._task_log: List[Dict] = []
    
    @abstractmethod
    def execute(self, task: Task) -> TaskResult:
        """
        Execute a task and return the result.
        
        Must be implemented by concrete agent classes.
        """
        pass
    
    @abstractmethod
    def can_handle(self, task: Task) -> bool:
        """
        Check if this agent can handle the given task.
        
        Must be implemented by concrete agent classes.
        """
        pass
    
    def process(self, task: Task) -> Task:
        """
        Process a task through its complete lifecycle.
        """
        log_entry = {
            "task_id": task.id,
            "agent": self.name,
            "started_at": datetime.now().isoformat(),
        }
        
        task.start(self.id)
        self.is_busy = True
        self.current_tasks.append(task.id)
        
        try:
            result = self.execute(task)
            task.complete(result)
            log_entry["status"] = "completed"
            log_entry["tokens"] = result.token_usage
        except Exception as e:
            task.fail(str(e))
            log_entry["status"] = "failed"
            log_entry["error"] = str(e)
        finally:
            self.is_busy = False
            if task.id in self.current_tasks:
                self.current_tasks.remove(task.id)
            self.metrics.update(task)
            log_entry["duration"] = task.duration
            self._task_log.append(log_entry)
        
        return task
    
    @property
    def utilization(self) -> float:
        """Current utilization percentage."""
        return len(self.current_tasks) / self.max_concurrent * 100
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize agent to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "type": self.__class__.__name__,
            "capabilities": self.capabilities,
            "model": self.model,
            "is_busy": self.is_busy,
            "tasks_completed": self.metrics.tasks_completed,
            "success_rate": f"{self.metrics.success_rate:.1%}",
            "avg_duration": f"{self.metrics.avg_duration:.2f}s",
            "total_tokens": self.metrics.total_tokens_used,
        }
    
    def __repr__(self):
        return f"Agent(name={self.name}, type={self.__class__.__name__}, busy={self.is_busy})"


class AgentRegistry:
    """
    Registry for managing available agents.
    
    Agents register themselves and the registry matches tasks
    to appropriate agents based on capabilities.
    """
    
    def __init__(self):
        self._agents: Dict[str, Agent] = {}
    
    def register(self, agent: Agent) -> str:
        """Register an agent and return its ID."""
        self._agents[agent.id] = agent
        return agent.id
    
    def unregister(self, agent_id: str):
        """Remove an agent from the registry."""
        self._agents.pop(agent_id, None)
    
    def find_agent(self, task: Task) -> Optional[Agent]:
        """Find the best available agent for a task."""
        candidates = [
            agent for agent in self._agents.values()
            if agent.can_handle(task) and len(agent.current_tasks) < agent.max_concurrent
        ]
        
        if not candidates:
            return None
        
        # Sort by success rate (descending)
        candidates.sort(key=lambda a: a.metrics.success_rate, reverse=True)
        return candidates[0]
    
    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """Get agent by ID."""
        return self._agents.get(agent_id)
    
    def get_all(self) -> List[Agent]:
        """Get all registered agents."""
        return list(self._agents.values())
    
    def get_by_capability(self, capability: str) -> List[Agent]:
        """Get agents with specific capability."""
        return [
            agent for agent in self._agents.values()
            if capability in agent.capabilities
        ]
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize registry to dictionary."""
        return {
            "total_agents": len(self._agents),
            "agents": [a.to_dict() for a in self._agents.values()],
        }
