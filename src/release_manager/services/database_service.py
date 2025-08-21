"""
Database service for managing project data with SQLAlchemy.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pathlib import Path

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import func, and_, or_

from ..models.db_models import DatabaseManager, ProjectModel
from ..models.project import Project, ProjectSummary, ProjectStatus, ProjectType
from ..config.settings import settings


class DatabaseProjectService:
    """Database-backed project service using SQLAlchemy."""
    
    def __init__(self, testing: bool = False):
        """
        Initialize the database project service.
        
        Args:
            testing: Whether to use test database configuration
        """
        self.testing = testing
        self.database_url = settings.get_database_url(testing=testing)
        self.db_manager = DatabaseManager(self.database_url)
        
        # Create tables if they don't exist
        self.db_manager.create_tables()
    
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
        session = self.db_manager.get_session()
        try:
            # Check if project already exists
            existing = session.query(ProjectModel).filter(ProjectModel.id == project_data.get('id')).first()
            if existing:
                raise ValueError(f"Project with ID '{project_data['id']}' already exists")
            
            # Create Pydantic project for validation
            project = Project(**project_data)
            
            # Convert to SQLAlchemy model
            db_project = ProjectModel.from_pydantic(project.model_dump())
            
            # Save to database
            session.add(db_project)
            session.commit()
            session.refresh(db_project)
            
            # Convert back to Pydantic model
            return Project(**db_project.to_dict())
            
        except SQLAlchemyError as e:
            session.rollback()
            raise ValueError(f"Database error: {str(e)}")
        finally:
            session.close()
    
    def get_project(self, project_id: str) -> Optional[Project]:
        """
        Get a project by ID.
        
        Args:
            project_id: The project identifier
            
        Returns:
            Project instance if found, None otherwise
        """
        session = self.db_manager.get_session()
        try:
            db_project = session.query(ProjectModel).filter(ProjectModel.id == project_id).first()
            if db_project:
                return Project(**db_project.to_dict())
            return None
        finally:
            session.close()
    
    def list_projects(self) -> List[ProjectSummary]:
        """
        List all projects as summaries.
        
        Returns:
            List of ProjectSummary instances
        """
        session = self.db_manager.get_session()
        try:
            db_projects = session.query(ProjectModel).order_by(ProjectModel.updated_at.desc()).all()
            
            summaries = []
            for db_project in db_projects:
                summary_data = {
                    'id': db_project.id,
                    'name': db_project.name,
                    'description': db_project.description,
                    'status': db_project.status.value if db_project.status else 'active',
                    'type': db_project.type.value if db_project.type else 'other',
                    'current_version': db_project.current_version,
                    'updated_at': db_project.updated_at or datetime.utcnow()
                }
                summaries.append(ProjectSummary(**summary_data))
            
            return summaries
        finally:
            session.close()
    
    def update_project(self, project_id: str, updates: Dict[str, Any]) -> Optional[Project]:
        """
        Update an existing project.
        
        Args:
            project_id: The project identifier
            updates: Dictionary of fields to update
            
        Returns:
            Updated Project instance if found, None otherwise
        """
        session = self.db_manager.get_session()
        try:
            db_project = session.query(ProjectModel).filter(ProjectModel.id == project_id).first()
            if not db_project:
                return None
            
            # Update fields
            for key, value in updates.items():
                if hasattr(db_project, key):
                    # Handle enum fields
                    if key == 'status' and isinstance(value, str):
                        value = ProjectStatus(value)
                    elif key == 'type' and isinstance(value, str):
                        value = ProjectType(value)
                    
                    setattr(db_project, key, value)
            
            # Update timestamp
            db_project.updated_at = datetime.utcnow()
            
            session.commit()
            session.refresh(db_project)
            
            return Project(**db_project.to_dict())
            
        except SQLAlchemyError as e:
            session.rollback()
            raise ValueError(f"Database error: {str(e)}")
        finally:
            session.close()
    
    def delete_project(self, project_id: str) -> bool:
        """
        Delete a project.
        
        Args:
            project_id: The project identifier
            
        Returns:
            True if project was deleted, False if not found
        """
        session = self.db_manager.get_session()
        try:
            db_project = session.query(ProjectModel).filter(ProjectModel.id == project_id).first()
            if not db_project:
                return False
            
            session.delete(db_project)
            session.commit()
            return True
            
        except SQLAlchemyError as e:
            session.rollback()
            raise ValueError(f"Database error: {str(e)}")
        finally:
            session.close()
    
    def project_exists(self, project_id: str) -> bool:
        """
        Check if a project exists.
        
        Args:
            project_id: The project identifier
            
        Returns:
            True if project exists, False otherwise
        """
        session = self.db_manager.get_session()
        try:
            exists = session.query(ProjectModel).filter(ProjectModel.id == project_id).first() is not None
            return exists
        finally:
            session.close()
    
    def search_projects(self, query: str) -> List[ProjectSummary]:
        """
        Search projects by name or description.
        
        Args:
            query: Search query string
            
        Returns:
            List of matching ProjectSummary instances
        """
        session = self.db_manager.get_session()
        try:
            # Case-insensitive search in name and description
            db_projects = session.query(ProjectModel).filter(
                or_(
                    ProjectModel.name.ilike(f'%{query}%'),
                    ProjectModel.description.ilike(f'%{query}%')
                )
            ).order_by(ProjectModel.updated_at.desc()).all()
            
            summaries = []
            for db_project in db_projects:
                summary_data = {
                    'id': db_project.id,
                    'name': db_project.name,
                    'description': db_project.description,
                    'status': db_project.status.value if db_project.status else 'active',
                    'type': db_project.type.value if db_project.type else 'other',
                    'current_version': db_project.current_version,
                    'updated_at': db_project.updated_at or datetime.utcnow()
                }
                summaries.append(ProjectSummary(**summary_data))
            
            return summaries
        finally:
            session.close()
    
    def get_project_statistics(self) -> Dict[str, Any]:
        """
        Get project statistics.
        
        Returns:
            Dictionary containing project statistics
        """
        session = self.db_manager.get_session()
        try:
            # Total projects
            total_projects = session.query(ProjectModel).count()
            
            # Active projects
            active_projects = session.query(ProjectModel).filter(
                ProjectModel.status == ProjectStatus.ACTIVE
            ).count()
            
            # Count by status
            status_counts = {}
            for status in ProjectStatus:
                count = session.query(ProjectModel).filter(ProjectModel.status == status).count()
                status_counts[status.value] = count
            
            # Count by type
            type_counts = {}
            for ptype in ProjectType:
                count = session.query(ProjectModel).filter(ProjectModel.type == ptype).count()
                type_counts[ptype.value] = count
            
            # Recent activity (last 5 updated projects)
            recent_projects = session.query(ProjectModel).order_by(
                ProjectModel.updated_at.desc()
            ).limit(5).all()
            
            recent_activity = []
            for project in recent_projects:
                recent_activity.append({
                    'id': project.id,
                    'name': project.name,
                    'updated_at': project.updated_at.isoformat() if project.updated_at else None
                })
            
            # Archived projects (archived status)
            archived_projects = session.query(ProjectModel).filter(
                ProjectModel.status == ProjectStatus.ARCHIVED
            ).count()
            
            return {
                'total_projects': total_projects,
                'active_projects': active_projects,
                'archived_projects': archived_projects,
                'by_status': status_counts,
                'by_type': type_counts,
                'recent_activity': recent_activity
            }
        finally:
            session.close()
    
    def get_projects_by_status(self, status: ProjectStatus) -> List[ProjectSummary]:
        """
        Get projects filtered by status.
        
        Args:
            status: Project status to filter by
            
        Returns:
            List of ProjectSummary instances
        """
        session = self.db_manager.get_session()
        try:
            db_projects = session.query(ProjectModel).filter(
                ProjectModel.status == status
            ).order_by(ProjectModel.updated_at.desc()).all()
            
            summaries = []
            for db_project in db_projects:
                summary_data = {
                    'id': db_project.id,
                    'name': db_project.name,
                    'description': db_project.description,
                    'status': db_project.status.value if db_project.status else 'active',
                    'type': db_project.type.value if db_project.type else 'other',
                    'current_version': db_project.current_version,
                    'updated_at': db_project.updated_at or datetime.utcnow()
                }
                summaries.append(ProjectSummary(**summary_data))
            
            return summaries
        finally:
            session.close()
    
    def get_projects_by_type(self, project_type: ProjectType) -> List[ProjectSummary]:
        """
        Get projects filtered by type.
        
        Args:
            project_type: Project type to filter by
            
        Returns:
            List of ProjectSummary instances
        """
        session = self.db_manager.get_session()
        try:
            db_projects = session.query(ProjectModel).filter(
                ProjectModel.type == project_type
            ).order_by(ProjectModel.updated_at.desc()).all()
            
            summaries = []
            for db_project in db_projects:
                summary_data = {
                    'id': db_project.id,
                    'name': db_project.name,
                    'description': db_project.description,
                    'status': db_project.status.value if db_project.status else 'active',
                    'type': db_project.type.value if db_project.type else 'other',
                    'current_version': db_project.current_version,
                    'updated_at': db_project.updated_at or datetime.utcnow()
                }
                summaries.append(ProjectSummary(**summary_data))
            
            return summaries
        finally:
            session.close()
    
    def cleanup_test_data(self):
        """Clean up test data (only for testing)."""
        if self.testing:
            self.db_manager.drop_tables()
            self.db_manager.create_tables()
