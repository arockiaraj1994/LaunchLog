"""
Project service layer for managing project operations.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
from src.release_manager.models.project import Project, ProjectSummary, ProjectStatus, ProjectType
from src.release_manager.config.settings import settings


class ProjectService:
    """Service class for managing project operations."""
    
    def __init__(self):
        """Initialize the project service."""
        self.projects_dir = settings.projects_directory
        self.projects_dir.mkdir(parents=True, exist_ok=True)
    
    def create_project(self, project_data: Dict[str, Any]) -> Project:
        """
        Create a new project.
        
        Args:
            project_data: Dictionary containing project information
            
        Returns:
            Created Project instance
            
        Raises:
            ValueError: If project with the same ID already exists
        """
        # Validate project doesn't already exist
        if self.project_exists(project_data.get('id', '')):
            raise ValueError(f"Project with ID '{project_data['id']}' already exists")
        
        # Create project instance
        project = Project(**project_data)
        
        # Save to file
        self._save_project(project)
        
        # Create project directory structure
        self._create_project_structure(project)
        
        return project
    
    def get_project(self, project_id: str) -> Optional[Project]:
        """
        Get a project by ID.
        
        Args:
            project_id: The project identifier
            
        Returns:
            Project instance if found, None otherwise
        """
        project_file = self.projects_dir / f"{project_id}.json"
        
        if not project_file.exists():
            return None
        
        try:
            with open(project_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return Project(**data)
        except (json.JSONDecodeError, Exception):
            return None
    
    def list_projects(self) -> List[ProjectSummary]:
        """
        List all projects as summaries.
        
        Returns:
            List of ProjectSummary instances
        """
        projects = []
        
        for project_file in self.projects_dir.glob("*.json"):
            try:
                with open(project_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Create summary from full project data
                summary = ProjectSummary(
                    id=data['id'],
                    name=data['name'],
                    description=data.get('description'),
                    status=data.get('status', 'active'),  # Let Pydantic handle string conversion
                    type=data.get('type', 'other'),  # Let Pydantic handle string conversion
                    current_version=data.get('current_version'),
                    updated_at=datetime.fromisoformat(data['updated_at'])
                )
                projects.append(summary)
            except (json.JSONDecodeError, KeyError, ValueError):
                # Skip invalid project files
                continue
        
        # Sort by updated_at descending
        return sorted(projects, key=lambda p: p.updated_at, reverse=True)
    
    def update_project(self, project_id: str, updates: Dict[str, Any]) -> Optional[Project]:
        """
        Update an existing project.
        
        Args:
            project_id: The project identifier
            updates: Dictionary of fields to update
            
        Returns:
            Updated Project instance if found, None otherwise
        """
        project = self.get_project(project_id)
        if not project:
            return None
        
        # Update fields
        for key, value in updates.items():
            if hasattr(project, key):
                setattr(project, key, value)
        
        # Update timestamp
        project.update_timestamp()
        
        # Save updated project
        self._save_project(project)
        
        return project
    
    def delete_project(self, project_id: str) -> bool:
        """
        Delete a project.
        
        Args:
            project_id: The project identifier
            
        Returns:
            True if project was deleted, False if not found
        """
        project_file = self.projects_dir / f"{project_id}.json"
        project_dir = settings.get_project_path(project_id)
        
        if not project_file.exists():
            return False
        
        try:
            # Remove project file
            project_file.unlink()
            
            # Remove project directory if it exists
            if project_dir.exists():
                import shutil
                shutil.rmtree(project_dir)
            
            return True
        except Exception:
            return False
    
    def project_exists(self, project_id: str) -> bool:
        """
        Check if a project exists.
        
        Args:
            project_id: The project identifier
            
        Returns:
            True if project exists, False otherwise
        """
        project_file = self.projects_dir / f"{project_id}.json"
        return project_file.exists()
    
    def get_projects_by_status(self, status: ProjectStatus) -> List[ProjectSummary]:
        """
        Get projects filtered by status.
        
        Args:
            status: The project status to filter by
            
        Returns:
            List of ProjectSummary instances
        """
        all_projects = self.list_projects()
        return [p for p in all_projects if p.status == status]
    
    def get_projects_by_type(self, project_type: ProjectType) -> List[ProjectSummary]:
        """
        Get projects filtered by type.
        
        Args:
            project_type: The project type to filter by
            
        Returns:
            List of ProjectSummary instances
        """
        all_projects = self.list_projects()
        return [p for p in all_projects if p.type == project_type]
    
    def search_projects(self, query: str) -> List[ProjectSummary]:
        """
        Search projects by name, description, or tags.
        
        Args:
            query: Search query string
            
        Returns:
            List of matching ProjectSummary instances
        """
        if not query.strip():
            return self.list_projects()
        
        query_lower = query.lower().strip()
        matching_projects = []
        
        for project_file in self.projects_dir.glob("*.json"):
            try:
                with open(project_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Search in name, description, and tags
                matches = (
                    query_lower in data.get('name', '').lower() or
                    query_lower in data.get('description', '').lower() or
                    any(query_lower in tag.lower() for tag in data.get('tags', []))
                )
                
                if matches:
                    summary = ProjectSummary(
                        id=data['id'],
                        name=data['name'],
                        description=data.get('description'),
                        status=data.get('status', 'active'),  # Let Pydantic handle string conversion
                        type=data.get('type', 'other'),  # Let Pydantic handle string conversion
                        current_version=data.get('current_version'),
                        updated_at=datetime.fromisoformat(data['updated_at'])
                    )
                    matching_projects.append(summary)
            except (json.JSONDecodeError, KeyError, ValueError):
                continue
        
        return sorted(matching_projects, key=lambda p: p.updated_at, reverse=True)
    
    def get_project_statistics(self) -> Dict[str, Any]:
        """
        Get project statistics.
        
        Returns:
            Dictionary containing project statistics
        """
        projects = self.list_projects()
        total_projects = len(projects)
        
        if total_projects == 0:
            return {
                'total_projects': 0,
                'active_projects': 0,
                'archived_projects': 0,
                'by_type': {},
                'by_status': {},
                'recent_activity': []
            }
        
        # Count by status
        status_counts = {}
        for status in ProjectStatus:
            status_counts[status.value] = len([p for p in projects if p.status == status.value])
        
        # Count by type
        type_counts = {}
        for ptype in ProjectType:
            type_counts[ptype.value] = len([p for p in projects if p.type == ptype.value])
        
        # Recent activity (last 5 updated projects)
        recent_activity = projects[:5]
        
        return {
            'total_projects': total_projects,
            'active_projects': status_counts.get('active', 0),
            'archived_projects': status_counts.get('archived', 0),
            'by_type': type_counts,
            'by_status': status_counts,
            'recent_activity': [
                {
                    'id': p.id,
                    'name': p.name,
                    'updated_at': p.updated_at.isoformat()
                }
                for p in recent_activity
            ]
        }
    
    def _save_project(self, project: Project) -> None:
        """
        Save project to file.
        
        Args:
            project: Project instance to save
        """
        project_file = self.projects_dir / f"{project.id}.json"
        
        # Use Pydantic's JSON serialization which handles datetime and enums
        project_json = project.model_dump_json(indent=2)
        
        # Write to file
        with open(project_file, 'w') as f:
            f.write(project_json)
    
    def _create_project_structure(self, project: Project) -> None:
        """
        Create directory structure for a project.
        
        Args:
            project: Project instance
        """
        project_dir = settings.get_project_path(project.id)
        project_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        subdirs = ['releases', 'changelogs', 'templates', 'exports']
        for subdir in subdirs:
            (project_dir / subdir).mkdir(exist_ok=True)
        
        # Create a project info file
        info_file = project_dir / 'project_info.md'
        info_content = f"""# {project.name}

{project.description or 'No description provided.'}

## Project Information

- **ID**: `{project.id}`
- **Type**: {project.type.replace('_', ' ').title()}
- **Status**: {project.status.title()}
- **Created**: {project.created_at.strftime('%Y-%m-%d %H:%M:%S')}
- **Version Pattern**: {project.version_pattern}

## Directory Structure

- `releases/` - Release information and notes
- `changelogs/` - Change log entries
- `templates/` - Custom release note templates
- `exports/` - Exported release notes and documents

## Tags

{', '.join(f'`{tag}`' for tag in project.tags) if project.tags else 'No tags'}

## Team

{f'**Owner**: {project.owner}' if project.owner else 'No owner assigned'}

{f'**Maintainers**: {", ".join(project.maintainers)}' if project.maintainers else 'No maintainers assigned'}
"""
        
        with open(info_file, 'w', encoding='utf-8') as f:
            f.write(info_content)
