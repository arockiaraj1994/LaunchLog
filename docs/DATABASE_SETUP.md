# Database Configuration Guide

The Release Manager now supports both file-based storage and database storage for project data. This guide explains how to configure and use both options.

## Storage Options

### 1. SQLite (Default for Testing & Development)
- **Pros**: Zero configuration, serverless, portable
- **Cons**: Single-user, limited concurrent access
- **Best for**: Development, testing, small teams

### 2. MySQL (Recommended for Production)
- **Pros**: Multi-user, scalable, ACID compliance, concurrent access
- **Cons**: Requires server setup and configuration
- **Best for**: Production environments, large teams

### 3. File-based JSON (Legacy)
- **Pros**: Human-readable, simple
- **Cons**: Not scalable, no ACID compliance
- **Best for**: Quick prototyping only

## Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
# Database Configuration
DATABASE_TYPE=sqlite  # or "mysql"

# SQLite Configuration (default)
SQLITE_DATABASE_PATH=./data/database.db
TEST_DATABASE_PATH=./data/test_database.db

# MySQL Configuration (for production)
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USERNAME=release_manager
MYSQL_PASSWORD=your_secure_password
MYSQL_DATABASE=release_manager
```

### SQLite Setup (Development)

1. Set environment variables:
   ```bash
   DATABASE_TYPE=sqlite
   SQLITE_DATABASE_PATH=./data/database.db
   ```

2. The database file will be created automatically when the application starts.

### MySQL Setup (Production)

1. Install MySQL Server:
   ```bash
   # Ubuntu/Debian
   sudo apt update
   sudo apt install mysql-server
   
   # CentOS/RHEL
   sudo yum install mysql-server
   
   # macOS
   brew install mysql
   ```

2. Create database and user:
   ```sql
   CREATE DATABASE release_manager;
   CREATE USER 'release_manager'@'localhost' IDENTIFIED BY 'your_secure_password';
   GRANT ALL PRIVILEGES ON release_manager.* TO 'release_manager'@'localhost';
   FLUSH PRIVILEGES;
   ```

3. Set environment variables:
   ```bash
   DATABASE_TYPE=mysql
   MYSQL_HOST=localhost
   MYSQL_PORT=3306
   MYSQL_USERNAME=release_manager
   MYSQL_PASSWORD=your_secure_password
   MYSQL_DATABASE=release_manager
   ```

4. Install MySQL client library:
   ```bash
   uv add pymysql
   ```

## Database Schema

The application automatically creates the following tables:

### `projects` Table
- `id` (VARCHAR(255), PRIMARY KEY) - Unique project identifier
- `name` (VARCHAR(255), NOT NULL) - Project display name
- `description` (TEXT) - Project description
- `type` (ENUM) - Project type (web_application, mobile_app, library, api, desktop_app, other)
- `status` (ENUM) - Project status (active, archived, planned, on_hold)
- `repository_url` (VARCHAR(500)) - Git repository URL
- `repository_branch` (VARCHAR(255)) - Default branch name
- `project_path` (VARCHAR(500)) - Local project path
- `config` (JSON) - Project-specific configuration
- `created_at` (DATETIME) - Creation timestamp
- `updated_at` (DATETIME) - Last update timestamp
- `current_version` (VARCHAR(100)) - Current version
- `version_pattern` (VARCHAR(50)) - Versioning pattern
- `owner` (VARCHAR(255)) - Project owner
- `maintainers` (JSON) - List of maintainers
- `tags` (JSON) - Project tags
- `category` (VARCHAR(100)) - Project category

### Future Tables
- `releases` - Release information
- `changelog_entries` - Changelog entries

## Migration

### From File-based to Database

The application supports both storage methods simultaneously. To migrate:

1. Export existing projects from file storage
2. Configure database settings
3. Import projects to database
4. Switch `DATABASE_TYPE` to your preferred database

### Data Migration Script

```python
from src.release_manager.services.service_factory import ProjectServiceFactory

# Create both services
file_service = ProjectServiceFactory.create_file_service()
db_service = ProjectServiceFactory.create_database_service()

# Migrate all projects
projects = file_service.list_projects()
for project_summary in projects:
    project = file_service.get_project(project_summary.id)
    if project:
        try:
            db_service.create_project(project.model_dump())
            print(f"Migrated: {project.name}")
        except Exception as e:
            print(f"Error migrating {project.name}: {e}")
```

## Testing

The application includes comprehensive tests for both storage backends:

```bash
# Test database functionality
uv run python test_database.py

# Compare file vs database performance
uv run python test_service_comparison.py

# Test original file-based functionality
uv run python test_project_management.py
```

## Performance Considerations

### SQLite
- Excellent for single-user applications
- Good performance for < 10,000 projects
- Automatic vacuum and optimization
- File locking prevents corruption

### MySQL
- Excellent for multi-user applications
- Scales to millions of projects
- Connection pooling for better performance
- ACID compliance with transactions
- Full-text search capabilities

### Recommendations

- **Development**: Use SQLite with `DATABASE_TYPE=sqlite`
- **Testing**: Use SQLite with separate test database
- **Production (Small Team)**: SQLite is sufficient
- **Production (Large Team)**: Use MySQL with proper configuration
- **CI/CD**: Always use SQLite for automated tests

## Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check MySQL service is running: `sudo systemctl status mysql`
   - Verify credentials and database exists
   - Check firewall settings

2. **Permission Errors**
   - Ensure database user has proper privileges
   - Check file permissions for SQLite database file

3. **Migration Issues**
   - Backup data before migration
   - Check for duplicate project IDs
   - Validate data integrity after migration

### Logging

Enable debug logging to troubleshoot database issues:

```bash
LOG_LEVEL=DEBUG
```

This will show SQL queries and database operations in the application logs.
