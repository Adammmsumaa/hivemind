"""
HiveMind - AI Agent Orchestration Platform
==========================================

A framework for managing multiple AI agents that collaborate
to accomplish complex tasks through intelligent task decomposition
and parallel execution.

Author: semanahaya21
License: MIT
"""

__version__ = "1.0.0"
__author__ = "semanahaya21"

from hivemind.core.orchestrator import Orchestrator
from hivemind.core.agent import Agent
from hivemind.core.task import Task, TaskStatus

__all__ = ["Orchestrator", "Agent", "Task", "TaskStatus"]
