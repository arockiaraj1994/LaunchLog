# Release Manager

A comprehensive dashboard for managing change logs and release notes across multiple projects.

## Features

- 📊 **Multi-Project Dashboard**: Manage release notes for multiple projects from a single interface
- 📝 **Project Management**: Create, edit, and organize projects with comprehensive metadata
- �️ **Dual Storage Options**: Choose between SQLite/MySQL databases or file-based storage
- 🔍 **Advanced Search**: Search and filter projects by name, type, status, and more
- � **Project Analytics**: Real-time statistics and insights into project portfolio
- ⚡ **Performance**: Optimized for both small teams (SQLite) and large organizations (MySQL)
- 🧪 **Testing**: Comprehensive test suite with separate test databases

## Tech Stack

- **UV**: Fast Python package installer and resolver
- **Streamlit**: Interactive web application framework
- **Python 3.10+**: Core programming language
- **SQLAlchemy**: Database ORM for PostgreSQL, MySQL, SQLite
- **Pydantic**: Data validation and settings management
- **PyMySQL**: MySQL database connector

## Project Structure

```
release-manager/
├── src/
│   └── release_manager/
│       ├── __init__.py
│       ├── app.py              # Main Streamlit application
│       ├── config/
│       │   ├── __init__.py
│       │   └── settings.py     # Application configuration
│       ├── models/
│       │   ├── __init__.py
│       │   ├── project.py      # Project data models
│       │   ├── release.py      # Release data models
│       │   └── changelog.py    # Changelog data models
│       ├── services/
│       │   ├── __init__.py
│       │   ├── project_service.py
│       │   ├── release_service.py
│       │   └── changelog_service.py
│       ├── ui/
│       │   ├── __init__.py
│       │   ├── components/     # Reusable UI components
│       │   ├── pages/          # Streamlit pages
│       │   └── utils.py        # UI utilities
│       └── utils/
│           ├── __init__.py
│           ├── file_utils.py
│           └── git_utils.py
├── data/
│   ├── projects/              # Project data storage
│   └── templates/             # Release note templates
├── tests/
│   ├── __init__.py
│   ├── test_models/
│   ├── test_services/
│   └── test_utils/
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
└── run.py                     # Application entry point
```

## Getting Started

### Prerequisites

- Python 3.10 or higher
- UV package manager

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd release-manager
   ```

2. Install dependencies using UV:
   ```bash
   uv sync
   ```

3. Configure database (optional):
   ```bash
   cp .env.example .env
   # Edit .env to configure database settings
   # For development, SQLite is used by default
   ```

4. Run the application:
   uv sync
   ```

3. Copy environment configuration:
   ```bash
   cp .env.example .env
   ```

### Running the Application

```bash
# Using UV
uv run streamlit run src/release_manager/app.py

# Or using the entry point
uv run python run.py
```

The application will be available at `http://localhost:8501`

## Development

### Setup Development Environment

```bash
# Install development dependencies
uv sync --group dev

# Run tests
uv run pytest

# Format code
uv run black src tests
uv run isort src tests

# Type checking
uv run mypy src
```

### Running Tests

```bash
# Run standard pytest suite
uv run pytest tests/

# Test database functionality specifically
uv run python test_database.py

# Test file-based storage
uv run python test_project_management.py

# Compare both storage backends
uv run python test_service_comparison.py
```

## Database Configuration

The application supports multiple storage backends:

### SQLite (Default)
- Zero configuration required
- Perfect for development and small teams
- Automatic database creation

### MySQL (Production)
- Scalable for large teams
- ACID compliance and concurrent access
- Requires server setup

See [`docs/DATABASE_SETUP.md`](docs/DATABASE_SETUP.md) for detailed configuration instructions.

## Storage Backends

| Feature | File Storage | SQLite | MySQL |
|---------|--------------|--------|--------|
| Setup Complexity | None | Minimal | Moderate |
| Concurrent Users | Single | Limited | Unlimited |
| Data Integrity | Basic | ACID | ACID |
| Query Performance | Linear | Indexed | Optimized |
| Backup | File Copy | File Copy | Database Tools |
| Best For | Prototyping | Development | Production |

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and ensure code quality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.
