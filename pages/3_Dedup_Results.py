"""
Deduplication Results Page - View and explore duplicate requirement pairs
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.data_loader import load_pairs, load_requirements, filter_pairs
from utils.html_utils import embed_html_report, get_report_path

st.set_page_config(page_title="Dedup Results", page_icon="🔍", layout="wide")

st.title("🔍 Deduplication Results")
st.markdown("Explore detected duplicate requirement pairs")

# Check if dataset is selected
if not st.session_state.get('selected_dataset'):
    st.warning("Please select a dataset from the sidebar")
    st.stop()

dataset_path = Path("demo_assets/datasets") / st.session_state.selected_dataset
reports_path = Path("demo_assets/reports") / st.session_state.selected_dataset

# Load data
pairs_df = load_pairs(dataset_path)
requirements_df = load_requirements(dataset_path)

if pairs_df is not None:
    st.success(f"✅ Loaded {len(pairs_df)} requirement pairs")
    
    # Summary statistics
    st.subheader("Deduplication Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Pairs", len(pairs_df))
    
    with col2:
        if 'decision' in pairs_df.columns:
            duplicates = len(pairs_df[pairs_df['decision'] == 'duplicate'])
            st.metric("Duplicates Found", duplicates)
        else:
            st.metric("Duplicates Found", "N/A")
    
    with col3:
        if 'method' in pairs_df.columns:
            unique_methods = pairs_df['method'].nunique()
            st.metric("Methods Used", unique_methods)
        else:
            st.metric("Methods Used", "N/A")
    
    with col4:
        if 'score' in pairs_df.columns:
            avg_score = pairs_df['score'].mean()
            st.metric("Avg Similarity Score", f"{avg_score:.2f}")
        else:
            st.metric("Avg Similarity Score", "N/A")
    
    # Filters
    st.subheader("Filter Pairs")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if 'folders' in pairs_df.columns:
            # Extract unique folders from the folders column
            all_folders = set()
            for folders_str in pairs_df['folders'].dropna():
                if isinstance(folders_str, str):
                    all_folders.update([f.strip() for f in folders_str.split(',')])
            folders = ['All'] + sorted(list(all_folders))
            selected_folder = st.selectbox("Folder", folders)
        else:
            selected_folder = 'All'
    
    with col2:
        if 'method' in pairs_df.columns:
            methods = ['All'] + sorted(pairs_df['method'].unique().tolist())
            selected_method = st.selectbox("Method", methods)
        else:
            selected_method = 'All'
    
    with col3:
        if 'decision' in pairs_df.columns:
            decisions = ['All'] + sorted(pairs_df['decision'].unique().tolist())
            selected_decision = st.selectbox("Decision", decisions)
        else:
            selected_decision = 'All'
    
    with col4:
        if 'score' in pairs_df.columns:
            min_score = st.slider("Min Similarity Score", 0.0, 1.0, 0.0)
        else:
            min_score = 0.0
    
    # Apply filters
    filtered_df = filter_pairs(
        pairs_df,
        folder=selected_folder if selected_folder != 'All' else None,
        method=selected_method if selected_method != 'All' else None,
        min_score=min_score,
        max_score=1.0,
        decision=selected_decision if selected_decision != 'All' else None
    )
    
    st.info(f"Showing {len(filtered_df)} of {len(pairs_df)} pairs")
    
    # Display pairs table
    st.subheader("Pairs Table")
    
    # Select columns to display
    display_cols = []
    for col in ['req_a', 'req_b', 'method', 'score', 'decision', 'folders']:
        if col in filtered_df.columns:
            display_cols.append(col)
    
    if display_cols:
        st.dataframe(filtered_df[display_cols], use_container_width=True, height=400)
    else:
        st.dataframe(filtered_df, use_container_width=True, height=400)
    
    # Drill-down: Side-by-side comparison
    st.subheader("Side-by-Side Requirement Comparison")
    
    if len(filtered_df) > 0 and requirements_df is not None:
        # Create a selection list
        pair_options = []
        for idx, row in filtered_df.iterrows():
            req_a = row.get('req_a', 'N/A')
            req_b = row.get('req_b', 'N/A')
            score = row.get('score', 0)
            decision = row.get('decision', 'N/A')
            pair_options.append(f"{req_a} ↔ {req_b} (Score: {score:.2f}, {decision})")
        
        selected_pair = st.selectbox(
            "Select Pair to Compare",
            range(len(pair_options)),
            format_func=lambda i: pair_options[i]
        )
        
        pair_row = filtered_df.iloc[selected_pair]
        req_a_key = pair_row.get('req_a')
        req_b_key = pair_row.get('req_b')
        
        col1, col2 = st.columns(2)
        
        # Get requirement details
        if 'key' in requirements_df.columns:
            req_a = requirements_df[requirements_df['key'] == req_a_key]
            req_b = requirements_df[requirements_df['key'] == req_b_key]
            
            with col1:
                st.markdown(f"### Requirement A: {req_a_key}")
                if not req_a.empty:
                    req_a_data = req_a.iloc[0]
                    st.markdown(f"**Summary:** {req_a_data.get('summary', 'N/A')}")
                    desc_field = 'description' if 'description' in req_a_data else 'descriptionHTML'
                    if desc_field in req_a_data and pd.notna(req_a_data[desc_field]):
                        st.text_area("Description", req_a_data[desc_field], height=200, disabled=True, key='req_a_desc')
                    else:
                        st.write("No description")
                else:
                    st.warning("Requirement not found in dataset")
            
            with col2:
                st.markdown(f"### Requirement B: {req_b_key}")
                if not req_b.empty:
                    req_b_data = req_b.iloc[0]
                    st.markdown(f"**Summary:** {req_b_data.get('summary', 'N/A')}")
                    desc_field = 'description' if 'description' in req_b_data else 'descriptionHTML'
                    if desc_field in req_b_data and pd.notna(req_b_data[desc_field]):
                        st.text_area("Description", req_b_data[desc_field], height=200, disabled=True, key='req_b_desc')
                    else:
                        st.write("No description")
                else:
                    st.warning("Requirement not found in dataset")
        
        # Show pair metadata
        with st.expander("📊 Pair Metadata"):
            st.markdown(f"**Method:** {pair_row.get('method', 'N/A')}")
            st.markdown(f"**Score:** {pair_row.get('score', 'N/A')}")
            st.markdown(f"**Decision:** {pair_row.get('decision', 'N/A')}")
            if 'explanation' in pair_row and pd.notna(pair_row['explanation']):
                st.markdown(f"**Explanation:** {pair_row['explanation']}")
            if 'folders' in pair_row and pd.notna(pair_row['folders']):
                st.markdown(f"**Folders:** {pair_row['folders']}")
    
    elif len(filtered_df) > 0:
        st.warning("Requirements data not available for side-by-side comparison")
    
    # Dedup report
    st.divider()
    dedup_report_path = get_report_path(reports_path, "dedup_report.html")
    if dedup_report_path:
        embed_html_report(dedup_report_path, "Deduplication Report", height=500)
    else:
        st.info("No deduplication report available. Reports can be placed in `demo_assets/reports/{dataset_name}/dedup_report.html`")

else:
    st.error("Could not load pairs data")
    st.info("Expected file: `pairs.csv` in the dataset folder")
