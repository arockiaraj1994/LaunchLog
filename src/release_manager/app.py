"""
Main Streamlit Application for Launchlog

This is the main entry point for the Launchlog dashboard.
"""

import streamlit as st
from pathlib import Path
import sys

# Add the project root to the path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.release_manager.config.settings import AppSettings
from src.release_manager.ui.pages import welcome, projects

def setup_page_config():
    """Configure the Streamlit page settings."""
    st.set_page_config(
        page_title="Launchlog",
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={
            'Get Help': 'https://github.com/your-org/launchlog',
            'Report a bug': 'https://github.com/your-org/launchlog/issues',
            'About': "# Launchlog\nManage change logs and release notes for multiple projects."
        }
    )

def setup_sidebar():
    """Setup the main navigation sidebar with light gray design."""
    # Apply custom CSS for sidebar styling
    st.markdown("""
    <style>
    /* Light gray background with reduced width */
    .css-1d391kg {
        background-color: #f8f9fa !important;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
    /* Streamlit sidebar background */
    section[data-testid="stSidebar"] {
        background-color: #f8f9fa;
        border-right: 1px solid #dee2e6;
        width: 250px !important;
        min-width: 250px !important;
        max-width: 250px !important;
    }
    section[data-testid="stSidebar"] > div {
        background-color: #f8f9fa;
    }
    /* Override button styles in sidebar */
    .stButton > button {
        background-color: transparent;
        color: #495057;
        border: none;
        text-align: left !important;
        font-weight: 500;
        padding: 0.75rem 1rem;
        margin: 0.2rem 0.5rem;
        border-radius: 8px;
        width: calc(100% - 1rem);
        display: block;
        justify-content: flex-start;
    }
    .stButton > button:hover {
        background-color: #e9ecef;
        color: #212529;
        text-align: left !important;
    }
    .stButton {
        width: 100%;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Sidebar header with dark text
    st.sidebar.markdown("""
    <div style="color: #343a40; text-align: center; padding: 1rem 0; font-size: 1.5rem; font-weight: 600; border-bottom: 1px solid #dee2e6; margin-bottom: 1rem;">
        Launchlog
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize page state if not exists
    if "current_page" not in st.session_state:
        st.session_state.current_page = "welcome"
    
    # Navigation menu items
    nav_items = [
        {"key": "welcome", "label": "Home"},
        {"key": "dashboard", "label": "Dashboard"},
        {"key": "projects", "label": "Projects"},
        {"key": "releases", "label": "Releases"},
        {"key": "changelogs", "label": "Change Logs"},
        {"key": "settings", "label": "Settings"}
    ]
    
    # Create navigation menu
    for item in nav_items:
        is_current = st.session_state.current_page == item["key"]
        
        if is_current:
            # Active menu item with blue background, proper left alignment
            st.sidebar.markdown(f"""
            <div style="
                background-color: #007bff;
                color: white;
                padding: 0.75rem 1rem;
                margin: 0.2rem 0.5rem 0.2rem 0.5rem;
                border-radius: 8px;
                font-weight: 600;
                font-size: 1rem;
                text-align: left !important;
                display: block;
                width: calc(100% - 1rem);
                box-sizing: border-box;
            ">
                {item['label']}
            </div>
            """, unsafe_allow_html=True)
        else:
            # Regular navigation button
            if st.sidebar.button(
                item['label'], 
                key=f"nav_{item['key']}", 
                use_container_width=True
            ):
                st.session_state.current_page = item["key"]
                st.experimental_rerun()
    
    return st.session_state.current_page

def main():
    """Main application function."""
    # Initialize settings
    settings = AppSettings()
    
    # Setup page configuration
    setup_page_config()
    
    # Initialize session state
    if "initialized" not in st.session_state:
        st.session_state.initialized = True
        st.session_state.current_page = "welcome"
        st.session_state.show_new_project = False
        st.session_state.show_new_release = False
        st.session_state.active_tab = None
    
    # Setup sidebar and get selected page
    current_page = setup_sidebar()
    
    # Main content area
    # Route to the appropriate page
    if current_page == "welcome":
        welcome.show()
    elif current_page == "dashboard":
        st.header("Dashboard")
        st.markdown("### Project Overview")
        
        # Show project statistics
        try:
            from src.release_manager.services.service_factory import get_project_service
            project_service = get_project_service()
            stats = project_service.get_project_statistics()
            
            # Display key metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Projects", stats['total_projects'])
            
            with col2:
                st.metric("Active Projects", stats['active_projects'])
            
            with col3:
                st.metric("Archived Projects", stats.get('archived_projects', 0))
            
            with col4:
                if stats['total_projects'] > 0:
                    active_percentage = round((stats['active_projects'] / stats['total_projects']) * 100, 1)
                    st.metric("Active %", f"{active_percentage}%")
                else:
                    st.metric("Active %", "0%")
            
            # Recent activity
            if stats.get('recent_activity'):
                st.markdown("### Recent Activity")
                for activity in stats['recent_activity'][:5]:
                    if activity.get('updated_at'):
                        from datetime import datetime
                        updated_date = datetime.fromisoformat(activity['updated_at'])
                        st.write(f"• **{activity['name']}** - {updated_date.strftime('%Y-%m-%d %H:%M')}")
                    else:
                        st.write(f"• **{activity['name']}**")
            else:
                st.info("No recent activity. Create your first project to get started!")
                
        except Exception as e:
            st.error(f"Error loading dashboard data: {str(e)}")
            
    elif current_page == "projects":
        projects.show()
    elif current_page == "releases":
        st.header("Releases")
        st.info("Releases page coming soon! This will show all releases across projects.")
        
        # Placeholder for releases functionality
        st.markdown("### Planned Features:")
        st.markdown("""
        - View all releases across projects
        - Create new releases
        - Generate release notes
        - Release timeline view
        - Release statistics
        """)
        
    elif current_page == "changelogs":
        st.header("Change Logs")
        st.info("Change Logs page coming soon! This will help you manage change logs.")
        
        # Placeholder for changelog functionality
        st.markdown("### Planned Features:")
        st.markdown("""
        - View all change log entries
        - Search and filter changes
        - Bulk edit capabilities
        - Export change logs
        - Change categorization
        """)
        
    elif current_page == "settings":
        st.header("Settings")
        st.markdown("### Application Configuration")
        
        # Basic settings interface
        with st.expander("Database Settings"):
            st.info("Currently using SQLite database for development")
            st.text(f"Database Type: {settings.database_type}")
            if settings.is_sqlite():
                st.text(f"Database Path: {settings.sqlite_database_path}")
        
        with st.expander("Application Info"):
            st.text(f"App Name: {settings.app_name}")
            st.text(f"Version: {settings.app_version}")
            st.text(f"Debug Mode: {settings.debug}")
        
        with st.expander("Data Directories"):
            st.text(f"Data Directory: {settings.data_directory}")
            st.text(f"Projects Directory: {settings.projects_directory}")
            st.text(f"Templates Directory: {settings.templates_directory}")
    
    # Footer in sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        f"<div style='text-align: center; color: #666; font-size: 0.8em;'>"
        f"Launchlog v{settings.app_version}<br>"
        f"Built with Streamlit"
        f"</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
