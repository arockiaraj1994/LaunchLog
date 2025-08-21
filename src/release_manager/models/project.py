"""
Project data models.
"""

from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator


class ProjectStatus(str, Enum):
    """Project status enumeration."""
    ACTIVE = "active"
    ARCHIVED = "archived"
    PLANNED = "planned"
    ON_HOLD = "on_hold"


class ProjectType(str, Enum):
    """Project type enumeration."""
    WEB_APPLICATION = "web_application"
    MOBILE_APP = "mobile_app"
    LIBRARY = "library"
    API = "api"
    DESKTOP_APP = "desktop_app"
    OTHER = "other"


class Project(BaseModel):
    """Project data model."""
    
    id: str = Field(..., description="Unique project identifier")
    name: str = Field(..., description="Project display name")
    description: Optional[str] = Field(None, description="Project description")
    
    # Project metadata
    type: ProjectType = Field(default=ProjectType.OTHER, description="Project type")
    status: ProjectStatus = Field(default=ProjectStatus.ACTIVE, description="Project status")
    
    # Repository information
    repository_url: Optional[str] = Field(None, description="Git repository URL")
    repository_branch: str = Field(default="main", description="Default branch")
    
    # Project paths and configuration
    project_path: Optional[Path] = Field(None, description="Local project path")
    config: Dict[str, Any] = Field(default_factory=dict, description="Project-specific configuration")
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.now, description="Project creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update timestamp")
    
    # Versioning
    current_version: Optional[str] = Field(None, description="Current version")
    version_pattern: str = Field(default="semantic", description="Versioning pattern (semantic, date, custom)")
    
    # Project team and ownership
    owner: Optional[str] = Field(None, description="Project owner")
    maintainers: List[str] = Field(default_factory=list, description="Project maintainers")
    
    # Tags and categorization
    tags: List[str] = Field(default_factory=list, description="Project tags")
    category: Optional[str] = Field(None, description="Project category")
    
    class Config:
        """Pydantic configuration."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Path: lambda v: str(v)
        }
    
    @field_validator('id')
    @classmethod
    def validate_id(cls, v):
        """Validate project ID format."""
        if not v or not v.replace('-', '').replace('_', '').isalnum():
            raise ValueError('Project ID must contain only alphanumeric characters, hyphens, and underscores')
        return v.lower()
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        """Validate project name."""
        if not v or len(v.strip()) < 2:
            raise ValueError('Project name must be at least 2 characters long')
        return v.strip()
    
    def update_timestamp(self) -> None:
        """Update the last modified timestamp."""
        self.updated_at = datetime.now()
    
    def add_tag(self, tag: str) -> None:
        """Add a tag to the project."""
        if tag and tag not in self.tags:
            self.tags.append(tag)
            self.update_timestamp()
    
    def remove_tag(self, tag: str) -> None:
        """Remove a tag from the project."""
        if tag in self.tags:
            self.tags.remove(tag)
            self.update_timestamp()
    
    def add_maintainer(self, maintainer: str) -> None:
        """Add a maintainer to the project."""
        if maintainer and maintainer not in self.maintainers:
            self.maintainers.append(maintainer)
            self.update_timestamp()
    
    def remove_maintainer(self, maintainer: str) -> None:
        """Remove a maintainer from the project."""
        if maintainer in self.maintainers:
            self.maintainers.remove(maintainer)
            self.update_timestamp()


class ProjectSummary(BaseModel):
    """Lightweight project summary model."""
    
    id: str
    name: str
    description: Optional[str]
    status: ProjectStatus
    type: ProjectType
    current_version: Optional[str]
    updated_at: datetime
    
    class Config:
        """Pydantic configuration."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
        }
