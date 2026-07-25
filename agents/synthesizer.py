"""SynthesizerAgent: Synthesizes research findings into a well-written Markdown report.

This agent takes the original topic and all research findings with citations,
and produces a coherent, well-organized report with inline citations and a
dedicated sources section.
"""

import asyncio
from dataclasses import dataclass
from typing import List
import google.generativeai as genai
from google.generativeai.types import GenerationConfig

from config import GEMINI_API_KEY, MODEL_PRO, MAX_RETRIES
from agents.researcher import SubQuestionFindings, Citation


@dataclass
class ResearchReport:
    """The final synthesized research report."""
    topic: str
    markdown_content: str


class SynthesizerAgent:
    """Agent that synthesizes research findings into a coherent report.
    
    Uses gemini-2.5-pro for higher quality writing and synthesis.
    
    Attributes:
        model: The Gemini model instance for synthesis.
    """

    def __init__(self):
        """Initialize the SynthesizerAgent with Gemini Pro model."""
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel(MODEL_PRO)

    def _deduplicate_citations(self, all_findings: List[SubQuestionFindings]) -> List[Citation]:
        """Deduplicate citations across all findings.
        
        Args:
            all_findings: List of SubQuestionFindings from research phase.
            
        Returns:
            Deduplicated list of unique citations.
        """
        seen_urls = set()
        unique_citations: List[Citation] = []
        
        for finding in all_findings:
            for citation in finding.citations:
                if citation.url not in seen_urls:
                    seen_urls.add(citation.url)
                    unique_citations.append(citation)
        
        return unique_citations

    def _build_citation_map(self, citations: List[Citation]) -> dict:
        """Build a mapping from URLs to citation numbers.
        
        Args:
            citations: List of unique citations.
            
        Returns:
            Dictionary mapping URLs to their citation numbers.
        """
        return {citation.url: idx + 1 for idx, citation in enumerate(citations)}

    async def synthesize(self, topic: str, all_findings: List[SubQuestionFindings], conversation_context: str = "") -> ResearchReport:
        """Synthesize research findings into a comprehensive Markdown report.
        
        Args:
            topic: The original research topic.
            all_findings: List of SubQuestionFindings from the research phase.
            conversation_context: Optional conversation history for follow-up questions.
            
        Returns:
            ResearchReport containing the Markdown report.
            
        Raises:
            Exception: If the API call fails after retries.
        """
        # Deduplicate citations
        unique_citations = self._deduplicate_citations(all_findings)
        citation_map = self._build_citation_map(unique_citations)
        
        # Build the findings summary with citation markers
        findings_summary = ""
        for idx, finding in enumerate(all_findings, 1):
            findings_summary += f"\n### Sub-Question {idx}: {finding.sub_question}\n\n"
            findings_summary += f"{finding.findings}\n\n"
            
            # Add available sources for this sub-question
            if finding.citations:
                findings_summary += "**Sources for this section:**\n"
                for citation in finding.citations:
                    citation_num = citation_map.get(citation.url, "?")
                    findings_summary += f"- [{citation_num}] {citation.title}: {citation.url}\n"
                findings_summary += "\n"
            else:
                findings_summary += "*No sources available for this section.*\n\n"
        
        # Build sources section
        sources_section = "\n## Sources\n\n"
        if unique_citations:
            for idx, citation in enumerate(unique_citations, 1):
                sources_section += f"{idx}. {citation.title}\n   {citation.url}\n\n"
        else:
            sources_section += "*No sources were retrieved during the research phase.*\n"

        # Add conversation context if provided (for follow-up questions)
        context_section = ""
        if conversation_context:
            context_section = f"\n\n**Conversation Context:**\n{conversation_context}\n\n"

        prompt = f"""You are an expert research writer and synthesizer. Your task is to create a comprehensive, well-organized research report in Markdown format.

Original research topic: {topic}
{context_section}
Below are the research findings for each sub-question, along with their sources:
{findings_summary}

Create a polished research report with the following structure:

1. **Title**: A clear, descriptive title for the report
2. **Executive Summary**: A concise overview (2-3 paragraphs) summarizing the key findings
3. **Main Content**: Well-organized sections covering each aspect of the research topic. Each section should:
   - Have a clear heading
   - Present the findings in a coherent narrative
   - Include inline citation markers like [1], [2] referencing the sources
   - Be informative and well-written
4. **Sources Section**: A numbered list of all sources used, with titles and URLs

IMPORTANT GUIDELINES:
- Only use citations that were actually provided in the findings above
- Do NOT fabricate or invent any citations
- If a section has no sources, state that clearly
- Write in a professional, academic tone
- Ensure the report flows logically and is easy to follow
- The sources section should list ALL unique sources from the findings, deduplicated

Available sources (to reference with citation numbers):
{sources_section}

Return the complete report in Markdown format."""

        for attempt in range(MAX_RETRIES + 1):
            try:
                response = await self.model.generate_content_async(
                    prompt,
                    generation_config=GenerationConfig(
                        temperature=0.8
                    )
                )
                
                return ResearchReport(
                    topic=topic,
                    markdown_content=response.text
                )
                
            except Exception as e:
                if attempt == MAX_RETRIES:
                    raise Exception(f"SynthesizerAgent failed after {MAX_RETRIES} retries: {e}")
                await asyncio.sleep(1)  # Brief delay before retry
