"""Main orchestrator for the Multi-Agent Research Assistant.

This module coordinates the research pipeline:
1. PlannerAgent breaks down the topic into sub-questions
2. ResearchAgent (parallel) researches each sub-question with Google Search grounding
3. SynthesizerAgent combines findings into a comprehensive Markdown report
"""

import argparse
import asyncio
import os
from datetime import datetime
from pathlib import Path

from config import OUTPUT_DIR
from agents.planner import PlannerAgent, Plan
from agents.researcher import ResearchAgent, SubQuestionFindings
from agents.synthesizer import SynthesizerAgent, ResearchReport


class Orchestrator:
    """Orchestrates the multi-agent research pipeline.
    
    Manages the flow from planning → research → synthesis, with progress
    reporting and error handling.
    """

    def __init__(self):
        """Initialize the orchestrator with all agents."""
        self.planner = PlannerAgent()
        self.researcher = ResearchAgent()
        self.synthesizer = SynthesizerAgent()

    async def run(self, topic: str) -> ResearchReport:
        """Execute the full research pipeline.
        
        Args:
            topic: The research topic/question from the user.
            
        Returns:
            ResearchReport containing the final Markdown report.
        """
        print("\n" + "="*60)
        print(f"Research Topic: {topic}")
        print("="*60 + "\n")

        # Stage 1: Planning
        print("[Stage 1] Planning research...")
        plan: Plan = await self.planner.plan(topic)
        print(f"   Generated {len(plan.sub_questions)} sub-questions:\n")
        for idx, sq in enumerate(plan.sub_questions, 1):
            print(f"   {idx}. {sq.question}")
        print()

        # Stage 2: Research (parallel)
        print("[Stage 2] Researching sub-questions (in parallel)...")
        research_tasks = [
            self.researcher.research(sq.question) 
            for sq in plan.sub_questions
        ]
        
        all_findings: list[SubQuestionFindings] = []
        for idx, task in enumerate(asyncio.as_completed(research_tasks), 1):
            finding = await task
            all_findings.append(finding)
            total = len(plan.sub_questions)
            print(f"   Completed sub-question {idx}/{total}: {finding.sub_question[:60]}...")
        
        print()

        # Stage 3: Synthesis
        print("[Stage 3] Synthesizing final report...")
        report: ResearchReport = await self.synthesizer.synthesize(topic, all_findings)
        print("   Report generated successfully!\n")

        return report

    def save_report(self, report: ResearchReport) -> str:
        """Save the report to a timestamped Markdown file.
        
        Args:
            report: The ResearchReport to save.
            
        Returns:
            The filepath where the report was saved.
        """
        # Ensure output directory exists
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        
        # Generate timestamped filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        # Sanitize topic for filename
        safe_topic = "".join(c for c in report.topic if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_topic = safe_topic.replace(' ', '_')[:50]  # Limit length
        filename = f"research_{safe_topic}_{timestamp}.md"
        filepath = os.path.join(OUTPUT_DIR, filename)
        
        # Write report
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report.markdown_content)
        
        return filepath


async def main_async(topic: str):
    """Async entry point for the research pipeline."""
    orchestrator = Orchestrator()
    
    try:
        report = await orchestrator.run(topic)
        filepath = orchestrator.save_report(report)
        
        print(f"{'='*60}")
        print(f"[SUCCESS] Research complete!")
        print(f"Report saved to: {filepath}")
        print(f"{'='*60}\n")
        
    except Exception as e:
        print(f"\n[ERROR] Error during research: {e}")
        raise


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Multi-Agent Research Assistant - Research any topic using AI agents with Google Search"
    )
    parser.add_argument(
        "topic",
        help="The research topic or question to investigate"
    )
    
    args = parser.parse_args()
    
    # Run the async pipeline
    asyncio.run(main_async(args.topic))


if __name__ == "__main__":
    main()
