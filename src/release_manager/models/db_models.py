"""
SQLAlchemy database models for the release manager.
"""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Column, Integer, String, Text, DateTime, JSON, 
    Boolean, Enum as SQLEnum, create_engine
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import enum

from .project import ProjectStatus, ProjectType

Base = declarative_base()


class ProjectModel(Base):
    """SQLAlchemy model for Project."""
    
    __tablename__ = 'projects'
    
    # Primary key
    id = Column(String(255), primary_key=True, index=True)
    
    # Basic information
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    
    # Project metadata
    type = Column(SQLEnum(ProjectType), default=ProjectType.OTHER, nullable=False, index=True)
    status = Column(SQLEnum(ProjectStatus), default=ProjectStatus.ACTIVE, nullable=False, index=True)
    
    # Repository information
    repository_url = Column(String(500), nullable=True)
    repository_branch = Column(String(255), default='main', nullable=False)
    
    # Project paths and configuration
    project_path = Column(String(500), nullable=True)
    config = Column(JSON, nullable=True, default=dict)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, index=True)
    
    # Versioning
    current_version = Column(String(100), nullable=True)
    version_pattern = Column(String(50), default='semantic', nullable=False)
    
    # Project team and ownership
    owner = Column(String(255), nullable=True, index=True)
    maintainers = Column(JSON, nullable=True, default=list)  # List of maintainer names
    
    # Tags and categorization
    tags = Column(JSON, nullable=True, default=list)  # List of tags
    category = Column(String(100), nullable=True, index=True)
    
    def __repr__(self):
        return f"<ProjectModel(id='{self.id}', name='{self.name}', status='{self.status}')>"
    
    def to_dict(self) -> dict:
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'type': self.type.value if self.type else None,
            'status': self.status.value if self.status else None,
            'repository_url': self.repository_url,
            'repository_branch': self.repository_branch,
            'project_path': self.project_path,
            'config': self.config or {},
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'current_version': self.current_version,
            'version_pattern': self.version_pattern,
            'owner': self.owner,
            'maintainers': self.maintainers or [],
            'tags': self.tags or [],
            'category': self.category
        }
    
    @classmethod
    def from_pydantic(cls, project_data: dict) -> 'ProjectModel':
        """Create SQLAlchemy model from Pydantic model data."""
        # Handle enum conversion
        if isinstance(project_data.get('type'), str):
            project_data['type'] = ProjectType(project_data['type'])
        if isinstance(project_data.get('status'), str):
            project_data['status'] = ProjectStatus(project_data['status'])
        
        # Handle datetime conversion
        if isinstance(project_data.get('created_at'), str):
            project_data['created_at'] = datetime.fromisoformat(project_data['created_at'])
        if isinstance(project_data.get('updated_at'), str):
            project_data['updated_at'] = datetime.fromisoformat(project_data['updated_at'])
        
        # Handle Path object
        if project_data.get('project_path'):
            project_data['project_path'] = str(project_data['project_path'])
        
        return cls(**project_data)


class ReleaseModel(Base):
    """SQLAlchemy model for Release (for future use)."""
    
    __tablename__ = 'releases'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(String(255), nullable=False, index=True)
    version = Column(String(100), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    release_notes = Column(Text, nullable=True)
    
    # Release metadata
    is_prerelease = Column(Boolean, default=False, nullable=False)
    is_draft = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    published_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<ReleaseModel(id='{self.id}', project_id='{self.project_id}', version='{self.version}')>"


class ChangelogEntryModel(Base):
    """SQLAlchemy model for Changelog Entry (for future use)."""
    
    __tablename__ = 'changelog_entries'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(String(255), nullable=False, index=True)
    version = Column(String(100), nullable=False)
    entry_type = Column(String(50), nullable=False)  # 'added', 'changed', 'deprecated', 'removed', 'fixed', 'security'
    description = Column(Text, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<ChangelogEntryModel(id='{self.id}', project_id='{self.project_id}', type='{self.entry_type}')>"


# Database session and engine management
class DatabaseManager:
    """Manages database connections and sessions."""
    
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.engine = create_engine(database_url, echo=False)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_tables(self):
        """Create all tables in the database."""
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self):
        """Get a database session."""
        return self.SessionLocal()
    
    def drop_tables(self):
        """Drop all tables (useful for testing)."""
        Base.metadata.drop_all(bind=self.engine)


def get_sqlite_url(db_path: str = "data/projects.db") -> str:
    """Get SQLite database URL."""
    return f"sqlite:///{db_path}"


def get_mysql_url(
    host: str,
    port: int,
    username: str,
    password: str,
    database: str
) -> str:
    """Get MySQL database URL."""
    return f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}"
