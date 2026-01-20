"""
Utility functions for loading and processing data in the reqkg demo app.
"""

import pandas as pd
import json
import streamlit as st
from pathlib import Path
from typing import Dict, List, Optional, Any


@st.cache_data
def load_requirements(dataset_path: Path) -> Optional[pd.DataFrame]:
    """Load requirements CSV file with caching"""
    csv_file = dataset_path / "requirements.csv"
    if csv_file.exists():
        try:
            df = pd.read_csv(csv_file)
            return df
        except Exception as e:
            st.error(f"Error loading requirements: {str(e)}")
            return None
    return None


@st.cache_data
def load_pairs(dataset_path: Path) -> Optional[pd.DataFrame]:
    """Load deduplication pairs CSV file with caching"""
    pairs_file = dataset_path / "pairs.csv"
    if pairs_file.exists():
        try:
            df = pd.read_csv(pairs_file)
            return df
        except Exception as e:
            st.error(f"Error loading pairs: {str(e)}")
            return None
    return None


@st.cache_data
def load_alerts(dataset_path: Path) -> Optional[List[Dict]]:
    """Load GraphRAG alerts JSON file with caching"""
    alerts_file = dataset_path / "alerts.json"
    if alerts_file.exists():
        try:
            with open(alerts_file, 'r') as f:
                alerts = json.load(f)
            return alerts
        except Exception as e:
            st.error(f"Error loading alerts: {str(e)}")
            return None
    
    # Try JSONL format
    alerts_file_jsonl = dataset_path / "alerts.jsonl"
    if alerts_file_jsonl.exists():
        try:
            alerts = []
            with open(alerts_file_jsonl, 'r') as f:
                for line in f:
                    alerts.append(json.loads(line))
            return alerts
        except Exception as e:
            st.error(f"Error loading alerts: {str(e)}")
            return None
    
    return None


@st.cache_data
def load_metadata(dataset_path: Path) -> Optional[Dict]:
    """Load run metadata JSON file with caching"""
    metadata_file = dataset_path / "run_metadata.json"
    if metadata_file.exists():
        try:
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
            return metadata
        except Exception as e:
            st.error(f"Error loading metadata: {str(e)}")
            return None
    return None


@st.cache_data
def load_graph_stats(dataset_path: Path) -> Optional[Dict]:
    """Load graph statistics JSON file with caching"""
    stats_file = dataset_path / "graph_stats.json"
    if stats_file.exists():
        try:
            with open(stats_file, 'r') as f:
                stats = json.load(f)
            return stats
        except Exception as e:
            st.error(f"Error loading graph stats: {str(e)}")
            return None
    return None


def validate_verdict_json(verdict: Any) -> bool:
    """Validate that verdict JSON has expected structure"""
    if not isinstance(verdict, dict):
        return False
    
    # Check for common verdict fields
    expected_fields = ['decision', 'confidence', 'reasoning']
    has_some_fields = any(field in verdict for field in expected_fields)
    
    return has_some_fields


def get_folder_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate folder distribution from requirements dataframe"""
    if 'folder_path' in df.columns:
        folder_counts = df['folder_path'].value_counts().reset_index()
        folder_counts.columns = ['folder', 'count']
        return folder_counts
    return pd.DataFrame()


def filter_pairs(
    pairs_df: pd.DataFrame,
    folder: Optional[str] = None,
    method: Optional[str] = None,
    min_score: float = 0.0,
    max_score: float = 1.0,
    decision: Optional[str] = None
) -> pd.DataFrame:
    """Filter pairs dataframe based on various criteria"""
    filtered_df = pairs_df.copy()
    
    if folder and 'folders' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['folders'].str.contains(folder, na=False)]
    
    if method and 'method' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['method'] == method]
    
    if 'score' in filtered_df.columns:
        filtered_df = filtered_df[
            (filtered_df['score'] >= min_score) & (filtered_df['score'] <= max_score)
        ]
    
    if decision and 'decision' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['decision'] == decision]
    
    return filtered_df


def filter_alerts(
    alerts: List[Dict],
    severity: Optional[str] = None,
    category: Optional[str] = None
) -> List[Dict]:
    """Filter alerts based on severity and category"""
    filtered = alerts
    
    if severity:
        filtered = [a for a in filtered if a.get('severity') == severity]
    
    if category:
        filtered = [a for a in filtered if a.get('category') == category or a.get('type') == category]
    
    return filtered


def format_verdict_json(verdict: Any) -> str:
    """Format verdict JSON for pretty display"""
    if isinstance(verdict, dict):
        return json.dumps(verdict, indent=2)
    elif isinstance(verdict, str):
        try:
            parsed = json.loads(verdict)
            return json.dumps(parsed, indent=2)
        except:
            return verdict
    return str(verdict)
