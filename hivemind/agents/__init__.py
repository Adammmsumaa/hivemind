"""
Built-in agents for HiveMind.

These agents demonstrate the framework's capabilities with
simulated AI processing for demonstration purposes.
"""

import time
import random
from typing import Dict, Any

from hivemind.core.agent import Agent
from hivemind.core.task import Task, TaskResult


class ResearchAgent(Agent):
    """
    Agent specialized in research and information gathering.
    
    Capabilities: research, analysis, investigation, data gathering
    """
    
    def __init__(self, model: str = "mimo-v2.5-pro"):
        super().__init__(
            name="Researcher",
            capabilities=["research", "analysis", "investigation"],
            model=model,
            max_concurrent=3,
        )
    
    def can_handle(self, task: Task) -> bool:
        return task.task_type in ("research", "general")
    
    def execute(self, task: Task) -> TaskResult:
        """Simulate research task execution."""
        # Simulate AI processing time
        processing_time = random.uniform(0.5, 2.0)
        time.sleep(processing_time)
        
        # Simulate token usage
        tokens = random.randint(500, 2000)
        
        findings = [
            f"Found relevant information about: {task.description[:50]}",
            f"Analyzed {random.randint(3, 15)} data sources",
            f"Generated summary with {random.randint(85, 99)}% confidence",
        ]
        
        return TaskResult(
            output={
                "findings": findings,
                "sources_count": random.randint(3, 15),
                "confidence": random.uniform(0.85, 0.99),
            },
            token_usage=tokens,
            metrics={
                "processing_time": processing_time,
                "sources_analyzed": random.randint(3, 15),
            },
        )


class CoderAgent(Agent):
    """
    Agent specialized in code generation and implementation.
    
    Capabilities: coding, implementation, debugging, refactoring
    """
    
    def __init__(self, model: str = "mimo-v2.5-pro"):
        super().__init__(
            name="Coder",
            capabilities=["coding", "implementation", "debugging"],
            model=model,
            max_concurrent=3,
        )
    
    def can_handle(self, task: Task) -> bool:
        return task.task_type in ("coding", "general")
    
    def execute(self, task: Task) -> TaskResult:
        """Simulate code generation task."""
        processing_time = random.uniform(1.0, 3.0)
        time.sleep(processing_time)
        
        tokens = random.randint(1000, 4000)
        
        code_output = {
            "language": "python",
            "lines_generated": random.randint(50, 500),
            "files_created": random.randint(1, 5),
            "tests_included": random.choice([True, False]),
            "functions": random.randint(3, 15),
        }
        
        return TaskResult(
            output=code_output,
            token_usage=tokens,
            metrics={
                "processing_time": processing_time,
                "lines_of_code": code_output["lines_generated"],
            },
        )


class ReviewerAgent(Agent):
    """
    Agent specialized in code review and quality assurance.
    
    Capabilities: review, testing, validation, security analysis
    """
    
    def __init__(self, model: str = "mimo-v2.5-pro"):
        super().__init__(
            name="Reviewer",
            capabilities=["review", "testing", "validation"],
            model=model,
        )
    
    def can_handle(self, task: Task) -> bool:
        return task.task_type in ("review", "general")
    
    def execute(self, task: Task) -> TaskResult:
        """Simulate code review task."""
        processing_time = random.uniform(0.8, 2.5)
        time.sleep(processing_time)
        
        tokens = random.randint(800, 3000)
        
        issues_found = random.randint(0, 5)
        
        return TaskResult(
            output={
                "issues_found": issues_found,
                "severity_breakdown": {
                    "critical": random.randint(0, 1),
                    "warning": random.randint(0, 3),
                    "info": random.randint(0, 5),
                },
                "quality_score": random.uniform(70, 100),
                "recommendations": [
                    "Add error handling for edge cases",
                    "Improve function documentation",
                    "Consider adding unit tests",
                ][:random.randint(1, 3)],
            },
            token_usage=tokens,
            metrics={
                "processing_time": processing_time,
                "issues_found": issues_found,
            },
        )


class DeployerAgent(Agent):
    """
    Agent specialized in deployment and DevOps tasks.
    
    Capabilities: deployment, CI/CD, infrastructure, monitoring
    """
    
    def __init__(self, model: str = "mimo-v2.5-pro"):
        super().__init__(
            name="Deployer",
            capabilities=["deployment", "infrastructure", "monitoring"],
            model=model,
        )
    
    def can_handle(self, task: Task) -> bool:
        return task.task_type in ("deployment", "general")
    
    def execute(self, task: Task) -> TaskResult:
        """Simulate deployment task."""
        processing_time = random.uniform(1.5, 4.0)
        time.sleep(processing_time)
        
        tokens = random.randint(600, 2500)
        
        return TaskResult(
            output={
                "deployment_status": "success",
                "environment": random.choice(["staging", "production"]),
                "version": f"1.{random.randint(0, 9)}.{random.randint(0, 99)}",
                "health_check": "passing",
                "rollback_available": True,
            },
            token_usage=tokens,
            metrics={
                "processing_time": processing_time,
                "deploy_time": random.uniform(5, 30),
            },
        )


# Agent registry for easy instantiation
BUILTIN_AGENTS = {
    "researcher": ResearchAgent,
    "coder": CoderAgent,
    "reviewer": ReviewerAgent,
    "deployer": DeployerAgent,
}


def create_default_agents(model: str = "mimo-v2.5-pro"):
    """Create a set of default agents for the orchestrator."""
    return [cls(model=model) for cls in BUILTIN_AGENTS.values()]
