"""
Orchestrator module - The brain of HiveMind.

Manages task decomposition, agent assignment, and result aggregation.
"""

from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
import json
import sys

from hivemind.core.task import Task, TaskResult, TaskStatus
from hivemind.core.agent import Agent, AgentRegistry


@dataclass
class OrchestratorConfig:
    """Configuration for the orchestrator."""
    max_parallel_tasks: int = 4
    task_timeout: int = 300  # seconds
    retry_failed: bool = True
    log_level: str = "info"
    output_format: str = "text"  # text or json


class TaskDecomposer:
    """
    Decomposes complex tasks into smaller, parallelizable subtasks.
    
    Uses AI reasoning to break down tasks based on:
    - Task complexity
    - Available agent capabilities
    - Dependency relationships
    """
    
    def __init__(self, model: str = "default"):
        self.model = model
        self._templates: Dict[str, Callable] = {}
    
    def register_template(self, task_type: str, decomposer: Callable):
        """Register a decomposition template for a task type."""
        self._templates[task_type] = decomposer
    
    def decompose(self, task: Task, available_capabilities: List[str]) -> List[Task]:
        """
        Decompose a task into subtasks.
        
        If a template exists for the task type, use it.
        Otherwise, apply generic decomposition logic.
        """
        if task.task_type in self._templates:
            return self._templates[task.task_type](task, available_capabilities)
        
        return self._generic_decompose(task, available_capabilities)
    
    def _generic_decompose(self, task: Task, capabilities: List[str]) -> List[Task]:
        """Generic task decomposition based on keywords and capabilities."""
        subtasks = []
        desc_lower = task.description.lower()
        
        # Research component
        if any(kw in desc_lower for kw in ["research", "analyze", "investigate", "study"]):
            subtasks.append(Task(
                description=f"Research and gather information: {task.description}",
                task_type="research",
                priority=2,
                parent_id=task.id,
                context=task.context.copy(),
            ))
        
        # Code component
        if any(kw in desc_lower for kw in ["code", "build", "implement", "develop", "create"]):
            subtasks.append(Task(
                description=f"Implement code solution: {task.description}",
                task_type="coding",
                priority=1,
                parent_id=task.id,
                context=task.context.copy(),
            ))
        
        # Review component
        if any(kw in desc_lower for kw in ["review", "test", "validate", "check"]):
            subtasks.append(Task(
                description=f"Review and validate: {task.description}",
                task_type="review",
                priority=2,
                parent_id=task.id,
                context=task.context.copy(),
            ))
        
        # Deploy component
        if any(kw in desc_lower for kw in ["deploy", "publish", "release", "ship"]):
            subtasks.append(Task(
                description=f"Deploy and publish: {task.description}",
                task_type="deployment",
                priority=3,
                parent_id=task.id,
                context=task.context.copy(),
            ))
        
        # If no specific decomposition, create a general task
        if not subtasks:
            subtasks.append(Task(
                description=task.description,
                task_type="general",
                priority=task.priority,
                parent_id=task.id,
                context=task.context.copy(),
            ))
        
        return subtasks


