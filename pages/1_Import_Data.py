"""
Import Data Page - View and analyze imported requirements data
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.data_loader import load_requirements, load_metadata, get_folder_distribution
from utils.html_utils import embed_html_report, get_report_path

st.set_page_config(page_title="Import Data", page_icon="📥", layout="wide")

st.title("📥 Import Data")
st.markdown("View and analyze imported requirements from Jira/R4J exports")

# Check if dataset is selected
if not st.session_state.get('selected_dataset'):
    st.warning("Please select a dataset from the sidebar")
    st.stop()

dataset_path = Path("demo_assets/datasets") / st.session_state.selected_dataset
reports_path = Path("demo_assets/reports") / st.session_state.selected_dataset

# Load data
requirements_df = load_requirements(dataset_path)
metadata = load_metadata(dataset_path)

if requirements_df is not None:
    st.success(f"✅ Loaded {len(requirements_df)} requirements")
    
    # Display summary statistics
    st.subheader("Summary Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Requirements", len(requirements_df))
    
    with col2:
        if 'status' in requirements_df.columns:
            unique_statuses = requirements_df['status'].nunique()
            st.metric("Unique Statuses", unique_statuses)
        else:
            st.metric("Unique Statuses", "N/A")
    
    with col3:
        if 'type' in requirements_df.columns or 'issueType' in requirements_df.columns:
            type_col = 'type' if 'type' in requirements_df.columns else 'issueType'
            unique_types = requirements_df[type_col].nunique()
            st.metric("Unique Types", unique_types)
        else:
            st.metric("Unique Types", "N/A")
    
    with col4:
        if 'folder_path' in requirements_df.columns:
            unique_folders = requirements_df['folder_path'].nunique()
            st.metric("Folders", unique_folders)
        else:
            st.metric("Folders", "N/A")
    
    # Folder distribution chart
    if 'folder_path' in requirements_df.columns:
        st.subheader("Folder Distribution")
        
        folder_dist = get_folder_distribution(requirements_df)
        
        if not folder_dist.empty:
            import altair as alt
            
            chart = alt.Chart(folder_dist).mark_bar().encode(
                x=alt.X('count:Q', title='Number of Requirements'),
                y=alt.Y('folder:N', title='Folder', sort='-x'),
                tooltip=['folder', 'count']
            ).properties(
                height=max(300, len(folder_dist) * 25)
            )
            
            st.altair_chart(chart, use_container_width=True)
    
    # Requirements preview
    st.subheader("Requirements Preview")
    
    # Add filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if 'folder_path' in requirements_df.columns:
            folders = ['All'] + sorted(requirements_df['folder_path'].dropna().unique().tolist())
            selected_folder = st.selectbox("Filter by Folder", folders)
        else:
            selected_folder = 'All'
    
    with col2:
        if 'status' in requirements_df.columns:
            statuses = ['All'] + sorted(requirements_df['status'].dropna().unique().tolist())
            selected_status = st.selectbox("Filter by Status", statuses)
        else:
            selected_status = 'All'
    
    with col3:
        if 'type' in requirements_df.columns or 'issueType' in requirements_df.columns:
            type_col = 'type' if 'type' in requirements_df.columns else 'issueType'
            types = ['All'] + sorted(requirements_df[type_col].dropna().unique().tolist())
            selected_type = st.selectbox("Filter by Type", types)
        else:
            selected_type = 'All'
    
    # Apply filters
    filtered_df = requirements_df.copy()
    
    if selected_folder != 'All' and 'folder_path' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['folder_path'] == selected_folder]
    
    if selected_status != 'All' and 'status' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['status'] == selected_status]
    
    if selected_type != 'All':
        type_col = 'type' if 'type' in filtered_df.columns else 'issueType'
        if type_col in filtered_df.columns:
            filtered_df = filtered_df[filtered_df[type_col] == selected_type]
    
    st.info(f"Showing {len(filtered_df)} of {len(requirements_df)} requirements")
    
    # Display table
    st.dataframe(filtered_df, use_container_width=True, height=400)
    
    # Detailed view
    st.subheader("Detailed Requirement View")
    
    if len(filtered_df) > 0:
        if 'key' in filtered_df.columns:
            selected_key = st.selectbox(
                "Select Requirement",
                filtered_df['key'].tolist()
            )
            
            req = filtered_df[filtered_df['key'] == selected_key].iloc[0]
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Key:**")
                st.write(req.get('key', 'N/A'))
                
                st.markdown("**Summary:**")
                st.write(req.get('summary', 'N/A'))
                
                if 'status' in req:
                    st.markdown("**Status:**")
                    st.write(req['status'])
                
                if 'type' in req or 'issueType' in req:
                    st.markdown("**Type:**")
                    type_val = req.get('type', req.get('issueType', 'N/A'))
                    st.write(type_val)
            
            with col2:
                if 'folder_path' in req:
                    st.markdown("**Folder:**")
                    st.write(req['folder_path'])
                
                if 'assignee' in req:
                    st.markdown("**Assignee:**")
                    st.write(req['assignee'])
            
            # Description
            st.markdown("**Description:**")
            desc_field = 'description' if 'description' in req else 'descriptionHTML'
            if desc_field in req and pd.notna(req[desc_field]):
                st.text_area("", req[desc_field], height=200, disabled=True)
            else:
                st.write("No description available")
    
    # Import report
    st.divider()
    import_report_path = get_report_path(reports_path, "import_report.html")
    if import_report_path:
        embed_html_report(import_report_path, "Import Report", height=500)
    else:
        st.info("No import report available for this dataset")

else:
    st.error("Could not load requirements data")
    st.info("Expected file: `requirements.csv` in the dataset folder")
