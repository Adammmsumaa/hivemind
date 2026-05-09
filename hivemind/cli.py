"""
HiveMind CLI - Command-line interface for the orchestrator.

Usage:
    python -m hivemind run "Build a web scraper"
    python -m hivemind status
    python -m hivemind demo
"""

import argparse
import json
import sys
from datetime import datetime

from hivemind.core.orchestrator import Orchestrator, OrchestratorConfig
from hivemind.agents import create_default_agents


BANNER = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   ██╗  ██╗██╗██╗   ██╗███████╗██╗██╗     ██╗███╗   ██╗██╗  ║
║   ██║  ██║██║██║   ██║██╔════╝██║██║     ██║████╗  ██║██║  ║
║   ███████║██║██║   ██║█████╗  ██║██║     ██║██╔██╗ ██║██║  ║
║   ██╔══██║██║╚██╗ ██╔╝██╔══╝  ██║██║     ██║██║╚██╗██║██║  ║
║   ██║  ██║██║ ╚████╔╝ ███████╗██║███████╗██║██║ ╚████║██║  ║
║   ╚═╝  ╚═╝╚═╝  ╚═══╝  ╚══════╝╚═╝╚══════╝╚═╝╚═╝  ╚═══╝╚═╝  ║
║                                                              ║
║   AI Agent Orchestration Platform                            ║
║   Manage multiple AI agents working in parallel              ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""


def cmd_run(args):
    """Execute a task through the orchestrator."""
    print(BANNER)
    
    config = OrchestratorConfig(
        max_parallel_tasks=args.parallel,
        log_level=args.log_level,
    )
    
    orchestrator = Orchestrator(config)
    
    # Register agents
    agents = create_default_agents(model=args.model)
    for agent in agents:
        orchestrator.register_agent(agent)
    
    print(f"\n📋 Task: {args.description}")
    print(f"🤖 Agents: {len(agents)}")
    print(f"⚡ Parallel: {args.parallel}")
    print(f"🧠 Model: {args.model}")
    print("-" * 60)
    
    # Submit and execute
    task = orchestrator.submit(args.description)
    result = orchestrator.execute(task)
    
    # Print results
    print("\n" + "=" * 60)
    print("📊 EXECUTION SUMMARY")
    print("=" * 60)
    print(f"Status:      {result['status']}")
    print(f"Tasks:       {result['tasks_completed']}/{result['tasks_total']} completed")
    print(f"Duration:    {result['total_duration']}")
    print(f"Tokens:      {result['total_tokens']:,}")
    print(f"Agents used: {result['agents_used']}")
    
    if args.output == "json":
        print("\n" + json.dumps(result, indent=2))
    
    return result


def cmd_demo(args):
    """Run a demonstration of the HiveMind system."""
    print(BANNER)
    print("🎬 Running HiveMind Demo...")
    print("=" * 60)
    
    config = OrchestratorConfig(max_parallel_tasks=4, log_level="info")
    orchestrator = Orchestrator(config)
    
    # Register all agents
    agents = create_default_agents(model="mimo-v2.5-pro")
    for agent in agents:
        orchestrator.register_agent(agent)
    
    print(f"\n🤖 Registered {len(agents)} agents:")
    for agent in agents:
        print(f"   • {agent.name} ({agent.__class__.__name__}) - {agent.capabilities}")
    
    # Demo tasks
    demo_tasks = [
        "Build a web scraper for e-commerce price monitoring",
        "Review and optimize database query performance",
        "Deploy microservice to Kubernetes cluster",
        "Research best practices for API rate limiting",
    ]
    
    print(f"\n📋 Submitting {len(demo_tasks)} tasks...")
    print("-" * 60)
    
    for desc in demo_tasks:
        orchestrator.submit(desc)
    
    results = orchestrator.execute()
    
    # Print detailed results
    print("\n" + "=" * 60)
    print("📊 DEMO RESULTS")
    print("=" * 60)
    
    for r in results.get("results", []):
        status_icon = "✓" if r["status"] == "completed" else "✗"
        print(f"\n{status_icon} Task: {r['description'][:50]}...")
        print(f"  Agent: {r.get('agent', 'N/A')}")
        print(f"  Duration: {r.get('duration', 'N/A')}")
        print(f"  Tokens: {r.get('token_usage', 0):,}")
    
    print(f"\n{'=' * 60}")
    print(f"Total Duration: {results['total_duration']}")
    print(f"Total Tokens:   {results['total_tokens']:,}")
    print(f"Success Rate:   {results['tasks_completed']}/{results['tasks_total']}")
    
    # Agent performance
    print(f"\n{'=' * 60}")
    print("🤖 AGENT PERFORMANCE")
    print("=" * 60)
    
    for agent_data in results.get("agent_metrics", {}).get("agents", []):
        print(f"\n  {agent_data['name']} ({agent_data['type']})")
        print(f"    Tasks: {agent_data['tasks_completed']} | "
              f"Success: {agent_data['success_rate']} | "
              f"Avg: {agent_data['avg_duration']} | "
              f"Tokens: {agent_data['total_tokens']:,}")
    
    return results


def cmd_status(args):
    """Show orchestrator status."""
    print("HiveMind Status")
    print("=" * 40)
    print("No active orchestrator session.")
    print("Use 'python -m hivemind run \"task\"' to start.")


def main():
    parser = argparse.ArgumentParser(
        description="HiveMind - AI Agent Orchestration Platform",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Run command
    run_parser = subparsers.add_parser("run", help="Execute a task")
    run_parser.add_argument("description", help="Task description")
    run_parser.add_argument("--model", default="mimo-v2.5-pro", help="AI model to use")
    run_parser.add_argument("--parallel", type=int, default=4, help="Max parallel tasks")
    run_parser.add_argument("--log-level", default="info", choices=["debug", "info", "warn", "error"])
    run_parser.add_argument("--output", default="text", choices=["text", "json"])
    run_parser.set_defaults(func=cmd_run)
    
    # Demo command
    demo_parser = subparsers.add_parser("demo", help="Run demonstration")
    demo_parser.set_defaults(func=cmd_demo)
    
    # Status command
    status_parser = subparsers.add_parser("status", help="Show status")
    status_parser.set_defaults(func=cmd_status)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    args.func(args)


if __name__ == "__main__":
    main()
