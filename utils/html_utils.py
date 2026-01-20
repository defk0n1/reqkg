"""
HTML report embedding utilities for reqkg demo app.
"""

import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path
from typing import Optional


def embed_html_report(
    report_path: Path,
    title: str = "Report",
    height: int = 600,
    show_open_link: bool = True
) -> None:
    """
    Embed a static HTML report in the Streamlit app.
    
    Args:
        report_path: Path to the HTML report file
        title: Title to display above the report
        height: Height of the embedded iframe in pixels
        show_open_link: Whether to show a link to open the report in a new tab
    """
    if not report_path.exists():
        st.warning(f"Report not found: {report_path.name}")
        return
    
    try:
        with open(report_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        st.subheader(title)
        
        if show_open_link:
            # Create a download/open link
            col1, col2 = st.columns([3, 1])
            with col2:
                st.download_button(
                    label="📥 Download Report",
                    data=html_content,
                    file_name=report_path.name,
                    mime="text/html"
                )
        
        # Try to embed the HTML
        try:
            components.html(html_content, height=height, scrolling=True)
        except Exception as embed_error:
            st.warning(f"Could not embed report: {str(embed_error)}")
            st.info("The report may contain external assets. Use the download button above to view it locally.")
            
            # Show a preview of the HTML content
            with st.expander("View HTML source (first 500 chars)"):
                st.code(html_content[:500], language='html')
    
    except Exception as e:
        st.error(f"Error loading report: {str(e)}")


def get_report_path(reports_base: Path, report_name: str) -> Optional[Path]:
    """
    Get the full path to a report file.
    
    Args:
        reports_base: Base directory for reports
        report_name: Name of the report file
    
    Returns:
        Full path to the report, or None if not found
    """
    report_path = reports_base / report_name
    return report_path if report_path.exists() else None
