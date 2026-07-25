"""Streamlit web UI for the Multi-Agent Research Assistant."""

import asyncio
import os
import streamlit as st
from datetime import datetime

from config import OUTPUT_DIR
from agents.planner import PlannerAgent
from agents.researcher import ResearchAgent
from agents.synthesizer import SynthesizerAgent
from agents.conversation import Conversation
from utils import markdown_to_pdf, save_markdown_report


# Page configuration
st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon="🔬",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .stage-box {
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0.5rem;
        background-color: #f0f2f6;
    }
    .success-box {
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
    }
    .report-content {
        line-height: 1.6;
    }
</style>
""", unsafe_allow_html=True)


async def run_research_pipeline_async(topic: str, conversation: Conversation = None, progress_callback=None):
    """Execute the research pipeline asynchronously and return the report."""
    planner = PlannerAgent()
    researcher = ResearchAgent()
    synthesizer = SynthesizerAgent()
    
    # Stage 1: Planning
    if progress_callback:
        progress_callback("stage", "Planning")
    plan = await planner.plan(topic)
    
    if progress_callback:
        progress_callback("plan", plan)
    
    # Stage 2: Research (parallel)
    if progress_callback:
        progress_callback("stage", "Researching")
    
    research_tasks = [
        researcher.research(sq.question) 
        for sq in plan.sub_questions
    ]
    
    all_findings = []
    completed = 0
    total = len(plan.sub_questions)
    
    for task in asyncio.as_completed(research_tasks):
        finding = await task
        all_findings.append(finding)
        completed += 1
        if progress_callback:
            progress_callback("progress", completed, total)
    
    # Stage 3: Synthesis (with conversation context if available)
    if progress_callback:
        progress_callback("stage", "Synthesizing")
    
    conversation_context = ""
    if conversation:
        conversation_context = conversation.get_context()
    
    report = await synthesizer.synthesize(topic, all_findings, conversation_context)
    
    return report, all_findings, plan


def run_research_pipeline(topic: str, conversation: Conversation = None):
    """Execute the research pipeline and return the report."""
    # Initialize progress in session state
    if "research_progress" not in st.session_state:
        st.session_state.research_progress = {"stage": "", "plan": None, "completed": 0, "total": 0}
    
    def progress_callback(type_, *args):
        """Callback to update progress in session state."""
        if type_ == "stage":
            st.session_state.research_progress["stage"] = args[0]
        elif type_ == "plan":
            st.session_state.research_progress["plan"] = args[0]
        elif type_ == "progress":
            st.session_state.research_progress["completed"] = args[0]
            st.session_state.research_progress["total"] = args[1]
    
    # Run the async pipeline with progress callback
    report, all_findings, plan = asyncio.run(run_research_pipeline_async(topic, conversation, progress_callback))
    
    return report, all_findings, plan




def main():
    """Main Streamlit app."""
    st.markdown('<div class="main-header">🔬 Multi-Agent Research Assistant</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">AI-powered research with multiple collaborating agents</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("About")
        st.markdown("""
        This app uses multiple AI agents to research any topic:
        
        - **Planner Agent**: Breaks down your topic into sub-questions
        - **Research Agents**: Research each sub-question in parallel
        - **Synthesizer Agent**: Combines findings into a coherent report
        
        Uses Google Gemini AI with Flash models.
        """)
        
        st.header("How to Use")
        st.markdown("""
        1. Enter your research topic
        2. Click "Start Research"
        3. Wait for the agents to complete
        4. Review and download your report
        """)
    
    # Main content
    topic = st.text_input(
        "Research Topic",
        placeholder="e.g., 'latest developments in quantum computing'",
        key="topic_input"
    )
    
    col1, col2 = st.columns([1, 4])
    with col1:
        start_button = st.button("Start Research", type="primary", use_container_width=True)
    
    # Session state for storing results and conversation
    if "report" not in st.session_state:
        st.session_state.report = None
    if "report_md_filepath" not in st.session_state:
        st.session_state.report_md_filepath = None
    if "report_pdf_filepath" not in st.session_state:
        st.session_state.report_pdf_filepath = None
    if "conversation" not in st.session_state:
        st.session_state.conversation = Conversation()
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    
    if start_button and topic:
        if not topic.strip():
            st.error("Please enter a research topic")
        else:
            # Initialize conversation with the topic
            st.session_state.conversation.topic = topic
            st.session_state.conversation.add_user_message(topic)
            
            # Reset progress
            st.session_state.research_progress = {"stage": "", "plan": None, "completed": 0, "total": 0}
            
            # Create progress display
            progress_container = st.container()
            
            # Run the async pipeline
            report, findings, plan = run_research_pipeline(topic, st.session_state.conversation)
            
            # Save reports
            st.session_state.report = report
            st.session_state.report_md_filepath = save_markdown_report(report.markdown_content, topic)
            
            # Generate PDF
            with st.spinner("Generating PDF..."):
                try:
                    st.session_state.report_pdf_filepath = markdown_to_pdf(report.markdown_content, topic)
                except Exception as e:
                    st.warning(f"PDF generation failed: {e}")
                    st.session_state.report_pdf_filepath = None
            
            # Add assistant response to conversation
            st.session_state.conversation.add_assistant_message("Research complete. Report generated.")
            
            # Show success message
            st.markdown('<div class="success-box">✅ Research complete!</div>', unsafe_allow_html=True)
    
    # Display progress if research is in progress
    if "research_progress" in st.session_state and st.session_state.research_progress["stage"]:
        st.divider()
        st.subheader("Research Progress")
        
        progress = st.session_state.research_progress
        
        # Show current stage
        st.info(f"Current Stage: {progress['stage']}")
        
        # Show sub-questions if planning is complete
        if progress["plan"]:
            st.write(f"Generated {len(progress['plan'].sub_questions)} sub-questions:")
            for idx, sq in enumerate(progress["plan"].sub_questions, 1):
                st.write(f"{idx}. {sq.question}")
        
        # Show progress bar if researching
        if progress["total"] > 0:
            progress_bar = st.progress(progress["completed"] / progress["total"])
            st.write(f"Researching sub-question {progress['completed']}/{progress['total']}...")
    
    # Display report if available
    if st.session_state.report:
        st.divider()
        st.header("Research Report")
        
        # Download buttons
        col1, col2 = st.columns(2)
        
        if st.session_state.report_md_filepath:
            with open(st.session_state.report_md_filepath, 'r', encoding='utf-8') as f:
                col1.download_button(
                    label="📄 Download Markdown",
                    data=f.read(),
                    file_name=os.path.basename(st.session_state.report_md_filepath),
                    mime="text/markdown",
                    use_container_width=True
                )
        
        if st.session_state.report_pdf_filepath:
            with open(st.session_state.report_pdf_filepath, 'rb') as f:
                col2.download_button(
                    label="📕 Download PDF",
                    data=f.read(),
                    file_name=os.path.basename(st.session_state.report_pdf_filepath),
                    mime="application/pdf",
                    use_container_width=True
                )
        
        # Display report content
        st.markdown('<div class="report-content">', unsafe_allow_html=True)
        st.markdown(st.session_state.report.markdown_content)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Follow-up questions section
        st.divider()
        st.subheader("Follow-up Questions")
        st.caption("Ask follow-up questions to dive deeper into the research topic")
        
        follow_up = st.text_input(
            "Your follow-up question",
            placeholder="e.g., 'What are the main challenges in quantum error correction?'",
            key="follow_up_input"
        )
        
        follow_up_button = st.button("Ask Follow-up", use_container_width=True)
        
        if follow_up_button and follow_up:
            if not follow_up.strip():
                st.error("Please enter a follow-up question")
            else:
                # Add follow-up to conversation
                st.session_state.conversation.add_user_message(follow_up)
                
                # Run research on follow-up (re-use existing findings + new research)
                with st.spinner("Researching follow-up question..."):
                    # For follow-ups, we could either:
                    # 1. Re-run full pipeline with conversation context
                    # 2. Just research the specific follow-up question
                    
                    # For now, let's re-run with conversation context
                    report, findings = run_research_pipeline(follow_up, st.session_state.conversation)
                    
                    # Update the displayed report
                    st.session_state.report = report
                    st.session_state.report_md_filepath = save_markdown_report(report.markdown_content, f"{st.session_state.conversation.topic}_followup")
                    
                    # Generate PDF
                    try:
                        st.session_state.report_pdf_filepath = markdown_to_pdf(report.markdown_content, f"{st.session_state.conversation.topic}_followup")
                    except Exception as e:
                        st.warning(f"PDF generation failed: {e}")
                        st.session_state.report_pdf_filepath = None
                    
                    st.session_state.conversation.add_assistant_message("Follow-up research complete.")
                    
                    st.success("Follow-up research complete!")
                    st.rerun()
        
        # Clear conversation button
        if st.button("Start New Research", use_container_width=True):
            st.session_state.conversation.clear()
            st.session_state.report = None
            st.session_state.report_md_filepath = None
            st.session_state.report_pdf_filepath = None
            st.rerun()


if __name__ == "__main__":
    # Run async functions in Streamlit
    import nest_asyncio
    nest_asyncio.apply()
    
    main()
