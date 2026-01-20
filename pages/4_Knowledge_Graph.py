"""
Knowledge Graph Page - View graph build statistics and schema
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import sys
import os

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.data_loader import load_graph_stats, load_metadata
from utils.html_utils import embed_html_report, get_report_path

st.set_page_config(page_title="Knowledge Graph", page_icon="🕸️", layout="wide")

st.title("🕸️ Knowledge Graph")
st.markdown("View Neo4j knowledge graph build statistics and schema")

# Check if dataset is selected
if not st.session_state.get('selected_dataset'):
    st.warning("Please select a dataset from the sidebar")
    st.stop()

dataset_path = Path("demo_assets/datasets") / st.session_state.selected_dataset
reports_path = Path("demo_assets/reports") / st.session_state.selected_dataset

# Load data
graph_stats = load_graph_stats(dataset_path)
metadata = load_metadata(dataset_path)

if graph_stats is not None:
    st.success("✅ Graph statistics loaded")
    
    # Build statistics
    st.subheader("Graph Build Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Nodes", graph_stats.get('total_nodes', 0))
    
    with col2:
        st.metric("Total Relationships", graph_stats.get('total_relationships', 0))
    
    with col3:
        st.metric("Node Labels", graph_stats.get('node_labels_count', 0))
    
    with col4:
        st.metric("Relationship Types", graph_stats.get('relationship_types_count', 0))
    
    # Node labels breakdown
    if 'node_labels' in graph_stats:
        st.subheader("Node Labels")
        
        labels_data = []
        for label, count in graph_stats['node_labels'].items():
            labels_data.append({"Label": label, "Count": count})
        
        if labels_data:
            labels_df = pd.DataFrame(labels_data)
            
            col1, col2 = st.columns([1, 2])
            
            with col1:
                st.dataframe(labels_df, use_container_width=True, hide_index=True)
            
            with col2:
                import altair as alt
                chart = alt.Chart(labels_df).mark_bar().encode(
                    x=alt.X('Count:Q', title='Number of Nodes'),
                    y=alt.Y('Label:N', title='Node Label', sort='-x'),
                    tooltip=['Label', 'Count']
                ).properties(height=max(200, len(labels_df) * 30))
                
                st.altair_chart(chart, use_container_width=True)
    
    # Relationship types breakdown
    if 'relationship_types' in graph_stats:
        st.subheader("Relationship Types")
        
        rel_data = []
        for rel_type, count in graph_stats['relationship_types'].items():
            rel_data.append({"Type": rel_type, "Count": count})
        
        if rel_data:
            rel_df = pd.DataFrame(rel_data)
            
            col1, col2 = st.columns([1, 2])
            
            with col1:
                st.dataframe(rel_df, use_container_width=True, hide_index=True)
            
            with col2:
                import altair as alt
                chart = alt.Chart(rel_df).mark_bar().encode(
                    x=alt.X('Count:Q', title='Number of Relationships'),
                    y=alt.Y('Type:N', title='Relationship Type', sort='-x'),
                    tooltip=['Type', 'Count']
                ).properties(height=max(200, len(rel_df) * 30))
                
                st.altair_chart(chart, use_container_width=True)
    
    # Folder statistics
    if 'folder_stats' in graph_stats:
        st.subheader("Folder Statistics")
        
        folder_stats = graph_stats['folder_stats']
        
        folder_data = []
        for folder, stats in folder_stats.items():
            folder_data.append({
                "Folder": folder,
                "Requirements": stats.get('requirements', 0),
                "Internal Links": stats.get('internal_links', 0),
                "External Links": stats.get('external_links', 0)
            })
        
        if folder_data:
            folder_df = pd.DataFrame(folder_data)
            st.dataframe(folder_df, use_container_width=True, hide_index=True)
    
    # Schema preview
    st.subheader("Graph Schema Preview")
    
    st.markdown("""
    The knowledge graph represents requirements and their relationships:
    
    **Node Types:**
    - `Requirement`: Individual requirement nodes with properties (key, summary, description, etc.)
    - `Folder`: Folder/category nodes for organization
    - `User`: User/assignee nodes
    
    **Relationship Types:**
    - `BELONGS_TO`: Requirement → Folder
    - `ASSIGNED_TO`: Requirement → User
    - `DEPENDS_ON`: Requirement → Requirement (dependency)
    - `RELATED_TO`: Requirement → Requirement (general relation)
    - `DUPLICATES`: Requirement → Requirement (duplicate pair)
    """)
    
    # Neo4j browser link
    st.subheader("Neo4j Browser")
    
    neo4j_url = os.environ.get('NEO4J_BROWSER_URL', 'http://localhost:7474')
    
    st.info(f"Neo4j Browser URL: `{neo4j_url}`")
    st.markdown(f"[🔗 Open Neo4j Browser]({neo4j_url})")
    
    st.caption("Configure the URL using the `NEO4J_BROWSER_URL` environment variable")
    
    # Sample queries
    with st.expander("📝 Sample Cypher Queries"):
        st.code("""
# Get all requirements
MATCH (r:Requirement)
RETURN r
LIMIT 25

# Find duplicate pairs
MATCH (r1:Requirement)-[:DUPLICATES]->(r2:Requirement)
RETURN r1.key, r2.key

# Find requirements by folder
MATCH (r:Requirement)-[:BELONGS_TO]->(f:Folder)
WHERE f.name = "Feature A"
RETURN r

# Find dependency chains
MATCH path = (r1:Requirement)-[:DEPENDS_ON*1..3]->(r2:Requirement)
RETURN path
LIMIT 10
        """, language='cypher')
    
    # Graph report
    st.divider()
    graph_report_path = get_report_path(reports_path, "graph_report.html")
    if graph_report_path:
        embed_html_report(graph_report_path, "Knowledge Graph Report", height=500)
    else:
        st.info("No graph report available. Reports can be placed in `demo_assets/reports/{dataset_name}/graph_report.html`")

else:
    st.warning("Could not load graph statistics")
    st.info("Expected file: `graph_stats.json` in the dataset folder")
    
    st.markdown("""
    ### Expected Graph Stats Format
    
    The `graph_stats.json` file should contain:
    
    ```json
    {
        "total_nodes": 150,
        "total_relationships": 200,
        "node_labels_count": 3,
        "relationship_types_count": 5,
        "node_labels": {
            "Requirement": 100,
            "Folder": 10,
            "User": 5
        },
        "relationship_types": {
            "BELONGS_TO": 100,
            "DUPLICATES": 20,
            "DEPENDS_ON": 50
        },
        "folder_stats": {
            "Feature A": {
                "requirements": 30,
                "internal_links": 10,
                "external_links": 5
            }
        }
    }
    ```
    """)
