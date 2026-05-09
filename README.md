# 🧠 HiveMind — AI Agent Orchestration Platform

<p align="center">
  <strong>Manage multiple AI agents working in parallel to accomplish complex tasks</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/model-MiMo%20V2.5-purple.svg" alt="MiMo V2.5">
  <img src="https://img.shields.io/badge/agents-4-orange.svg" alt="4 Agents">
</p>

---

## 📖 Overview

HiveMind is an AI agent orchestration platform that enables multiple specialized AI agents to collaborate on complex tasks. Instead of relying on a single AI model, HiveMind decomposes tasks into subtasks and distributes them across parallel workers for faster, more efficient execution.

### Key Features

- **🔄 Parallel Execution** — Multiple agents work simultaneously
- **🧠 Intelligent Task Decomposition** — Complex tasks auto-split into subtasks
- **📊 Real-time Monitoring** — Track agent performance and token usage
- **🔌 Plugin Architecture** — Easy to add custom agents
- **📝 Execution Logging** — Complete audit trail of all operations

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User Request                         │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                     Orchestrator                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │    Task      │  │   Agent     │  │   Result    │         │
│  │ Decomposer   │  │  Registry   │  │ Aggregator  │         │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘         │
└─────────┼────────────────┼────────────────┼─────────────────┘
          │                │                │
          ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────┐
│                    Agent Worker Pool                         │
│                                                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │Researcher│ │  Coder   │ │ Reviewer │ │Deployer  │      │
│  │ Agent    │ │  Agent   │ │  Agent   │ │ Agent    │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Installation

```bash
git clone https://github.com/Adammmsumaa/hivemind.git
cd hivemind
```

### Run Demo

```bash
python demo.py
```

### Use as Module

```python
from hivemind import Orchestrator
from hivemind.agents import create_default_agents

# Initialize orchestrator
orchestrator = Orchestrator()

# Register agents
for agent in create_default_agents(model="mimo-v2.5-pro"):
    orchestrator.register_agent(agent)

# Submit and execute tasks
orchestrator.submit("Build a REST API for user management")
orchestrator.submit("Write unit tests for authentication module")
orchestrator.submit("Deploy to staging environment")

results = orchestrator.execute()
print(f"Completed: {results['tasks_completed']}/{results['tasks_total']}")
print(f"Tokens used: {results['total_tokens']:,}")
```

### CLI Usage

```bash
# Execute a single task
python -m hivemind run "Build a web scraper for price monitoring"

# Run with custom settings
python -m hivemind run "Analyze dataset" --parallel 8 --model mimo-v2.5-pro

# Run demo
python -m hivemind demo
```

## 🤖 Built-in Agents

| Agent | Type | Capabilities | Description |
|-------|------|--------------|-------------|
| 🔍 Researcher | `ResearchAgent` | research, analysis, investigation | Gathers and analyzes information |
| 💻 Coder | `CoderAgent` | coding, implementation, debugging | Generates and reviews code |
| ✅ Reviewer | `ReviewerAgent` | review, testing, validation | Quality assurance and testing |
| 🚀 Deployer | `DeployerAgent` | deployment, infrastructure, monitoring | Handles deployment tasks |

### Custom Agents

```python
from hivemind.core.agent import Agent
from hivemind.core.task import Task, TaskResult

class MyCustomAgent(Agent):
    def __init__(self):
        super().__init__(
            name="CustomAgent",
            capabilities=["custom_task"],
            model="mimo-v2.5-pro",
        )
    
    def can_handle(self, task: Task) -> bool:
        return task.task_type == "custom_task"
    
    def execute(self, task: Task) -> TaskResult:
        # Your custom logic here
        return TaskResult(output={"result": "done"}, token_usage=1000)

# Register with orchestrator
orchestrator.register_agent(MyCustomAgent())
```

## 📊 Performance Metrics

HiveMind tracks detailed metrics for each agent and task:

- **Token Usage** — Total tokens consumed per agent/task
- **Success Rate** — Percentage of successfully completed tasks
- **Average Duration** — Mean task execution time
- **Parallel Efficiency** — Speedup from parallel execution

### Example Output

```
📈 Execution Summary
════════════════════════════════════════════════════════
  Total Tasks:     6
  Completed:       6
  Failed:          0
  Total Duration:  3.45s
  Total Tokens:    12,847
  Agents Used:     4
  Parallel Factor: 4x

🏆 Agent Performance
  Researcher   | Tasks:  2 | Success: 100.0% | Avg: 1.23s | Tokens:  3,200
  Coder        | Tasks:  2 | Success: 100.0% | Avg: 2.10s | Tokens:  5,600
  Reviewer     | Tasks:  1 | Success: 100.0% | Avg: 1.45s | Tokens:  2,100
  Deployer     | Tasks:  1 | Success: 100.0% | Avg: 2.80s | Tokens:  1,947
```

## 🔧 Configuration

```python
from hivemind.core.orchestrator import OrchestratorConfig

config = OrchestratorConfig(
    max_parallel_tasks=4,      # Maximum concurrent tasks
    task_timeout=300,           # Task timeout in seconds
    retry_failed=True,          # Auto-retry failed tasks
    log_level="info",           # Logging level
    output_format="text",       # Output format (text/json)
)

orchestrator = Orchestrator(config)
```

## 📁 Project Structure

```
hivemind/
├── hivemind/
│   ├── __init__.py          # Package initialization
│   ├── __main__.py          # Module entry point
│   ├── cli.py               # Command-line interface
│   ├── core/
│   │   ├── orchestrator.py  # Main orchestrator
│   │   ├── agent.py         # Agent base class & registry
│   │   └── task.py          # Task definitions
│   └── agents/
│       └── __init__.py      # Built-in agents
├── demo.py                  # Demo script
├── examples/                # Example workflows
├── assets/                  # Diagrams and screenshots
├── README.md                # This file
└── LICENSE                  # MIT License
```

## 🛣️ Roadmap

- [ ] Real MiMo API integration
- [ ] Web UI dashboard
- [ ] Agent communication protocol
- [ ] Task dependency graph
- [ ] Cost optimization engine
- [ ] Multi-model support (MiMo + GPT + Claude)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Xiaomi MiMo** — For providing the AI model backbone
- **MiMo API Platform** — For the inference API
- **Open Source Community** — For inspiration and tools

---

<p align="center">
  Built with ❤️ using Xiaomi MiMo V2.5
</p>
