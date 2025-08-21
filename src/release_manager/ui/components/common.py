"""
Reusable UI components for the release manager application.
"""

import streamlit as st
from typing import Optional, List, Dict, Any
from src.release_manager.models.project import ProjectStatus, ProjectType, ProjectSummary


def get_project_icon(project_type: ProjectType) -> str:
    """
    Get project type icon (removed for clean UI).
    
    Args:
        project_type: Project type
        
    Returns:
        Empty string (icons removed)
    """
    return ""


def status_badge(status: ProjectStatus) -> str:
    """
    Return a styled status badge.
    
    Args:
        status: Project status
        
    Returns:
        HTML string for status badge
    """
    colors = {
        ProjectStatus.ACTIVE: "#28a745",
        ProjectStatus.ARCHIVED: "#6c757d", 
        ProjectStatus.PLANNED: "#007bff",
        ProjectStatus.ON_HOLD: "#ffc107"
    }
    
    color = colors.get(status, "#6c757d")
    return f'<span style="background-color: {color}; color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.8em;">{status.value.title()}</span>'


def project_type_icon(project_type: ProjectType) -> str:
    """
    Return an icon for project type (removed for clean UI).
    
    Args:
        project_type: Project type
        
    Returns:
        Empty string (icons removed)
    """
    return ""


def project_card(project: ProjectSummary, show_actions: bool = True) -> None:
    """
    Display a project card.
    
    Args:
        project: Project summary data
        show_actions: Whether to show action buttons
    """
    with st.container():
        # Project header
        col1, col2 = st.columns([4, 1])
        
        with col1:
            icon = project_type_icon(project.type)
            st.subheader(f"{icon} {project.name}")
            
            if project.description:
                st.write(project.description)
            else:
                st.write("*No description provided*")
        
        with col2:
            st.markdown(status_badge(project.status), unsafe_allow_html=True)
        
        # Project metadata
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.write(f"**Type:** {project.type.value.replace('_', ' ').title()}")
        
        with col2:
            if project.current_version:
                st.write(f"**Version:** {project.current_version}")
            else:
                st.write("**Version:** *Not set*")
        
        with col3:
            st.write(f"**Updated:** {project.updated_at.strftime('%Y-%m-%d')}")
        
        # Action buttons
        if show_actions:
            col1, col2, col3, col4 = st.columns([1, 1, 1, 3])
            
            with col1:
                if st.button("View", key=f"view_{project.id}", use_container_width=True):
                    st.session_state.view_project_id = project.id
                    st.experimental_rerun()
            
            with col2:
                if st.button("Edit", key=f"edit_{project.id}", use_container_width=True):
                    st.session_state.edit_project_id = project.id
                    st.experimental_rerun()
            
            with col3:
                if st.button("Delete", key=f"delete_{project.id}", type="secondary", use_container_width=True):
                    st.session_state.delete_project_id = project.id
                    st.experimental_rerun()


def confirmation_dialog(
    title: str,
    message: str,
    confirm_text: str = "Confirm",
    cancel_text: str = "Cancel",
    confirm_type: str = "primary"
) -> Optional[bool]:
    """
    Display a confirmation dialog.
    
    Args:
        title: Dialog title
        message: Dialog message
        confirm_text: Text for confirm button
        cancel_text: Text for cancel button
        confirm_type: Type of confirm button
        
    Returns:
        True if confirmed, False if cancelled, None if no action
    """
    st.subheader(title)
    st.write(message)
    
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        if st.button(confirm_text, type=confirm_type):
            return True
    
    with col2:
        if st.button(cancel_text):
            return False
    
    return None


def empty_state(
    icon: str,
    title: str,
    description: str,
    action_text: Optional[str] = None,
    action_key: Optional[str] = None
) -> bool:
    """
    Display an empty state with optional action.
    
    Args:
        icon: Emoji icon
        title: Title text
        description: Description text
        action_text: Optional action button text
        action_key: Optional action button key
        
    Returns:
        True if action button was clicked, False otherwise
    """
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown(f"""
        <div style="text-align: center; padding: 2rem;">
            <div style="font-size: 4rem; margin-bottom: 1rem;">{icon}</div>
            <h3>{title}</h3>
            <p style="color: #666; margin-bottom: 2rem;">{description}</p>
        </div>
        """, unsafe_allow_html=True)
        
        if action_text and action_key:
            return st.button(action_text, key=action_key, type="primary", use_container_width=True)
    
    return False


def search_and_filter_bar(
    search_placeholder: str = "Search...",
    status_options: Optional[List[str]] = None,
    type_options: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Display search and filter controls.
    
    Args:
        search_placeholder: Placeholder text for search input
        status_options: List of status filter options
        type_options: List of type filter options
        
    Returns:
        Dictionary with search and filter values
    """
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        search_query = st.text_input(
            "Search",
            placeholder=search_placeholder,
            label_visibility="collapsed"
        )
    
    with col2:
        if status_options:
            status_filter = st.selectbox(
                "Status",
                options=["All"] + status_options,
                index=0
            )
        else:
            status_filter = "All"
    
    with col3:
        if type_options:
            type_filter = st.selectbox(
                "Type",
                options=["All"] + type_options,
                index=0
            )
        else:
            type_filter = "All"
    
    return {
        'search_query': search_query,
        'status_filter': status_filter,
        'type_filter': type_filter
    }


def stats_grid(stats: Dict[str, Any]) -> None:
    """
    Display statistics in a grid layout.
    
    Args:
        stats: Dictionary containing statistics
    """
    if not stats:
        return
    
    # Calculate columns based on number of stats
    num_stats = len(stats)
    if num_stats <= 2:
        cols = st.columns(num_stats)
    elif num_stats <= 4:
        cols = st.columns(4)
    else:
        cols = st.columns(min(num_stats, 6))
    
    for i, (key, value) in enumerate(stats.items()):
        if i < len(cols):
            with cols[i]:
                if isinstance(value, dict) and 'value' in value:
                    st.metric(
                        label=value.get('label', key.replace('_', ' ').title()),
                        value=value['value'],
                        delta=value.get('delta')
                    )
                else:
                    st.metric(
                        label=key.replace('_', ' ').title(),
                        value=value
                    )


def progress_indicator(current: int, total: int, label: str = "Progress") -> None:
    """
    Display a progress indicator.
    
    Args:
        current: Current progress value
        total: Total value
        label: Progress label
    """
    if total == 0:
        progress = 0
        percentage = 0
    else:
        progress = current / total
        percentage = round(progress * 100, 1)
    
    st.write(f"**{label}:** {current}/{total} ({percentage}%)")
    st.progress(progress)


def info_box(title: str, content: str, box_type: str = "info") -> None:
    """
    Display an info box with icon and content.
    
    Args:
        title: Box title
        content: Box content
        box_type: Type of box (info, success, warning, error)
    """
    colors = {
        "info": "#d1ecf1",
        "success": "#d4edda",
        "warning": "#fff3cd", 
        "error": "#f8d7da"
    }
    
    color = colors.get(box_type, "#d1ecf1")
    
    st.markdown(f"""
    <div style="background-color: {color}; padding: 1rem; border-radius: 0.5rem; border-left: 4px solid #007bff; margin: 1rem 0;">
        <h4 style="margin: 0; color: #333;">{title}</h4>
        <p style="margin: 0.5rem 0 0 0; color: #666;">{content}</p>
    </div>
    """, unsafe_allow_html=True)
