"""
Project management page for the Launchlog application.
"""

import streamlit as st
from datetime import datetime
from typing import Optional, Dict, Any, Union
import traceback

from src.release_manager.services.service_factory import get_project_service
from src.release_manager.services.project_service import ProjectService
from src.release_manager.services.database_service import DatabaseProjectService
from src.release_manager.models.project import ProjectStatus, ProjectType, Project

# Type alias for project service
ProjectServiceType = Union[ProjectService, DatabaseProjectService]


def show():
    """Display the projects management page."""
    st.header("Project Management")
    
    # Initialize service using factory
    if 'project_service' not in st.session_state:
        st.session_state.project_service = get_project_service()
    
    project_service = st.session_state.project_service
    
    # Create tabs for different views
    tab1, tab2, tab3 = st.tabs(["All Projects", "Create Project", "Statistics"])
    
    with tab1:
        show_projects_list(project_service)
    
    with tab2:
        show_create_project(project_service)
    
    with tab3:
        show_project_statistics(project_service)


def show_projects_list(project_service: ProjectServiceType):
    """Display the list of projects with management options."""
    
    # Search and filter controls
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        search_query = st.text_input("Search projects", placeholder="Search by name, description, or tags...")
    
    with col2:
        status_filter = st.selectbox(
            "Filter by Status",
            options=["All"] + [status.value for status in ProjectStatus],
            index=0
        )
    
    with col3:
        type_filter = st.selectbox(
            "Filter by Type", 
            options=["All"] + [ptype.value for ptype in ProjectType],
            index=0
        )
    
    # Get projects based on filters
    try:
        if search_query:
            projects = project_service.search_projects(search_query)
        else:
            projects = project_service.list_projects()
        
        # Apply status filter
        if status_filter != "All":
            projects = [p for p in projects if (p.status.value if hasattr(p.status, 'value') else p.status) == status_filter]
        
        # Apply type filter
        if type_filter != "All":
            projects = [p for p in projects if (p.type.value if hasattr(p.type, 'value') else p.type) == type_filter]
        
        if not projects:
            st.info("No projects found. Create your first project using the 'Create Project' tab!")
            return
        
        st.write(f"**Found {len(projects)} project(s)**")
        
        # Display projects
        for project in projects:
            with st.container():
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                
                with col1:
                    st.subheader(f"{project.name}")
                    if project.description:
                        st.write(project.description)
                    else:
                        st.write("*No description*")
                    
                    # Project metadata
                    metadata_cols = st.columns(3)
                    with metadata_cols[0]:
                        # Handle both enum and string types
                        project_type = project.type.value if hasattr(project.type, 'value') else project.type
                        st.write(f"**Type:** {project_type.replace('_', ' ').title()}")
                    with metadata_cols[1]:
                        status_text = project.status.title()
                        st.markdown(f"**Status:** {status_text}")
                    with metadata_cols[2]:
                        if project.current_version:
                            st.write(f"**Version:** {project.current_version}")
                        else:
                            st.write("**Version:** *Not set*")
                    
                    st.write(f"**Last Updated:** {project.updated_at.strftime('%Y-%m-%d %H:%M')}")
                
                with col2:
                    if st.button("Edit", key=f"edit_{project.id}"):
                        st.session_state.edit_project_id = project.id
                        st.experimental_rerun()
                
                with col3:
                    if st.button("View", key=f"view_{project.id}"):
                        st.session_state.view_project_id = project.id
                        st.experimental_rerun()
                
                with col4:
                    if st.button("Delete", key=f"delete_{project.id}", type="secondary"):
                        st.session_state.delete_project_id = project.id
                        st.experimental_rerun()
                
                st.divider()
        
        # Handle project actions
        handle_project_actions(project_service)
        
    except Exception as e:
        st.error(f"Error loading projects: {str(e)}")
        if st.checkbox("Show error details"):
            st.code(traceback.format_exc())


