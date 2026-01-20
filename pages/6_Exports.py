"""
Exports and Reports Page - Download results and view observability metrics
"""

import streamlit as st
import pandas as pd
import json
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.data_loader import load_pairs, load_alerts, load_metadata, load_graph_stats

st.set_page_config(page_title="Exports & Reports", page_icon="📤", layout="wide")

st.title("📤 Exports & Reports")
st.markdown("Download pipeline results and view observability metrics")

# Check if dataset is selected
if not st.session_state.get('selected_dataset'):
    st.warning("Please select a dataset from the sidebar")
    st.stop()

dataset_path = Path("demo_assets/datasets") / st.session_state.selected_dataset
reports_path = Path("demo_assets/reports") / st.session_state.selected_dataset

# Load data
pairs_df = load_pairs(dataset_path)
alerts = load_alerts(dataset_path)
metadata = load_metadata(dataset_path)
graph_stats = load_graph_stats(dataset_path)

# Downloads section
st.subheader("📥 Download Pipeline Outputs")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### Deduplication Pairs")
    if pairs_df is not None:
        csv_data = pairs_df.to_csv(index=False)
        st.download_button(
            label="Download pairs.csv",
            data=csv_data,
            file_name=f"pairs_{st.session_state.selected_dataset}.csv",
            mime="text/csv",
            use_container_width=True
        )
        st.caption(f"{len(pairs_df)} pairs")
    else:
        st.info("No pairs data available")

with col2:
    st.markdown("### GraphRAG Alerts")
    if alerts is not None:
        json_data = json.dumps(alerts, indent=2)
        st.download_button(
            label="Download alerts.json",
            data=json_data,
            file_name=f"alerts_{st.session_state.selected_dataset}.json",
            mime="application/json",
            use_container_width=True
        )
        st.caption(f"{len(alerts)} alerts")
    else:
        st.info("No alerts data available")

with col3:
    st.markdown("### Run Metadata")
    if metadata is not None:
        json_data = json.dumps(metadata, indent=2)
        st.download_button(
            label="Download metadata.json",
            data=json_data,
            file_name=f"metadata_{st.session_state.selected_dataset}.json",
            mime="application/json",
            use_container_width=True
        )
        st.caption("Run information")
    else:
        st.info("No metadata available")

# Graph stats download
if graph_stats is not None:
    st.markdown("### Graph Statistics")
    json_data = json.dumps(graph_stats, indent=2)
    st.download_button(
        label="Download graph_stats.json",
        data=json_data,
        file_name=f"graph_stats_{st.session_state.selected_dataset}.json",
        mime="application/json"
    )

st.divider()

# Observability metrics
st.subheader("📊 Observability Metrics")

if metadata and 'observability' in metadata:
    obs = metadata['observability']
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Tokens Used", f"{obs.get('total_tokens', 0):,}")
        st.caption("LLM API calls")
    
    with col2:
        st.metric("Estimated Cost", f"${obs.get('estimated_cost', 0):.4f}")
        st.caption("API cost (USD)")
    
    with col3:
        st.metric("JSON Parse Errors", obs.get('json_parse_errors', 0))
        st.caption("Invalid JSON responses")
    
    with col4:
        st.metric("Fallback Count", obs.get('fallback_count', 0))
        st.caption("Used fallback logic")
    
    # Detailed breakdown
    st.markdown("### Token Usage Breakdown")
    
    if 'token_breakdown' in obs:
        breakdown_data = []
        for stage, tokens in obs['token_breakdown'].items():
            breakdown_data.append({
                "Pipeline Stage": stage,
                "Tokens": tokens,
                "Percentage": f"{(tokens / obs.get('total_tokens', 1)) * 100:.1f}%"
            })
        
        breakdown_df = pd.DataFrame(breakdown_data)
        st.dataframe(breakdown_df, use_container_width=True, hide_index=True)
        
        # Chart
        import altair as alt
        chart = alt.Chart(breakdown_df).mark_bar().encode(
            x=alt.X('Tokens:Q', title='Token Count'),
            y=alt.Y('Pipeline Stage:N', title='Stage', sort='-x'),
            tooltip=['Pipeline Stage', 'Tokens', 'Percentage']
        ).properties(height=max(200, len(breakdown_df) * 30))
        
        st.altair_chart(chart, use_container_width=True)
    
    # Error details
    if obs.get('json_parse_errors', 0) > 0 or obs.get('fallback_count', 0) > 0:
        st.markdown("### Error & Fallback Details")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if 'error_types' in obs:
                st.markdown("**Error Types:**")
                for error_type, count in obs['error_types'].items():
                    st.write(f"- {error_type}: {count}")
        
        with col2:
            if 'fallback_reasons' in obs:
                st.markdown("**Fallback Reasons:**")
                for reason, count in obs['fallback_reasons'].items():
                    st.write(f"- {reason}: {count}")

else:
    st.info("No observability metrics available in metadata")

st.divider()

# Static reports section
st.subheader("📄 Static HTML Reports")

st.markdown("""
Static HTML reports generated during the pipeline execution can be viewed throughout the application:

- **Import Report**: Available on the Import Data page
- **Preprocessing Report**: Available on the Preprocessing page
- **Deduplication Report**: Available on the Dedup Results page
- **Knowledge Graph Report**: Available on the Knowledge Graph page
- **GraphRAG Insights Report**: Available on the GraphRAG Insights page

These reports are embedded directly in their respective pages when available.
""")

# Check for available reports
available_reports = []
report_files = [
    "import_report.html",
    "preprocess_report.html",
    "dedup_report.html",
    "graph_report.html",
    "graphrag_report.html"
]

for report_file in report_files:
    report_path = reports_path / report_file
    if report_path.exists():
        available_reports.append(report_file)

if available_reports:
    st.success(f"✅ {len(available_reports)} report(s) available for this dataset")
    
    with st.expander("View Available Reports"):
        for report in available_reports:
            st.write(f"- {report}")
else:
    st.info("No static reports found for this dataset")
    st.caption(f"Place HTML reports in: `demo_assets/reports/{st.session_state.selected_dataset}/`")

# Export summary
st.divider()
st.subheader("📋 Export Summary")

summary_data = {
    "Dataset": st.session_state.selected_dataset,
    "Pairs Available": "✅ Yes" if pairs_df is not None else "❌ No",
    "Alerts Available": "✅ Yes" if alerts is not None else "❌ No",
    "Metadata Available": "✅ Yes" if metadata is not None else "❌ No",
    "Graph Stats Available": "✅ Yes" if graph_stats is not None else "❌ No",
    "Reports Available": f"{len(available_reports)}"
}

summary_df = pd.DataFrame([summary_data]).T
summary_df.columns = ["Status"]
summary_df.index.name = "Item"

st.dataframe(summary_df, use_container_width=True)
