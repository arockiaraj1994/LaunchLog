"""
Service factory for creating project services based on configuration.
"""

from typing import Union
from ..config.settings import settings
from .project_service import ProjectService
from .database_service import DatabaseProjectService


class ProjectServiceFactory:
    """Factory for creating project services based on configuration."""
    
    @staticmethod
    def create_service(use_database: bool = None, testing: bool = False) -> Union[ProjectService, DatabaseProjectService]:
        """
        Create a project service based on configuration.
        
        Args:
            use_database: Whether to use database service. If None, uses settings.
            testing: Whether this is for testing
            
        Returns:
            Project service instance (either file-based or database-based)
        """
        if use_database is None:
            # Check if database dependencies are available and configuration is set
            try:
                import sqlalchemy
                use_database = True
            except ImportError:
                use_database = False
        
        if use_database:
            return DatabaseProjectService(testing=testing)
        else:
            return ProjectService()
    
    @staticmethod
    def create_database_service(testing: bool = False) -> DatabaseProjectService:
        """
        Create a database project service.
        
        Args:
            testing: Whether this is for testing
            
        Returns:
            Database project service instance
        """
        return DatabaseProjectService(testing=testing)
    
    @staticmethod
    def create_file_service() -> ProjectService:
        """
        Create a file-based project service.
        
        Returns:
            File-based project service instance
        """
        return ProjectService()


# Convenience function for getting the default service
def get_project_service(testing: bool = False) -> Union[ProjectService, DatabaseProjectService]:
    """
    Get the default project service based on current configuration.
    
    Args:
        testing: Whether this is for testing
        
    Returns:
        Project service instance
    """
    return ProjectServiceFactory.create_service(testing=testing)