def handle_project_actions(project_service: ProjectServiceType):
    """Handle project view, edit, and delete actions."""
    
    # Handle view project
    if 'view_project_id' in st.session_state:
        project_id = st.session_state.view_project_id
        project = project_service.get_project(project_id)
        
        if project:
            show_project_details(project)
        
        if st.button("Close Details"):
            del st.session_state.view_project_id
            st.experimental_rerun()
    
    # Handle edit project
    if 'edit_project_id' in st.session_state:
        project_id = st.session_state.edit_project_id
        project = project_service.get_project(project_id)
        
        if project:
            show_edit_project(project, project_service)
    
    # Handle delete project
    if 'delete_project_id' in st.session_state:
        project_id = st.session_state.delete_project_id
        project = project_service.get_project(project_id)
        
        if project:
            show_delete_confirmation(project, project_service)


def show_project_details(project: Project):
    """Display detailed view of a project."""
    st.subheader(f"Project Details: {project.name}")
    
    with st.container():
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Basic Information**")
            st.write(f"**ID:** `{project.id}`")
            st.write(f"**Name:** {project.name}")
            # Handle both enum and string types for type
            project_type = project.type.value if hasattr(project.type, 'value') else project.type
            st.write(f"**Type:** {project_type.replace('_', ' ').title()}")
            # Handle both enum and string types for status
            project_status = project.status.value if hasattr(project.status, 'value') else project.status
            st.write(f"**Status:** {project_status.title()}")
            
            if project.description:
                st.write("**Description:**")
                st.write(project.description)
        
        with col2:
            st.write("**Version Information**")
            if project.current_version:
                st.write(f"**Current Version:** {project.current_version}")
            else:
                st.write("**Current Version:** *Not set*")
            st.write(f"**Version Pattern:** {project.version_pattern}")
            
            st.write("**Timestamps**")
            st.write(f"**Created:** {project.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
            st.write(f"**Updated:** {project.updated_at.strftime('%Y-%m-%d %H:%M:%S')}")
        
        if project.repository_url:
            st.write("**Repository Information**")
            st.write(f"**URL:** {project.repository_url}")
            st.write(f"**Branch:** {project.repository_branch}")
        
        if project.owner or project.maintainers:
            st.write("**Team**")
            if project.owner:
                st.write(f"**Owner:** {project.owner}")
            if project.maintainers:
                st.write(f"**Maintainers:** {', '.join(project.maintainers)}")
        
        if project.tags:
            st.write("**Tags**")
            for tag in project.tags:
                st.badge(tag)
        
        if project.config:
            st.write("**Configuration**")
            st.json(project.config)


def show_edit_project(project: Project, project_service: ProjectServiceType):
    """Display project edit form."""
    st.subheader(f"Edit Project: {project.name}")
    
    with st.form("edit_project_form"):
        # Basic information
        st.write("**Basic Information**")
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Project Name", value=project.name)
            project_type = st.selectbox(
                "Project Type",
                options=[ptype.value for ptype in ProjectType],
                index=list(ProjectType).index(project.type)
            )
        
        with col2:
            status = st.selectbox(
                "Status",
                options=[status.value for status in ProjectStatus], 
                index=list(ProjectStatus).index(project.status)
            )
            current_version = st.text_input("Current Version", value=project.current_version or "")
        
        description = st.text_area("Description", value=project.description or "", height=100)
        
        # Repository information
        st.write("**Repository Information (Optional)**")
        col1, col2 = st.columns(2)
        with col1:
            repository_url = st.text_input("Repository URL", value=project.repository_url or "")
        with col2:
            repository_branch = st.text_input("Default Branch", value=project.repository_branch)
        
        # Team information
        st.write("**Team Information (Optional)**")
        col1, col2 = st.columns(2)
        with col1:
            owner = st.text_input("Owner", value=project.owner or "")
        with col2:
            maintainers_text = st.text_input(
                "Maintainers (comma-separated)", 
                value=", ".join(project.maintainers) if project.maintainers else ""
            )
        
        # Tags
        tags_text = st.text_input(
            "Tags (comma-separated)",
            value=", ".join(project.tags) if project.tags else ""
        )
        
        # Form buttons
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            submit = st.form_submit_button("💾 Save Changes", type="primary")
        with col2:
            cancel = st.form_submit_button("Cancel")
        
        if submit:
            try:
                # Prepare updates
                updates = {
                    'name': name.strip(),
                    'description': description.strip() if description.strip() else None,
                    'type': ProjectType(project_type),
                    'status': ProjectStatus(status),
                    'current_version': current_version.strip() if current_version.strip() else None,
                    'repository_url': repository_url.strip() if repository_url.strip() else None,
                    'repository_branch': repository_branch.strip(),
                    'owner': owner.strip() if owner.strip() else None,
                    'maintainers': [m.strip() for m in maintainers_text.split(',') if m.strip()] if maintainers_text.strip() else [],
                    'tags': [t.strip() for t in tags_text.split(',') if t.strip()] if tags_text.strip() else []
                }
                
                # Update project
                updated_project = project_service.update_project(project.id, updates)
                if updated_project:
                    st.success(f"Project '{name}' updated successfully!")
                    del st.session_state.edit_project_id
                    st.experimental_rerun()
                else:
                    st.error("Failed to update project")
                    
            except Exception as e:
                st.error(f"Error updating project: {str(e)}")
        
        if cancel:
            del st.session_state.edit_project_id
            st.experimental_rerun()


def show_delete_confirmation(project: Project, project_service: ProjectServiceType):
    """Display delete confirmation dialog."""
    st.subheader(f"Delete Project: {project.name}")
    
    st.warning(f"Are you sure you want to delete project **{project.name}**?")
    st.write("This action cannot be undone. All project data including releases and changelogs will be permanently deleted.")
    
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        if st.button("Delete", type="primary"):
            try:
                if project_service.delete_project(project.id):
                    st.success(f"Project '{project.name}' deleted successfully!")
                    del st.session_state.delete_project_id
                    st.experimental_rerun()
                else:
                    st.error("Failed to delete project")
            except Exception as e:
                st.error(f"Error deleting project: {str(e)}")
    
    with col2:
        if st.button("Cancel"):
            del st.session_state.delete_project_id
            st.experimental_rerun()


def show_create_project(project_service: ProjectServiceType):
    """Display the create project form."""
    st.subheader("Create New Project")
    
    with st.form("create_project_form"):
        # Basic information
        st.write("**Basic Information**")
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Project Name*", placeholder="My Awesome Project")
            project_id = st.text_input(
                "Project ID*", 
                placeholder="my-awesome-project",
                help="Unique identifier (alphanumeric, hyphens, underscores only)"
            )
        
        with col2:
            project_type = st.selectbox(
                "Project Type*",
                options=[ptype.value for ptype in ProjectType],
                index=0
            )
            status = st.selectbox(
                "Initial Status*",
                options=[status.value for status in ProjectStatus],
                index=0
            )
        
        description = st.text_area(
            "Description", 
            placeholder="Brief description of your project...",
            height=100
        )
        
        # Optional information
        with st.expander("Optional Settings"):
            current_version = st.text_input("Current Version", placeholder="1.0.0")
            
            # Repository information
            st.write("**Repository Information**")
            col1, col2 = st.columns(2)
            with col1:
                repository_url = st.text_input("Repository URL", placeholder="https://github.com/user/repo")
            with col2:
                repository_branch = st.text_input("Default Branch", value="main")
            
            # Team information
            st.write("**Team Information**")
            col1, col2 = st.columns(2)
            with col1:
                owner = st.text_input("Owner", placeholder="project.owner@company.com")
            with col2:
                maintainers_text = st.text_input("Maintainers (comma-separated)", placeholder="dev1@company.com, dev2@company.com")
            
            # Tags
            tags_text = st.text_input("Tags (comma-separated)", placeholder="web, frontend, react")
            
            # Version pattern
            version_pattern = st.selectbox(
                "Version Pattern",
                options=["semantic", "date", "custom"],
                index=0
            )
        
        # Form submission
        submitted = st.form_submit_button("Create Project", type="primary")
        
        if submitted:
            # Validation
            errors = []
            
            if not name.strip():
                errors.append("Project name is required")
            
            if not project_id.strip():
                errors.append("Project ID is required")
            elif not project_id.replace('-', '').replace('_', '').isalnum():
                errors.append("Project ID must contain only alphanumeric characters, hyphens, and underscores")
            elif project_service.project_exists(project_id.lower().strip()):
                errors.append(f"Project with ID '{project_id}' already exists")
            
            if errors:
                for error in errors:
                    st.error(f"{error}")
                return
            
            try:
                # Prepare project data
                project_data = {
                    'id': project_id.lower().strip(),
                    'name': name.strip(),
                    'description': description.strip() if description.strip() else None,
                    'type': ProjectType(project_type),
                    'status': ProjectStatus(status),
                    'current_version': current_version.strip() if current_version.strip() else None,
                    'repository_url': repository_url.strip() if repository_url.strip() else None,
                    'repository_branch': repository_branch.strip() if repository_branch.strip() else "main",
                    'owner': owner.strip() if owner.strip() else None,
                    'maintainers': [m.strip() for m in maintainers_text.split(',') if m.strip()] if maintainers_text.strip() else [],
                    'tags': [t.strip() for t in tags_text.split(',') if t.strip()] if tags_text.strip() else [],
                    'version_pattern': version_pattern
                }
                
                # Create project
                project = project_service.create_project(project_data)
                st.success(f"Project '{project.name}' created successfully!")
                st.balloons()
                
                # Show success message with next steps
                st.info(f"""
                🎉 **Next Steps:**
                - Switch to the "All Projects" tab to manage your project
                - Start adding releases and changelogs
                - Customize your project settings
                """)
                
            except ValueError as e:
                st.error(f"{str(e)}")
            except Exception as e:
                st.error(f"{str(e)}")
            else:
                st.error(f"Error creating project: {str(e)}")
                if st.checkbox("Show error details"):
                    st.code(traceback.format_exc())


def show_project_statistics(project_service: ProjectServiceType):
    """Display project statistics and insights."""
    st.subheader("Project Statistics")
    
    try:
        stats = project_service.get_project_statistics()
        
        # Overview metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Projects",
                value=stats['total_projects']
            )
        
        with col2:
            st.metric(
                label="Active Projects", 
                value=stats['active_projects']
            )
        
        with col3:
            st.metric(
                label="Archived Projects",
                value=stats['archived_projects']
            )
        
        with col4:
            if stats['total_projects'] > 0:
                active_percentage = round((stats['active_projects'] / stats['total_projects']) * 100, 1)
                st.metric(
                    label="Active %",
                    value=f"{active_percentage}%"
                )
        
        if stats['total_projects'] > 0:
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Projects by Status**")
                for status, count in stats['by_status'].items():
                    if count > 0:
                        st.write(f"• {status.title()}: {count}")
            
            with col2:
                st.write("**Projects by Type**")
                for ptype, count in stats['by_type'].items():
                    if count > 0:
                        st.write(f"• {ptype.replace('_', ' ').title()}: {count}")
            
            # Recent activity
            if stats['recent_activity']:
                st.write("**Recent Activity**")
                for activity in stats['recent_activity']:
                    updated_date = datetime.fromisoformat(activity['updated_at'])
                    st.write(f"• **{activity['name']}** - {updated_date.strftime('%Y-%m-%d %H:%M')}")
        
        else:
            st.info("No projects yet. Create your first project to see statistics!")
            
    except Exception as e:
        st.error(f"Error loading statistics: {str(e)}")
        if st.checkbox("Show error details", key="stats_error_details"):
            st.code(traceback.format_exc())
