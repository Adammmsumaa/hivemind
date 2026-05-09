#!/usr/bin/env python3
"""
HiveMind Demo Script
====================

Run this script to see HiveMind in action with a real
multi-agent workflow demonstration.

Usage:
    python demo.py
    python demo.py --parallel 8 --model mimo-v2.5-pro
"""

import argparse
import time
from datetime import datetime

from hivemind.core.orchestrator import Orchestrator, OrchestratorConfig
from hivemind.agents import create_default_agents


def print_banner():
    print("""
╔══════════════════════════════════════════════════════════════╗
║   🧠 HiveMind - AI Agent Orchestration Platform             ║
║   Demo: Multi-Agent Collaborative Workflow                   ║
╚══════════════════════════════════════════════════════════════╝
""")


def print_section(title):
    print(f"\n{'─' * 60}")
    print(f"  {title}")
    print(f"{'─' * 60}")


def run_demo(args):
    print_banner()
    
    # Initialize orchestrator
    config = OrchestratorConfig(
        max_parallel_tasks=args.parallel,
        log_level="info",
    )
    orchestrator = Orchestrator(config)
    
    # Create and register agents
    print_section("🤖 Phase 1: Agent Registration")
    agents = create_default_agents(model=args.model)
    for agent in agents:
        orchestrator.register_agent(agent)
        print(f"  ✓ Registered: {agent.name:12} | "
              f"Capabilities: {', '.join(agent.capabilities)}")
    
    # Define realistic tasks
    print_section("📋 Phase 2: Task Submission")
    tasks = [
        {
            "desc": "Research competitor pricing strategies in SaaS market",
            "type": "research",
        },
        {
            "desc": "Build REST API for user authentication with JWT",
            "type": "coding",
        },
        {
            "desc": "Review pull request #142 for security vulnerabilities",
            "type": "review",
        },
        {
            "desc": "Deploy application to production Kubernetes cluster",
            "type": "deployment",
        },
        {
            "desc": "Analyze customer feedback data and generate insights report",
            "type": "research",
        },
        {
            "desc": "Implement WebSocket real-time notification system",
            "type": "coding",
        },
    ]
    
    for t in tasks:
        orchestrator.submit(t["desc"], task_type=t["type"])
        print(f"  → Submitted: {t['desc'][:55]}...")
    
    # Execute all tasks
    print_section("⚡ Phase 3: Parallel Execution")
    print(f"  Running {len(tasks)} tasks with {args.parallel} parallel workers...\n")
    
    start_time = time.time()
    results = orchestrator.execute()
    total_time = time.time() - start_time
    
    # Display results
    print_section("📊 Phase 4: Results")
    
    for r in results.get("results", []):
        status = "✓" if r["status"] == "completed" else "✗"
        print(f"\n  {status} {r['description'][:50]}...")
        print(f"    Agent: {r.get('agent', 'N/A')} | "
              f"Duration: {r.get('duration', 'N/A')} | "
              f"Tokens: {r.get('token_usage', 0):,}")
    
    # Summary
    print_section("📈 Execution Summary")
    print(f"""
  Total Tasks:     {results['tasks_total']}
  Completed:       {results['tasks_completed']}
  Failed:          {results['tasks_failed']}
  Total Duration:  {results['total_duration']}
  Total Tokens:    {results['total_tokens']:,}
  Agents Used:     {results['agents_used']}
  Parallel Factor: {args.parallel}x
    """)
    
    # Agent performance
    print_section("🏆 Agent Performance")
    for agent_data in results.get("agent_metrics", {}).get("agents", []):
        if agent_data["tasks_completed"] > 0:
            print(f"  {agent_data['name']:12} | "
                  f"Tasks: {agent_data['tasks_completed']:2} | "
                  f"Success: {agent_data['success_rate']:>6} | "
                  f"Avg: {agent_data['avg_duration']:>8} | "
                  f"Tokens: {agent_data['total_tokens']:>6,}")
    
    # Token usage breakdown
    print_section("🪙 Token Usage Breakdown")
    total_tokens = results['total_tokens']
    for agent_data in results.get("agent_metrics", {}).get("agents", []):
        if agent_data['total_tokens'] > 0:
            pct = agent_data['total_tokens'] / total_tokens * 100 if total_tokens > 0 else 0
            bar = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
            print(f"  {agent_data['name']:12} | {bar} | "
                  f"{agent_data['total_tokens']:>6,} tokens ({pct:.1f}%)")
    
    print(f"\n  {'TOTAL':12} | {'─' * 20} | {total_tokens:>6,} tokens")
    
    print(f"\n{'═' * 60}")
    print(f"  Demo completed in {total_time:.2f}s")
    print(f"  Powered by Xiaomi MiMo V2.5")
    print(f"{'═' * 60}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HiveMind Demo")
    parser.add_argument("--parallel", type=int, default=4, help="Max parallel tasks")
    parser.add_argument("--model", default="mimo-v2.5-pro", help="AI model")
    args = parser.parse_args()
    run_demo(args)
