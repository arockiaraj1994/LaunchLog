"""
Application settings and configuration management.
"""

import os
from pathlib import Path
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class AppSettings(BaseSettings):
    """Application settings loaded from environment variables and defaults."""
    
    # Application Information
    app_name: str = Field(default="Launchlog", env="APP_NAME")
    app_version: str = Field(default="0.1.0", env="APP_VERSION")
    debug: bool = Field(default=False, env="DEBUG")
    
    # Streamlit Configuration
    streamlit_server_port: int = Field(default=8501, env="STREAMLIT_SERVER_PORT")
    streamlit_server_address: str = Field(default="localhost", env="STREAMLIT_SERVER_ADDRESS")
    
    # Data Storage Paths
    data_directory: Path = Field(default=Path("./data"), env="DATA_DIRECTORY")
    projects_directory: Path = Field(default=Path("./data/projects"), env="PROJECTS_DIRECTORY")
    templates_directory: Path = Field(default=Path("./data/templates"), env="TEMPLATES_DIRECTORY")
    
    # Git Integration
    git_integration_enabled: bool = Field(default=False, env="GIT_INTEGRATION_ENABLED")
    default_git_branch: str = Field(default="main", env="DEFAULT_GIT_BRANCH")
    
    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: Optional[Path] = Field(default=None, env="LOG_FILE")
    
    # Database Configuration
    database_type: str = Field(default="sqlite", env="DATABASE_TYPE")  # "sqlite" or "mysql"
    
    # SQLite Configuration
    sqlite_database_path: Path = Field(default=Path("./data/database.db"), env="SQLITE_DATABASE_PATH")
    
    # MySQL Configuration (for production)
    mysql_host: str = Field(default="localhost", env="MYSQL_HOST")
    mysql_port: int = Field(default=3306, env="MYSQL_PORT")
    mysql_username: str = Field(default="root", env="MYSQL_USERNAME")
    mysql_password: str = Field(default="", env="MYSQL_PASSWORD")
    mysql_database: str = Field(default="launchlog", env="MYSQL_DATABASE")
    
    # Test Configuration
    test_database_path: Path = Field(default=Path("./data/test_database.db"), env="TEST_DATABASE_PATH")
    
    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        """Initialize settings and create necessary directories."""
        super().__init__(**kwargs)
        self._create_directories()
    
    def _create_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        directories = [
            self.data_directory,
            self.projects_directory,
            self.templates_directory,
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
        
        # Create log directory if log file is specified
        if self.log_file:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)
    
    @property
    def project_root(self) -> Path:
        """Get the project root directory."""
        return Path(__file__).parent.parent.parent.parent
    
    def get_project_path(self, project_name: str) -> Path:
        """Get the path to a specific project's data directory."""
        return self.projects_directory / project_name
    
    def get_template_path(self, template_name: str) -> Path:
        """Get the path to a specific template file."""
        return self.templates_directory / template_name
    
    def get_database_url(self, testing: bool = False) -> str:
        """Get the appropriate database URL based on configuration."""
        if testing:
            # Always use SQLite for testing
            return f"sqlite:///{self.test_database_path}"
        
        if self.database_type.lower() == "mysql":
            return (f"mysql+pymysql://{self.mysql_username}:{self.mysql_password}"
                   f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}")
        else:
            # Default to SQLite
            return f"sqlite:///{self.sqlite_database_path}"
    
    def is_sqlite(self, testing: bool = False) -> bool:
        """Check if the current database configuration is SQLite."""
        return testing or self.database_type.lower() == "sqlite"
    
    def is_mysql(self, testing: bool = False) -> bool:
        """Check if the current database configuration is MySQL."""
        return not testing and self.database_type.lower() == "mysql"


# Global settings instance
settings = AppSettings()
