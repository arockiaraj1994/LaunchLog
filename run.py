#!/usr/bin/env python3
"""
Release Manager Application Entry Point

This script serves as the main entry point for the Release Manager application.
It sets up the environment and launches the Streamlit app.
"""

import os
import sys
from pathlib import Path

# Add src to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

def main():
    """Main entry point for the application."""
    import streamlit.web.cli as stcli
    
    # Get the path to the main app file
    app_file = src_path / "release_manager" / "app.py"
    
    # Set up Streamlit arguments
    sys.argv = [
        "streamlit",
        "run",
        str(app_file),
        "--server.port=8501",
        "--server.address=localhost"
    ]
    
    # Launch Streamlit
    sys.exit(stcli.main())

if __name__ == "__main__":
    main()
