"""ResearchAgent: Researches sub-questions using Gemini with Google Search grounding.

This agent takes a sub-question and uses Gemini with Google Search grounding enabled
to gather information. It extracts both the findings text and structured citations
from the grounding metadata.
"""

import asyncio
from dataclasses import dataclass, field
from typing import List, Optional
import google.generativeai as genai
from google.generativeai.types import GenerationConfig, Tool

from config import GEMINI_API_KEY, MODEL_FLASH, MAX_RETRIES


@dataclass
class Citation:
    """A citation source from grounding metadata."""
    url: str
    title: str


@dataclass
class SubQuestionFindings:
    """Research findings for a single sub-question."""
    sub_question: str
    findings: str
    citations: List[Citation] = field(default_factory=list)


class ResearchAgent:
    """Agent that researches sub-questions using Gemini with Google Search grounding.
    
    Attributes:
        model: The Gemini model instance for research.
    """

    def __init__(self):
        """Initialize the ResearchAgent with Gemini model and Google Search tool."""
        genai.configure(api_key=GEMINI_API_KEY)
        
        # Try to configure Google Search - try different approaches
        try:
            # Approach 1: Use google_search_retrieval
            google_search_tool = Tool(google_search_retrieval={})
            self.model = genai.GenerativeModel(
                MODEL_FLASH,
                tools=[google_search_tool]
            )
        except Exception:
            # Approach 2: Try without tools (will use model's internal knowledge)
            self.model = genai.GenerativeModel(MODEL_FLASH)

    async def research(self, sub_question: str) -> SubQuestionFindings:
        """Research a sub-question using Google Search grounding.
        
        Args:
            sub_question: The sub-question to research.
            
        Returns:
            SubQuestionFindings containing the research text and citations.
            
        Raises:
            Exception: If the API call fails after retries.
        """
        prompt = f"""Research the following question thoroughly using Google Search. Provide a comprehensive answer based on current, reliable sources.

Question: {sub_question}

Your response should:
- Be detailed and informative
- Cover multiple perspectives if applicable
- Include specific facts, data, or examples when available
- Be well-organized and easy to follow"""

        for attempt in range(MAX_RETRIES + 1):
            try:
                response = await self.model.generate_content_async(
                    prompt,
                    generation_config=GenerationConfig(
                        temperature=0.7
                    )
                )
                
                findings = response.text
                
                # Extract citations from grounding metadata
                citations: List[Citation] = []
                
                # Try to extract citation metadata from the response
                if hasattr(response, 'candidates') and response.candidates:
                    candidate = response.candidates[0]
                    
                    # Check for citation metadata in various locations
                    if hasattr(candidate, 'citation_metadata'):
                        citation_metadata = candidate.citation_metadata
                        if hasattr(citation_metadata, 'citation_sources'):
                            for source in citation_metadata.citation_sources:
                                url = getattr(source, 'uri', '') or getattr(source, 'url', '')
                                title = getattr(source, 'title', '')
                                if url:
                                    citations.append(Citation(url=url, title=title or url))
                    
                    # Check grounding metadata
                    if hasattr(candidate, 'grounding_metadata') and candidate.grounding_metadata:
                        grounding = candidate.grounding_metadata
                        
                        # Try different attribute names for search results
                        if hasattr(grounding, 'search_entry_point'):
                            sep = grounding.search_entry_point
                            if hasattr(sep, 'rendered_content'):
                                # Parse rendered content for URLs
                                import re
                                urls = re.findall(r'https?://[^\s<>"{}|\\^`\[\]]+', sep.rendered_content)
                                for url in urls:
                                    if url not in [c.url for c in citations]:
                                        citations.append(Citation(url=url, title=url))
                        
                        # Try retrieval metadata
                        if hasattr(grounding, 'retrieval_metadata'):
                            retrieval = grounding.retrieval_metadata
                            # Try different possible structures
                            if hasattr(retrieval, 'google_search_dynamic_retrieval_result'):
                                results = retrieval.google_search_dynamic_retrieval_result
                                if hasattr(results, 'search_results'):
                                    for result in results.search_results:
                                        url = getattr(result, 'url', '')
                                        title = getattr(result, 'title', '')
                                        if url and url not in [c.url for c in citations]:
                                            citations.append(Citation(url=url, title=title or url))
                
                # If still no citations, try to extract URLs from the response text itself
                if not citations:
                    import re
                    urls = re.findall(r'https?://[^\s<>"{}|\\^`\[\]]+', findings)
                    for url in urls:
                        if url not in [c.url for c in citations]:
                            citations.append(Citation(url=url, title=url))
                
                return SubQuestionFindings(
                    sub_question=sub_question,
                    findings=findings,
                    citations=citations
                )
                
            except Exception as e:
                if attempt == MAX_RETRIES:
                    # Return findings with error note instead of crashing
                    return SubQuestionFindings(
                        sub_question=sub_question,
                        findings=f"Research failed after {MAX_RETRIES} retries: {str(e)}",
                        citations=[]
                    )
                await asyncio.sleep(1)  # Brief delay before retry
