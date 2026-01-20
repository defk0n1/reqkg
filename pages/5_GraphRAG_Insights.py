"""
GraphRAG Insights Page - View and explore AI-generated insights and alerts
"""

import streamlit as st
import pandas as pd
import json
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.data_loader import load_alerts, load_requirements, filter_alerts, validate_verdict_json, format_verdict_json
from utils.html_utils import embed_html_report, get_report_path

st.set_page_config(page_title="GraphRAG Insights", page_icon="🤖", layout="wide")

st.title("🤖 GraphRAG Insights")
st.markdown("AI-generated insights about conflicts, missing dependencies, and coherence")

# Check if dataset is selected
if not st.session_state.get('selected_dataset'):
    st.warning("Please select a dataset from the sidebar")
    st.stop()

dataset_path = Path("demo_assets/datasets") / st.session_state.selected_dataset
reports_path = Path("demo_assets/reports") / st.session_state.selected_dataset

# Load data
alerts = load_alerts(dataset_path)
requirements_df = load_requirements(dataset_path)

if alerts is not None:
    st.success(f"✅ Loaded {len(alerts)} alerts")
    
    # Summary statistics
    st.subheader("Insights Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Alerts", len(alerts))
    
    with col2:
        severity_counts = {}
        for alert in alerts:
            sev = alert.get('severity', 'unknown')
            severity_counts[sev] = severity_counts.get(sev, 0) + 1
        critical_count = severity_counts.get('critical', 0) + severity_counts.get('high', 0)
        st.metric("Critical/High", critical_count)
    
    with col3:
        category_counts = {}
        for alert in alerts:
            cat = alert.get('category', alert.get('type', 'unknown'))
            category_counts[cat] = category_counts.get(cat, 0) + 1
        st.metric("Categories", len(category_counts))
    
    with col4:
        conflict_count = sum(1 for a in alerts if 'conflict' in str(a.get('category', '')).lower() or 'conflict' in str(a.get('type', '')).lower())
        st.metric("Conflicts", conflict_count)
    
    # Severity breakdown chart
    if severity_counts:
        st.subheader("Alerts by Severity")
        
        severity_data = [{"Severity": k, "Count": v} for k, v in severity_counts.items()]
        severity_df = pd.DataFrame(severity_data)
        
        import altair as alt
        
        # Define color scale
        color_scale = alt.Scale(
            domain=['critical', 'high', 'medium', 'low', 'info'],
            range=['#dc3545', '#fd7e14', '#ffc107', '#28a745', '#17a2b8']
        )
        
        chart = alt.Chart(severity_df).mark_bar().encode(
            x=alt.X('Count:Q', title='Number of Alerts'),
            y=alt.Y('Severity:N', title='Severity Level'),
            color=alt.Color('Severity:N', scale=color_scale, legend=None),
            tooltip=['Severity', 'Count']
        ).properties(height=200)
        
        st.altair_chart(chart, use_container_width=True)
    
    # Filters
    st.subheader("Filter Alerts")
    
    col1, col2 = st.columns(2)
    
    with col1:
        severities = ['All'] + sorted(set(a.get('severity', 'unknown') for a in alerts))
        selected_severity = st.selectbox("Severity", severities)
    
    with col2:
        categories = ['All'] + sorted(set(a.get('category', a.get('type', 'unknown')) for a in alerts))
        selected_category = st.selectbox("Category", categories)
    
    # Apply filters
    filtered_alerts = filter_alerts(
        alerts,
        severity=selected_severity if selected_severity != 'All' else None,
        category=selected_category if selected_category != 'All' else None
    )
    
    st.info(f"Showing {len(filtered_alerts)} of {len(alerts)} alerts")
    
    # Alerts table
    st.subheader("Alerts List")
    
    # Convert alerts to dataframe for display
    alerts_table_data = []
    for i, alert in enumerate(filtered_alerts):
        alerts_table_data.append({
            "ID": i,
            "Severity": alert.get('severity', 'N/A'),
            "Category": alert.get('category', alert.get('type', 'N/A')),
            "Entity": alert.get('entity', 'N/A'),
            "Requirements": len(alert.get('involved_requirements', [])) if 'involved_requirements' in alert else 'N/A'
        })
    
    if alerts_table_data:
        alerts_df = pd.DataFrame(alerts_table_data)
        
        # Allow sorting
        sort_col = st.selectbox("Sort by", alerts_df.columns.tolist(), index=1)
        alerts_df_sorted = alerts_df.sort_values(by=sort_col)
        
        st.dataframe(alerts_df_sorted, use_container_width=True, height=300, hide_index=True)
        
        # Drill-down: Alert details
        st.subheader("Alert Details")
        
        selected_alert_id = st.number_input(
            "Select Alert ID",
            min_value=0,
            max_value=len(filtered_alerts) - 1,
            value=0,
            step=1
        )
        
        if 0 <= selected_alert_id < len(filtered_alerts):
            alert = filtered_alerts[selected_alert_id]
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Severity:** {alert.get('severity', 'N/A')}")
                st.markdown(f"**Category:** {alert.get('category', alert.get('type', 'N/A'))}")
                st.markdown(f"**Entity:** {alert.get('entity', 'N/A')}")
            
            with col2:
                if 'recommendation' in alert:
                    st.markdown("**Recommendation:**")
                    st.info(alert['recommendation'])
            
            # Involved requirements
            if 'involved_requirements' in alert and alert['involved_requirements']:
                st.markdown("**Involved Requirements:**")
                
                involved_reqs = alert['involved_requirements']
                if isinstance(involved_reqs, list):
                    for req_key in involved_reqs:
                        if requirements_df is not None and 'key' in requirements_df.columns:
                            req_data = requirements_df[requirements_df['key'] == req_key]
                            if not req_data.empty:
                                req = req_data.iloc[0]
                                with st.expander(f"📄 {req_key}: {req.get('summary', 'N/A')[:80]}..."):
                                    st.markdown(f"**Summary:** {req.get('summary', 'N/A')}")
                                    desc_field = 'description' if 'description' in req else 'descriptionHTML'
                                    if desc_field in req and pd.notna(req[desc_field]):
                                        st.text_area("Description", str(req[desc_field])[:500], height=100, disabled=True, key=f'req_{req_key}')
                            else:
                                st.write(f"- {req_key} (not found in dataset)")
                        else:
                            st.write(f"- {req_key}")
            
            # Verdict JSON
            if 'verdict' in alert:
                st.markdown("**Verdict JSON:**")
                
                verdict = alert['verdict']
                
                # Validate verdict
                is_valid = validate_verdict_json(verdict)
                
                if is_valid:
                    st.success("✅ Valid verdict JSON structure")
                else:
                    st.warning("⚠️ Verdict may not follow expected structure")
                
                # Format and display
                formatted_verdict = format_verdict_json(verdict)
                st.code(formatted_verdict, language='json')
    
    # GraphRAG report
    st.divider()
    graphrag_report_path = get_report_path(reports_path, "graphrag_report.html")
    if graphrag_report_path:
        embed_html_report(graphrag_report_path, "GraphRAG Insights Report", height=500)
    else:
        st.info("No GraphRAG report available. Reports can be placed in `demo_assets/reports/{dataset_name}/graphrag_report.html`")

else:
    st.warning("Could not load alerts data")
    st.info("Expected file: `alerts.json` or `alerts.jsonl` in the dataset folder")
    
    st.markdown("""
    ### Expected Alerts Format
    
    The `alerts.json` file should be a JSON array with objects like:
    
    ```json
    [
        {
            "severity": "high",
            "category": "conflict",
            "entity": "Feature X",
            "involved_requirements": ["REQ-001", "REQ-002"],
            "verdict": {
                "decision": "conflict_detected",
                "confidence": 0.85,
                "reasoning": "Requirements specify contradictory behaviors"
            },
            "recommendation": "Review and resolve the conflicting requirements"
        }
    ]
    ```
    
    Or `alerts.jsonl` with one JSON object per line.
    """)
