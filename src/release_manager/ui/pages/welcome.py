"""
Welcome page for the Launchlog application.
"""

import streamlit as st
from datetime import datetime
from src.release_manager.services.service_factory import get_project_service


def show():
    """Display the welcome page."""
    
    # Hero section
    st.markdown("""
            <div style="
            text-align: center; 
            padding: 3rem 0 2rem 0; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            margin: -2rem -3rem 2rem -3rem;
            color: white;
            border-radius: 0 0 20px 20px;
        ">
            <h1 style="
                font-size: 3.5rem; 
                margin: 0; 
                font-weight: 700;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            ">
                Welcome to Launchlog
            </h1>
    """, unsafe_allow_html=True)
    
    # Feature highlights
    st.markdown("## What You Can Do")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### **Multi-Project Dashboard**
        - Manage multiple projects from one place
        - Get overview of all project statuses
        - Track release timelines
        """)
    
    with col2:
        st.markdown("""
        ### **Change Log Management**
        - Create structured change logs
        - Categorize changes (features, fixes, etc.)
        - Version history tracking
        """)
    
    with col3:
        st.markdown("""
        ### **Release Notes Generation**
        - Automatically generate release notes
        - Customizable templates
        - Export in multiple formats
        """)
    
    st.markdown("---")
    
    # Quick start section
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("## Quick Start")
        st.markdown("""
        1. **Create your first project** using the sidebar
        2. **Add change log entries** as you develop features
        3. **Generate release notes** when ready to release
        4. **Track your progress** on the dashboard
        """)
        
        # Quick action buttons
        st.markdown("### Quick Actions")
        
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            if st.button("Create Project", use_container_width=True, type="primary"):
                st.session_state.page = "Projects"
                st.session_state.active_tab = "Create Project"
                st.experimental_rerun()
        
        with col_b:
            if st.button("View Projects", use_container_width=True):
                st.session_state.page = "Projects"
                st.session_state.active_tab = "All Projects"
                st.experimental_rerun()
        
        with col_c:
            if st.button("Browse Templates", use_container_width=True):
                st.info("Template browser coming soon!")
    
    with col2:
        st.markdown("## Project Statistics")
        
        try:
            project_service = get_project_service()
            stats = project_service.get_project_statistics()
            
            # Stats cards
            st.metric("Total Projects", stats['total_projects'])
            st.metric("Active Projects", stats['active_projects'])
            st.metric("Archived Projects", stats.get('archived_projects', 0))
            
            if stats['total_projects'] > 0:
                # Recent activity
                st.markdown("### Recent Activity")
                if stats.get('recent_activity'):
                    for activity in stats['recent_activity'][:3]:
                        if activity.get('updated_at'):
                            updated_date = datetime.fromisoformat(activity['updated_at'])
                            st.write(f"**{activity['name']}** - {updated_date.strftime('%Y-%m-%d')}")
                        else:
                            st.write(f"**{activity['name']}**")
                else:
                    st.write("No recent activity")
            else:
                st.info("No projects yet. Create your first project to get started!")
                
        except Exception as e:
            st.error(f"Error loading statistics: {str(e)}")
    
    st.markdown("---")
    
    # Tips section
    st.markdown("## Tips & Best Practices")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Organize Your Projects**
        
        Use clear, descriptive project names and maintain consistent versioning schemes across your projects.
        """)
        
        st.markdown("""
        **Write Clear Change Logs**
        
        Document changes as you make them. Include what changed, why it changed, and any breaking changes.
        """)
    
    with col2:
        st.markdown("""
        **Plan Your Releases**
        
        Group related changes together and plan releases around meaningful milestones or deadlines.
        """)
        
        st.markdown("""
        **Use Categories Wisely**
        
        Categorize changes consistently (Features, Bug Fixes, Breaking Changes) to help users understand releases.
        """)
    
    # Footer
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **Resources**
        - [GitHub Repository](https://github.com/your-org/launchlog)
        - [Documentation](https://docs.launchlog.com)
        - [Issue Tracker](https://github.com/your-org/launchlog/issues)
        - [Community Forum](https://community.launchlog.com)
        """)
    
    with col2:
        st.markdown("""
        **Getting Help**
        
        Need assistance? Check our documentation or reach out to the community for support and best practices.
        """)
    
    with col3:
        st.markdown("""
        **Version**
        
        Launchlog v1.0.0
        Built with Streamlit
        """)