class Orchestrator:
    """
    The central orchestrator of the HiveMind system.
    
    Responsibilities:
    - Receives complex tasks from users
    - Decomposes tasks into subtasks
    - Assigns subtasks to appropriate agents
    - Manages parallel execution
    - Aggregates results
    - Provides real-time status updates
    """
    
    def __init__(self, config: Optional[OrchestratorConfig] = None):
        self.config = config or OrchestratorConfig()
        self.registry = AgentRegistry()
        self.decomposer = TaskDecomposer()
        self._task_queue: List[Task] = []
        self._completed_tasks: List[Task] = []
        self._execution_log: List[Dict] = []
        self._start_time: Optional[datetime] = None
        self._total_tokens: int = 0
    
    def register_agent(self, agent: Agent) -> str:
        """Register an agent with the orchestrator."""
        agent_id = self.registry.register(agent)
        self._log(f"Registered agent: {agent.name} ({agent.__class__.__name__})")
        return agent_id
    
    def submit(self, description: str, task_type: str = "auto", **kwargs) -> Task:
        """Submit a new task to the orchestrator."""
        task = Task(
            description=description,
            task_type=task_type,
            **kwargs,
        )
        self._task_queue.append(task)
        self._log(f"Task submitted: {task.id} - {description[:50]}...")
        return task
    
    def execute(self, task: Optional[Task] = None) -> Dict[str, Any]:
        """
        Execute tasks in the queue or a specific task.
        
        Returns execution summary with results and metrics.
        """
        self._start_time = datetime.now()
        
        if task:
            tasks_to_process = [task]
        else:
            tasks_to_process = list(self._task_queue)
        
        if not tasks_to_process:
            return {"status": "no_tasks", "message": "No tasks to execute"}
        
        self._log(f"Starting execution of {len(tasks_to_process)} task(s)")
        
        # Decompose tasks
        all_subtasks = []
        for t in tasks_to_process:
            capabilities = [cap for agent in self.registry.get_all() for cap in agent.capabilities]
            subtasks = self.decomposer.decompose(t, capabilities)
            t.subtasks = subtasks
            all_subtasks.extend(subtasks)
            self._log(f"Decomposed task {t.id} into {len(subtasks)} subtask(s)")
        
        # Execute subtasks in parallel
        results = self._execute_parallel(all_subtasks)
        
        # Aggregate results
        summary = self._build_summary(tasks_to_process, results)
        
        # Clear queue
        self._task_queue.clear()
        
        return summary
    
    def _execute_parallel(self, tasks: List[Task]) -> List[Task]:
        """Execute tasks in parallel using thread pool."""
        results = []
        
        with ThreadPoolExecutor(max_workers=self.config.max_parallel_tasks) as executor:
            future_to_task = {}
            
            for task in tasks:
                agent = self.registry.find_agent(task)
                if agent:
                    future = executor.submit(agent.process, task)
                    future_to_task[future] = task
                else:
                    task.fail("No suitable agent available")
                    results.append(task)
                    self._log(f"No agent for task {task.id}")
            
            for future in as_completed(future_to_task, timeout=self.config.task_timeout):
                task = future_to_task[future]
                try:
                    completed_task = future.result()
                    results.append(completed_task)
                    
                    if completed_task.status == TaskStatus.COMPLETED:
                        self._log(
                            f"✓ Task {completed_task.id} completed by "
                            f"{self.registry.get_agent(completed_task.assigned_agent).name} "
                            f"in {completed_task.duration:.2f}s"
                        )
                        if completed_task.result:
                            self._total_tokens += completed_task.result.token_usage
                    else:
                        self._log(f"✗ Task {completed_task.id} failed: {completed_task.error}")
                        
                except Exception as e:
                    task.fail(str(e))
                    results.append(task)
                    self._log(f"✗ Task {task.id} exception: {e}")
        
        return results
    
    def _build_summary(self, original_tasks: List[Task], results: List[Task]) -> Dict[str, Any]:
        """Build execution summary."""
        completed = [t for t in results if t.status == TaskStatus.COMPLETED]
        failed = [t for t in results if t.status == TaskStatus.FAILED]
        
        duration = (datetime.now() - self._start_time).total_seconds() if self._start_time else 0
        
        return {
            "status": "completed" if not failed else "partial",
            "tasks_total": len(results),
            "tasks_completed": len(completed),
            "tasks_failed": len(failed),
            "total_duration": f"{duration:.2f}s",
            "total_tokens": self._total_tokens,
            "agents_used": len(set(t.assigned_agent for t in results if t.assigned_agent)),
            "results": [t.to_dict() for t in results],
            "agent_metrics": self.registry.to_dict(),
            "execution_log": self._execution_log,
        }
    
    def _log(self, message: str):
        """Log an execution event."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "message": message,
        }
        self._execution_log.append(entry)
        
        if self.config.log_level in ("info", "debug"):
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] {message}")
    
    def status(self) -> Dict[str, Any]:
        """Get current orchestrator status."""
        return {
            "queued_tasks": len(self._task_queue),
            "completed_tasks": len(self._completed_tasks),
            "total_tokens": self._total_tokens,
            "agents": self.registry.to_dict(),
        }
