"""
AI Project Risk Management System
Main Streamlit application with professional UI and workflow integration.
"""

import streamlit as st
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from workflow.workflow_builder import build_workflow, get_initial_state
from memory.memory_manager import HybridMemoryManager
from utils.pdf_processor import extract_text_from_pdf
from visualizations.risk_visualizations import (
    create_risk_heatmap,
    create_delay_gauge,
    create_timeline_chart,
    create_risk_breakdown_chart
)
from utils.export_utils import export_to_pdf, export_to_docx, export_to_pptx
import json
from datetime import datetime
import plotly.graph_objects as go


# Page configuration
st.set_page_config(
    page_title="AI Project Risk Management System",
    page_icon="⚠️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Advanced UI with HTML, CSS, and JavaScript
st.markdown("""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Subtle gradient background */
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* Main header with subtle animation */
    .main-header {
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        padding: 1.5rem 0;
        margin-bottom: 2rem;
        animation: fadeIn 0.8s ease-out;
        position: relative;
    }
    
    .main-header::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 50%;
        transform: translateX(-50%);
        width: 80px;
        height: 3px;
        background: linear-gradient(90deg, #667eea, #764ba2);
        border-radius: 2px;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    /* Section headers */
    .section-header {
        font-size: 1.6rem;
        font-weight: 600;
        color: #2c3e50;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #e0e0e0;
    }
    
    /* Risk score styling */
    .risk-score-high {
        color: #e74c3c;
        font-weight: 700;
        font-size: 1.3rem;
    }
    .risk-score-medium {
        color: #f39c12;
        font-weight: 700;
        font-size: 1.3rem;
    }
    .risk-score-low {
        color: #27ae60;
        font-weight: 700;
        font-size: 1.3rem;
    }
    
    /* Progress items with subtle animation */
    .progress-item {
        padding: 0.75rem 1rem;
        margin: 0.5rem 0;
        border-radius: 8px;
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        border-left: 4px solid #667eea;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        transition: all 0.3s ease;
        animation: slideIn 0.5s ease-out;
    }
    
    .progress-item:hover {
        transform: translateX(5px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    
    @keyframes slideIn {
        from { opacity: 0; transform: translateX(-20px); }
        to { opacity: 1; transform: translateX(0); }
    }
    
    /* Memory indicator */
    .memory-indicator {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        color: #155724;
        padding: 1rem;
        border-radius: 10px;
        border: 1px solid #c3e6cb;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(40, 167, 69, 0.15);
        animation: fadeIn 0.6s ease-out;
    }
    
    /* Button enhancements */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.7rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
    }
    
    .stButton > button:disabled {
        background: #ccc;
        box-shadow: none;
    }
    
    /* Input fields */
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 2px solid #e0e0e0;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: rgba(255, 255, 255, 0.98);
        box-shadow: 2px 0 10px rgba(0,0,0,0.05);
    }
    
    /* Subheader in sidebar */
    h3 {
        color: #667eea;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    
    /* Expander headers */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        border-radius: 8px;
        padding: 0.75rem 1rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .streamlit-expanderHeader:hover {
        background: linear-gradient(135deg, #e9ecef 0%, #dee2e6 100%);
    }
    
    /* Success/Error messages */
    .stSuccess {
        border-radius: 8px;
        animation: slideDown 0.4s ease-out;
    }
    
    .stError {
        border-radius: 8px;
        animation: slideDown 0.4s ease-out;
    }
    
    @keyframes slideDown {
        from { opacity: 0; transform: translateY(-10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    /* Info boxes */
    .stInfo {
        border-radius: 10px;
        border-left: 4px solid #667eea;
        animation: fadeIn 0.5s ease-out;
    }
    
    /* Divider styling */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #667eea, transparent);
        margin: 1.5rem 0;
    }
    
    /* File uploader area */
    .uploadedFile {
        border-radius: 8px;
        padding: 1rem;
        background: #f8f9fa;
        transition: all 0.3s ease;
    }
    
    /* Main content area */
    .main .block-container {
        padding-top: 2rem;
        animation: fadeIn 0.6s ease-out;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_resource
def initialize_memory():
    """Initialize the hybrid memory manager (cached)."""
    return HybridMemoryManager()


@st.cache_resource
def initialize_workflow():
    """Initialize the workflow (cached)."""
    return build_workflow()


def display_report(report: dict, from_memory: bool = False, memory_type: str = "none"):
    """Display the risk analysis report in expandable sections with visualizations."""
    
    if from_memory:
        memory_badge = "Exact Match" if memory_type == "exact" else "Semantic Match"
        st.markdown(
            f'<div class="memory-indicator">📚 <strong>Retrieved from Memory ({memory_badge}):</strong> This response was fetched from ChromaDB.</div>',
            unsafe_allow_html=True
        )
    
    # Export buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        try:
            pdf_buffer = export_to_pdf(report)
            st.download_button(
                label="📄 Export PDF",
                data=pdf_buffer,
                file_name=f"risk_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                mime="application/pdf"
            )
        except ImportError as e:
            st.warning("📄 PDF export requires `reportlab`. Install with: `pip install reportlab`")
        except Exception as e:
            st.warning(f"PDF export error: {str(e)}")
    
    with col2:
        try:
            docx_buffer = export_to_docx(report)
            st.download_button(
                label="📝 Export DOCX",
                data=docx_buffer,
                file_name=f"risk_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
        except ImportError as e:
            st.warning("📝 DOCX export requires `python-docx`. Install with: `pip install python-docx`")
        except Exception as e:
            st.warning(f"DOCX export error: {str(e)}")
    
    with col3:
        try:
            pptx_buffer = export_to_pptx(report)
            st.download_button(
                label="📊 Export PPTX",
                data=pptx_buffer,
                file_name=f"risk_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx",
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
            )
        except ImportError as e:
            st.warning("📊 PPTX export requires `python-pptx`. Install with: `pip install python-pptx`")
        except Exception as e:
            st.warning(f"PPTX export error: {str(e)}")
    
    st.divider()
    
    # Executive Summary
    with st.expander("📊 Executive Summary", expanded=True):
        exec_summary = report.get("Executive Summary", {})
        st.write(f"**Project Domain:** {exec_summary.get('project_domain', 'N/A')}")
        st.write(f"**Generated At:** {exec_summary.get('generated_at', 'N/A')}")
        st.write(f"**Overall Assessment:** {exec_summary.get('overall_assessment', 'N/A')}")
        
        key_findings = exec_summary.get('key_findings', [])
        if key_findings:
            st.write("**Key Findings:**")
            for finding in key_findings:
                st.write(f"  • {finding}")
    
    # Risk Breakdown with Visualizations
    with st.expander("⚠️ Risk Breakdown", expanded=True):
        risk_breakdown = report.get("Risk Breakdown", {})
        overall_score = risk_breakdown.get("overall_risk_score", 0)
        risk_level = risk_breakdown.get("risk_level", "Unknown")
        
        # Color-coded risk score
        if overall_score >= 70:
            score_class = "risk-score-high"
        elif overall_score >= 40:
            score_class = "risk-score-medium"
        else:
            score_class = "risk-score-low"
        
        st.markdown(f'<p class="{score_class}">**Overall Risk Score:** {overall_score:.1f}/100</p>', unsafe_allow_html=True)
        st.write(f"**Risk Level:** {risk_level}")
        
        # Visualizations
        col1, col2 = st.columns(2)
        with col1:
            try:
                heatmap_fig = create_risk_heatmap(risk_breakdown)
                st.plotly_chart(heatmap_fig, use_container_width=True)
            except Exception as e:
                st.warning(f"Could not generate heatmap: {str(e)}")
        
        with col2:
            try:
                breakdown_fig = create_risk_breakdown_chart(risk_breakdown)
                st.plotly_chart(breakdown_fig, use_container_width=True)
            except Exception as e:
                st.warning(f"Could not generate breakdown chart: {str(e)}")
        
        # Risk categories
        risk_categories = risk_breakdown.get("risk_categories", {})
        if risk_categories:
            st.write("**Risk Categories:**")
            for category, details in risk_categories.items():
                if isinstance(details, dict):
                    cat_score = details.get("score", 0)
                    cat_desc = details.get("description", "")
                    explanation = details.get("explanation", "")
                    st.write(f"  - **{category.replace('_', ' ').title()}:** {cat_score}/100")
                    st.write(f"    {cat_desc}")
                    if explanation:
                        st.caption(f"    *Explanation: {explanation}*")
        
        # Mitigation strategies
        mitigation = risk_breakdown.get("mitigation_strategies", [])
        if mitigation:
            st.write("**Mitigation Strategies:**")
            for strategy in mitigation:
                if isinstance(strategy, dict):
                    priority = strategy.get("priority", "medium")
                    strategy_text = strategy.get("strategy", "")
                    rationale = strategy.get("rationale", "")
                    st.write(f"  • [{priority.upper()}] {strategy_text}")
                    if rationale:
                        st.caption(f"    *Rationale: {rationale}*")
    
    # Explainability section (separate expander, not nested)
    risk_breakdown = report.get("Risk Breakdown", {})
    explainability = risk_breakdown.get("explainability", {})
    if explainability:
        with st.expander("🔍 Explainability", expanded=False):
            st.write(f"**Score Calculation Method:** {explainability.get('score_calculation_method', 'N/A')}")
            st.write(f"**Confidence Level:** {explainability.get('confidence_level', 'N/A')}")
            key_factors = explainability.get("key_factors", [])
            if key_factors:
                st.write("**Key Factors:**")
                for factor in key_factors:
                    st.write(f"  • {factor}")
            assumptions = explainability.get("assumptions", [])
            if assumptions:
                st.write("**Assumptions:**")
                for assumption in assumptions:
                    st.write(f"  • {assumption}")
    
    # Project Tracking with Visualizations
    with st.expander("📈 Project Tracking", expanded=False):
        project_tracking = report.get("Project Tracking", {})
        delay_prob = project_tracking.get("delay_probability", 0)
        project_health = project_tracking.get("project_health", "Unknown")
        
        # Delay probability gauge
        col1, col2 = st.columns([1, 2])
        with col1:
            try:
                gauge_fig = create_delay_gauge(delay_prob)
                st.plotly_chart(gauge_fig, use_container_width=True)
            except Exception as e:
                st.warning(f"Could not generate gauge: {str(e)}")
        
        with col2:
            st.write(f"**Delay Probability:** {delay_prob:.1f}%")
            st.write(f"**Project Health:** {project_health}")
            progress = project_tracking.get("progress_assessment", "")
            if progress:
                st.write(f"**Progress Assessment:** {progress}")
        
        # Timeline chart
        try:
            timeline_fig = create_timeline_chart(project_tracking)
            st.plotly_chart(timeline_fig, use_container_width=True)
        except Exception as e:
            st.warning(f"Could not generate timeline chart: {str(e)}")
        
        timeline_risks = project_tracking.get("timeline_risks", [])
        if timeline_risks:
            st.write("**Timeline Risks:**")
            for risk in timeline_risks:
                if isinstance(risk, dict):
                    risk_factor = risk.get("risk_factor", "")
                    impact = risk.get("impact", "")
                    prob = risk.get("probability", 0)
                    st.write(f"  • {risk_factor} (Impact: {impact}, Probability: {prob}%)")
    
    # Recommendations
    with st.expander("💡 Recommendations", expanded=False):
        recommendations = report.get("Recommendations", {})
        
        immediate = recommendations.get("immediate_actions", [])
        if immediate:
            st.write("**Immediate Actions:**")
            for action in immediate:
                st.write(f"  • {action}")
        
        short_term = recommendations.get("short_term_actions", [])
        if short_term:
            st.write("**Short-term Actions:**")
            for action in short_term:
                st.write(f"  • {action}")
        
        long_term = recommendations.get("long_term_actions", [])
        if long_term:
            st.write("**Long-term Actions:**")
            for action in long_term:
                st.write(f"  • {action}")
        
        priority_areas = recommendations.get("priority_focus_areas", [])
        if priority_areas:
            st.write("**Priority Focus Areas:**")
            for area in priority_areas:
                st.write(f"  • {area}")
    
    # Final Risk Score
    with st.expander("🎯 Final Risk Score", expanded=False):
        final_score = report.get("Final Risk Score", {})
        score = final_score.get("score", 0)
        interpretation = final_score.get("interpretation", "")
        confidence = final_score.get("confidence_level", "medium")
        
        if score >= 70:
            score_class = "risk-score-high"
        elif score >= 40:
            score_class = "risk-score-medium"
        else:
            score_class = "risk-score-low"
        
        st.markdown(f'<p class="{score_class}">**Final Risk Score:** {score:.1f}/100</p>', unsafe_allow_html=True)
        st.write(f"**Interpretation:** {interpretation}")
        st.write(f"**Confidence Level:** {confidence.upper()}")
    
    # Raw JSON view
    with st.expander("🔍 Raw JSON Report", expanded=False):
        st.json(report)


def main():
    """Main application function."""
    
    # Enhanced Header
    st.markdown("""
    <div class="main-header">
        <div style="display: flex; align-items: center; justify-content: center; gap: 1rem;">
            <span style="font-size: 2.5rem;">⚠️</span>
            <span>AI Project Risk Management System</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize memory manager early (before sidebar uses it)
    try:
        memory_manager = initialize_memory()
    except Exception as e:
        st.error(f"Error initializing memory manager: {str(e)}")
        memory_manager = None
    
    # Sidebar
    with st.sidebar:
        
        # Load API keys from .env file
        groq_api_key = os.getenv("GROQ_API_KEY")
        tavily_api_key = os.getenv("TAVILY_API_KEY")

        # Enhanced subheader
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 0.75rem 1rem;
            border-radius: 10px;
            margin-bottom: 1.5rem;
            text-align: center;
            color: white;
            font-weight: 600;
            font-size: 1.2rem;
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.25);
        ">
            📋 Project Input
        </div>
        """, unsafe_allow_html=True)
        
        # Option 1: Text input
        project_domain = st.text_input(
            "Project Domain (Text Input)",
            placeholder="e.g., AI-Powered E-commerce Platform",
            help="Enter the project domain you want to analyze"
        )
        
        st.markdown("""
        <div style="
            text-align: center;
            margin: 1.5rem 0;
            font-weight: 500;
            color: #667eea;
            font-size: 1rem;
        ">
            ─── OR ───
        </div>
        """, unsafe_allow_html=True)
        
        # Option 2: PDF upload
        uploaded_pdf = st.file_uploader(
            "Upload Project Domain PDF",
            type=["pdf"],
            help="Upload a PDF file containing your project domain information"
        )
        
        # Extract text from PDF if uploaded
        pdf_extracted_text = None
        if uploaded_pdf is not None:
            try:
                with st.spinner("📄 Extracting text from PDF..."):
                    pdf_extracted_text = extract_text_from_pdf(uploaded_pdf)
                    # Store in session state for use in main content area
                    st.session_state['pdf_extracted_text'] = pdf_extracted_text
                    if pdf_extracted_text:
                        st.success(f"✅ PDF processed successfully! Extracted {len(pdf_extracted_text)} characters.")
                        # Use PDF text as project domain if text input is empty
                        if not project_domain:
                            project_domain = pdf_extracted_text
                            st.session_state['project_domain_from_pdf'] = pdf_extracted_text
                        else:
                            # If both are provided, combine them
                            project_domain = f"{project_domain}\n\n{pdf_extracted_text}"
                            st.session_state['project_domain_from_pdf'] = project_domain
                    else:
                        st.warning("⚠️ No text could be extracted from the PDF.")
                        st.session_state['pdf_extracted_text'] = None
            except Exception as e:
                st.error(f"❌ Error processing PDF: {str(e)}")
                st.session_state['pdf_extracted_text'] = None
        else:
            # Clear session state if no PDF is uploaded
            if 'pdf_extracted_text' in st.session_state:
                st.session_state['pdf_extracted_text'] = None
        
        # Show preview if PDF text was extracted
        if pdf_extracted_text and uploaded_pdf:
            with st.expander("📄 Preview Extracted PDF Text", expanded=False):
                # Show first 500 characters as preview
                preview_text = pdf_extracted_text[:500] + "..." if len(pdf_extracted_text) > 500 else pdf_extracted_text
                st.text(preview_text)
        
        st.divider()
        
        # Store uploaded PDF in session state
        if uploaded_pdf is not None:
            st.session_state['uploaded_pdf'] = uploaded_pdf
        else:
            st.session_state['uploaded_pdf'] = None
        
        # Determine if we have valid input
        has_input = bool(project_domain) or bool(st.session_state.get('pdf_extracted_text', None))
        
        # Run Analysis button
        run_analysis = st.button(
            "🚀 Run Risk Analysis",
            type="primary",
            use_container_width=True,
            disabled=not has_input or not groq_api_key
        )
        
        st.divider()
        
        # Memory stats in sidebar
        if memory_manager:
            try:
                memory_stats = memory_manager.get_stats()
                with st.expander("📊 Memory Statistics", expanded=False):
                    st.metric("Total Queries", memory_stats.get("total_queries", 0))
                    st.metric("Exact Hit Rate", f"{memory_stats.get('exact_hit_rate', 0)*100:.1f}%")
                    st.metric("Semantic Hit Rate", f"{memory_stats.get('semantic_hit_rate', 0)*100:.1f}%")
                    st.metric("Miss Rate", f"{memory_stats.get('miss_rate', 0)*100:.1f}%")
            except Exception as e:
                st.warning(f"Could not load memory statistics: {str(e)}")
        
        # Info section
        st.info("""
        **How it works:**
        1. Enter your project domain (text or PDF)
        2. Click "Run Risk Analysis"
        3. System checks memory (exact + semantic match)
        4. If not found, runs enhanced multi-agent workflow
        5. Results are stored for future queries
        
        **Input Options:**
        - Text input: Type your project domain directly
        - PDF upload: Upload a PDF containing project information
        
        **Note:** API keys are loaded from .env file
        - GROQ_API_KEY (required)
        - TAVILY_API_KEY (optional, for web search)
        """)
    
    # Main content area
    groq_api_key = os.getenv("GROQ_API_KEY")
    tavily_api_key = os.getenv("TAVILY_API_KEY")
    
    if not groq_api_key:
        st.error("❌ GROQ_API_KEY not found in .env file. Please add it to your .env file.")
        st.info("""
        **Setup Instructions:**
        1. Create a `.env` file in the project root directory
        2. Add the following lines:
           ```
           GROQ_API_KEY=your-groq-api-key-here
           TAVILY_API_KEY=your-tavily-api-key-here
           ```
        3. Restart the application
        """)
        return
    
    # Re-check project domain (in case PDF was uploaded)
    # Get PDF text from session state if available
    pdf_text = st.session_state.get('pdf_extracted_text', None)
    if pdf_text and not project_domain:
        project_domain = pdf_text
    elif pdf_text and project_domain:
        # If both text and PDF are provided, use the combined version from session state
        project_domain = st.session_state.get('project_domain_from_pdf', project_domain)
    
    if not project_domain:
        st.info("👈 Enter a project domain (text or PDF) in the sidebar to start the risk analysis.")
        return
    
    # Initialize workflow (memory_manager already initialized above)
    try:
        workflow = initialize_workflow()
    except Exception as e:
        st.error(f"Error initializing workflow: {str(e)}")
        return
    
    if not memory_manager:
        st.error("Memory manager not initialized. Please check the error messages above.")
        return
    
    # Check if query exists in memory
    if run_analysis:
        with st.spinner("🔍 Checking memory for previous analysis..."):
            cached_response, memory_type = memory_manager.retrieve(project_domain)
        
        if cached_response:
            memory_badge = "exact match" if memory_type == "exact" else "semantic match"
            st.success(f"✅ Found previous analysis in memory ({memory_badge})!")
            display_report(cached_response, from_memory=True, memory_type=memory_type)
        else:
            # Run the workflow
            st.info("🔄 No previous analysis found. Running new analysis...")
            
            # Initialize state
            initial_state = get_initial_state(project_domain)
            # Add Tavily API key to state if available from .env
            if tavily_api_key:
                initial_state["tavily_api_key"] = tavily_api_key
            
            # Progress tracking
            progress_container = st.container()
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Agent status indicators
            agent_status = {
                "analyze_market": "⏳ Pending",
                "score_risk": "⏳ Pending",
                "track_project": "⏳ Pending",
                "generate_report": "⏳ Pending",
                "handle_error": "⏳ Pending"
            }
            
            status_display = st.empty()
            
            try:
                # Execute workflow
                with st.spinner("🔄 Executing workflow..."):
                    final_state = workflow.invoke(initial_state)
                
                # Update progress display
                progress_bar.progress(100)
                status_text.success("✅ Workflow completed!")
                
                # Display workflow progress
                workflow_progress = final_state.get("workflow_progress", [])
                if workflow_progress:
                    with status_display.container():
                        st.subheader("📊 Workflow Progress")
                        for progress_item in workflow_progress:
                            st.markdown(f'<div class="progress-item">{progress_item}</div>', unsafe_allow_html=True)
                
                # Check for errors
                if final_state.get("error"):
                    st.error(f"⚠️ Error occurred: {final_state.get('error')}")
                
                # Display report
                report = final_state.get("report", {})
                if report:
                    st.divider()
                    st.subheader("📄 Risk Analysis Report")
                    
                    # Check for crisis plan or schedule optimization
                    crisis_plan = final_state.get("crisis_plan", {})
                    schedule_optimization = final_state.get("schedule_optimization", {})
                    
                    if crisis_plan:
                        with st.expander("🚨 Crisis Management Plan", expanded=True):
                            st.warning("**CRITICAL RISK DETECTED** - Crisis management plan generated")
                            st.json(crisis_plan)
                    
                    if schedule_optimization:
                        with st.expander("⏱️ Schedule Optimization Plan", expanded=True):
                            st.warning("**HIGH DELAY PROBABILITY** - Schedule optimization plan generated")
                            st.json(schedule_optimization)
                    
                    display_report(report, from_memory=False, memory_type="none")
                    
                    # Store in memory
                    memory_manager.store(project_domain, report)
                    st.success("💾 Report saved to memory for future queries.")
                    
                    # Show memory stats
                    memory_stats = memory_manager.get_stats()
                    with st.expander("📊 Memory Statistics", expanded=False):
                        st.json(memory_stats)
                else:
                    st.warning("⚠️ No report generated. Please check the error messages.")
                    
            except Exception as e:
                st.error(f"❌ Error executing workflow: {str(e)}")
                st.exception(e)
    
    # Workflow visualization
    with st.expander("🔄 Enhanced Workflow Visualization", expanded=False):
        st.markdown("""
        **Enhanced Multi-Agent Workflow with Conditional Routing:**
        
        ```
        analyze_market → analyze_finance → analyze_tech → score_risk → track_project
                                                                    ↓
                                            [Conditional Routing]
                                                                    ↓
                        ┌───────────────────────────────────────────┴───────────────┐
                        │                                                           │
            If risk > 75%                    If delay > 60%                    Normal Flow
                        │                                                           │
                        ↓                                                           ↓
            crisis_management          schedule_optimizer                  generate_report
                        │                                                           │
                        └───────────────────────────┬───────────────────────────────┘
                                                    ↓
                                            handle_error → END
        ```
        
        **Agent Functions:**
        - **analyze_market**: Analyzes market trends and risk indicators
        - **analyze_finance**: Analyzes financial risks (cost overrun, ROI, budget)
        - **analyze_tech**: Analyzes technology risks (stack maturity, security, scalability)
        - **score_risk**: Computes comprehensive risk scores with explainability
        - **track_project**: Evaluates project progress and delay probability
        - **crisis_management**: Emergency mitigation (triggered when risk > 75)
        - **schedule_optimizer**: Timeline optimization (triggered when delay > 60%)
        - **generate_report**: Produces structured JSON report
        - **handle_error**: Handles exceptions and ensures stable output
        
        **Memory System:**
        - **Exact Match**: MD5-hashed queries for instant retrieval
        - **Semantic Match**: Embedding-based similarity search (≥0.85 threshold)
        """)


if __name__ == "__main__":
    main()

