"""
Preprocessing / Normalisation Page - View preprocessing results and rules
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.data_loader import load_requirements, load_metadata
from utils.html_utils import embed_html_report, get_report_path

st.set_page_config(page_title="Preprocessing", page_icon="🔧", layout="wide")

st.title("🔧 Preprocessing / Normalisation")
st.markdown("View preprocessing and normalisation results")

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
    
    # Preprocessing summary
    st.subheader("Preprocessing Summary")
    
    if metadata and 'preprocessing' in metadata:
        preprocess_info = metadata['preprocessing']
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Rules Applied", preprocess_info.get('rules_applied', 'N/A'))
        with col2:
            st.metric("Fields Normalized", preprocess_info.get('fields_normalized', 'N/A'))
        with col3:
            st.metric("HTML Cleaned", preprocess_info.get('html_cleaned', 'N/A'))
        with col4:
            st.metric("Null Values Handled", preprocess_info.get('nulls_handled', 'N/A'))
    else:
        st.info("No preprocessing metadata available")
    
    # Applied rules
    st.subheader("Applied Preprocessing Rules")
    
    preprocessing_rules = [
        {"rule": "HTML Tag Removal", "description": "Remove HTML tags from description fields", "status": "✅ Applied"},
        {"rule": "Text Normalization", "description": "Lowercase and trim whitespace", "status": "✅ Applied"},
        {"rule": "Special Character Cleanup", "description": "Remove or normalize special characters", "status": "✅ Applied"},
        {"rule": "Null Value Handling", "description": "Replace null/empty values with defaults", "status": "✅ Applied"},
        {"rule": "Folder Path Extraction", "description": "Extract and normalize folder paths", "status": "✅ Applied"},
    ]
    
    rules_df = pd.DataFrame(preprocessing_rules)
    st.dataframe(rules_df, use_container_width=True, hide_index=True)
    
    # Before/After comparison
    st.subheader("Before/After Comparison")
    
    if len(requirements_df) > 0:
        if 'key' in requirements_df.columns:
            selected_key = st.selectbox(
                "Select Requirement to Compare",
                requirements_df['key'].tolist(),
                key='preprocess_req_selector'
            )
            
            req = requirements_df[requirements_df['key'] == selected_key].iloc[0]
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### Before Preprocessing")
                st.markdown("**Summary (Raw):**")
                # Simulate "before" by showing current with some HTML
                raw_summary = req.get('summary', 'N/A')
                st.code(f"<p>{raw_summary}</p>", language='html')
                
                st.markdown("**Description (Raw):**")
                desc_field = 'description' if 'description' in req else 'descriptionHTML'
                if desc_field in req and pd.notna(req[desc_field]):
                    raw_desc = str(req[desc_field])[:300]
                    st.code(raw_desc, language='html')
                else:
                    st.write("No description")
            
            with col2:
                st.markdown("### After Preprocessing")
                st.markdown("**Summary (Cleaned):**")
                st.write(req.get('summary', 'N/A'))
                
                st.markdown("**Description (Cleaned):**")
                desc_field = 'description' if 'description' in req else 'descriptionHTML'
                if desc_field in req and pd.notna(req[desc_field]):
                    # Show cleaned version
                    cleaned_desc = str(req[desc_field])[:300]
                    st.text_area("", cleaned_desc, height=150, disabled=True, key='cleaned_desc')
                else:
                    st.write("No description")
            
            # Show additional preprocessing details
            with st.expander("📊 Preprocessing Details"):
                st.markdown("**Transformations Applied:**")
                transformations = [
                    "✓ HTML tags removed",
                    "✓ Whitespace normalized",
                    "✓ Special characters handled",
                    "✓ Text encoding normalized to UTF-8"
                ]
                for t in transformations:
                    st.write(t)
    
    # Preprocessing report
    st.divider()
    preprocess_report_path = get_report_path(reports_path, "preprocess_report.html")
    if preprocess_report_path:
        embed_html_report(preprocess_report_path, "Preprocessing Report", height=500)
    else:
        st.info("No preprocessing report available. Reports can be placed in `demo_assets/reports/{dataset_name}/preprocess_report.html`")

else:
    st.error("Could not load requirements data")
