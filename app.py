"""
reqkg - Requirements Knowledge Graph Demo Application

This is the main entry point for the Streamlit demo application that showcases
an end-to-end requirements quality improvement workflow.
"""

import streamlit as st
import os
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="reqkg - Requirements Quality Demo",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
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
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .step-complete {
        color: #28a745;
    }
    .step-pending {
        color: #ffc107;
    }
    .step-failed {
        color: #dc3545;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'selected_dataset' not in st.session_state:
    st.session_state.selected_dataset = None
if 'demo_mode' not in st.session_state:
    st.session_state.demo_mode = True

def get_dataset_path():
    """Get the path to the currently selected dataset"""
    if st.session_state.selected_dataset:
        return Path("demo_assets/datasets") / st.session_state.selected_dataset
    return None

def get_reports_path():
    """Get the path to reports for the currently selected dataset"""
    if st.session_state.selected_dataset:
        return Path("demo_assets/reports") / st.session_state.selected_dataset
    return None

# Main page content
st.markdown('<div class="main-header">📊 reqkg - Requirements Quality Improvement</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">End-to-End Pipeline Dashboard</div>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("🔧 Configuration")
    
    # Demo mode toggle
    st.session_state.demo_mode = st.checkbox("Demo Mode", value=st.session_state.demo_mode, 
                                              help="Use built-in demo datasets")
    
    # Dataset selector
    st.subheader("Dataset Selection")
    
    demo_datasets_dir = Path("demo_assets/datasets")
    if demo_datasets_dir.exists() and st.session_state.demo_mode:
        datasets = [d.name for d in demo_datasets_dir.iterdir() if d.is_dir()]
        if datasets:
            selected = st.selectbox(
                "Select Demo Dataset",
                datasets,
                key='dataset_selector'
            )
            st.session_state.selected_dataset = selected
        else:
            st.warning("No demo datasets found")
    elif st.session_state.demo_mode:
        st.warning("Demo datasets directory not found")
    
    # Upload controls (placeholder)
    if not st.session_state.demo_mode:
        st.subheader("Upload Data")
        uploaded_file = st.file_uploader("Upload Requirements (CSV/XML)", type=['csv', 'xml'])
        if uploaded_file:
            st.info("Upload functionality coming soon")
    
    st.divider()
    st.caption("reqkg v1.0.0")

# Main content
if st.session_state.selected_dataset:
    dataset_path = get_dataset_path()
    
    st.success(f"✅ Dataset loaded: **{st.session_state.selected_dataset}**")
    
    # Load run metadata if available
    metadata_file = dataset_path / "run_metadata.json"
    if metadata_file.exists():
        import json
        with open(metadata_file, 'r') as f:
            metadata = json.load(f)
        
        # Display run information
        st.subheader("Pipeline Run Information")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Run ID", metadata.get('run_id', 'N/A'))
        with col2:
            st.metric("Date", metadata.get('run_date', 'N/A'))
        with col3:
            st.metric("Total Duration", f"{metadata.get('total_duration_seconds', 0):.1f}s")
        with col4:
            llm_enabled = "✅ Yes" if metadata.get('llm_enabled', False) else "❌ No"
            st.metric("LLM Enabled", llm_enabled)
        
        # Pipeline steps
        st.subheader("Pipeline Steps")
        
        steps = [
            {"name": "Import Data", "key": "import", "icon": "📥"},
            {"name": "Preprocessing", "key": "preprocess", "icon": "🔧"},
            {"name": "Deduplication", "key": "dedup", "icon": "🔍"},
            {"name": "Knowledge Graph", "key": "graph", "icon": "🕸️"},
            {"name": "GraphRAG Insights", "key": "graphrag", "icon": "🤖"},
            {"name": "Export", "key": "export", "icon": "📤"}
        ]
        
        step_timings = metadata.get('step_durations', {})
        
        for i, step in enumerate(steps):
            col1, col2, col3 = st.columns([1, 3, 1])
            
            with col1:
                status_icon = "✅" if step['key'] in step_timings else "⏸️"
                st.markdown(f"### {status_icon} {step['icon']}")
            
            with col2:
                st.markdown(f"**{step['name']}**")
                if step['key'] in step_timings:
                    duration = step_timings[step['key']]
                    st.caption(f"Duration: {duration:.2f}s")
                else:
                    st.caption("Not executed")
            
            with col3:
                if step['key'] in step_timings:
                    st.markdown('<span class="step-complete">Complete</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="step-pending">Pending</span>', unsafe_allow_html=True)
        
        # KPIs
        st.subheader("Key Performance Indicators")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Requirements Processed", metadata.get('total_requirements', 0))
        with col2:
            st.metric("Duplicates Found", metadata.get('duplicates_found', 0))
        with col3:
            st.metric("Graph Nodes", metadata.get('graph_nodes', 0))
        with col4:
            st.metric("Alerts Generated", metadata.get('alerts_count', 0))
        
        # Observability metrics
        if 'observability' in metadata:
            st.subheader("Observability Metrics")
            obs = metadata['observability']
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Tokens", f"{obs.get('total_tokens', 0):,}")
            with col2:
                st.metric("Estimated Cost", f"${obs.get('estimated_cost', 0):.4f}")
            with col3:
                st.metric("JSON Errors", obs.get('json_parse_errors', 0))
            with col4:
                st.metric("Fallback Count", obs.get('fallback_count', 0))
    
    else:
        st.info("No run metadata available. Explore the pages to view pipeline components.")
    
    # Quick navigation
    st.divider()
    st.subheader("📍 Quick Navigation")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.page_link("pages/1_Import_Data.py", label="📥 Import Data", use_container_width=True)
        st.page_link("pages/2_Preprocessing.py", label="🔧 Preprocessing", use_container_width=True)
    
    with col2:
        st.page_link("pages/3_Dedup_Results.py", label="🔍 Dedup Results", use_container_width=True)
        st.page_link("pages/4_Knowledge_Graph.py", label="🕸️ Knowledge Graph", use_container_width=True)
    
    with col3:
        st.page_link("pages/5_GraphRAG_Insights.py", label="🤖 GraphRAG Insights", use_container_width=True)
        st.page_link("pages/6_Exports.py", label="📤 Exports & Reports", use_container_width=True)

else:
    st.info("👈 Please select a dataset from the sidebar to begin")
    
    st.markdown("""
    ### Welcome to reqkg Demo
    
    This application demonstrates an end-to-end requirements quality improvement workflow:
    
    1. **Import Data**: Load requirements from Jira/R4J exports
    2. **Preprocessing**: Normalize and clean requirement data
    3. **Deduplication**: Identify and handle duplicate requirements
    4. **Knowledge Graph**: Build Neo4j graph representation
    5. **GraphRAG Insights**: Analyze conflicts, dependencies, and coherence
    6. **Exports**: Download results and view reports
    
    **Getting Started:**
    - Enable "Demo Mode" in the sidebar
    - Select a demo dataset to explore the workflow
    - Navigate through the pages to see each pipeline stage
    """)
