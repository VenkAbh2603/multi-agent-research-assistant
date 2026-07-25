"""PlannerAgent: Breaks down a research topic into focused sub-questions.

This agent takes a user's research topic and generates 3-5 focused sub-questions
that together comprehensively cover the topic. Uses structured JSON output.
"""

import asyncio
from dataclasses import dataclass
from typing import List
import google.generativeai as genai
from google.generativeai.types import GenerationConfig

from config import GEMINI_API_KEY, MODEL_FLASH, MAX_RETRIES


@dataclass
class SubQuestion:
    """A single sub-question for research."""
    question: str


@dataclass
class Plan:
    """The research plan containing sub-questions."""
    sub_questions: List[SubQuestion]


class PlannerAgent:
    """Agent that plans research by breaking down a topic into sub-questions.
    
    Attributes:
        model: The Gemini model instance for planning.
    """

    def __init__(self):
        """Initialize the PlannerAgent with Gemini model."""
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel(MODEL_FLASH)

    async def plan(self, topic: str) -> Plan:
        """Generate a research plan with 3-5 sub-questions.
        
        Args:
            topic: The research topic or question from the user.
            
        Returns:
            A Plan object containing a list of SubQuestion objects.
            
        Raises:
            Exception: If the API call fails after retries.
        """
        prompt = f"""You are a research planning assistant. Your task is to break down a research topic into 3-5 focused sub-questions that together comprehensively cover the topic.

Research topic: {topic}

Generate 3-5 specific, well-defined sub-questions that would help someone thoroughly research this topic. Each sub-question should be:
- Specific and answerable
- Non-overlapping with other sub-questions
- Together covering all important aspects of the topic

Return your response as a JSON object with this schema:
{{
  "sub_questions": [
    {{
      "question": "string"
    }}
  ]
}}"""

        for attempt in range(MAX_RETRIES + 1):
            try:
                response = await self.model.generate_content_async(
                    prompt,
                    generation_config=GenerationConfig(
                        temperature=0.7
                    )
                )
                
                # Try to parse as JSON first
                import json
                try:
                    result = json.loads(response.text)
                    if isinstance(result, dict) and "sub_questions" in result:
                        sub_questions = [SubQuestion(q["question"]) for q in result["sub_questions"]]
                        return Plan(sub_questions=sub_questions)
                except json.JSONDecodeError:
                    pass
                
                # If not JSON, parse from plain text (extract numbered questions)
                lines = response.text.strip().split('\n')
                sub_questions = []
                for line in lines:
                    line = line.strip()
                    # Look for numbered lines like "1. question" or "- question"
                    if line and (line[0].isdigit() or line.startswith('-') or line.startswith('*')):
                        # Remove the number/bullet and clean up
                        cleaned = line
                        for prefix in ['1.', '2.', '3.', '4.', '5.', '6.', '-', '*', '•']:
                            if cleaned.startswith(prefix):
                                cleaned = cleaned[len(prefix):].strip()
                                break
                        if cleaned:
                            sub_questions.append(SubQuestion(cleaned))
                
                # If we found questions, return them
                if sub_questions:
                    return Plan(sub_questions=sub_questions)
                
                # Fallback: split by newlines and take non-empty lines as questions
                for line in lines:
                    if line.strip() and len(line.strip()) > 10:
                        sub_questions.append(SubQuestion(line.strip()))
                
                if sub_questions:
                    return Plan(sub_questions=sub_questions[:5])  # Limit to 5
                
                raise Exception("Could not parse sub-questions from response")
                
            except Exception as e:
                if attempt == MAX_RETRIES:
                    raise Exception(f"PlannerAgent failed after {MAX_RETRIES} retries: {e}")
                await asyncio.sleep(1)  # Brief delay before retry
