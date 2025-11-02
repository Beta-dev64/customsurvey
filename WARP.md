# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

SurveyTray is a comprehensive Flask-based POSM (Point of Sale Material) retail activation system for tracking field agent executions, outlet management, and comprehensive reporting. It follows a modular architecture with blueprints, factory pattern, and extensive error handling.

## Development Commands

### Environment Setup
```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies (using yarn as preferred package manager where applicable)
pip install -r requirements.txt
```

### Database Management
```bash
# Initialize clean database
python init_db_clean.py

# Create demo users
python create_demo_users.py

# Initialize via CLI command
flask init-db

# Database statistics
flask db-stats

# Database cleanup and optimization
python -c "from pykes.models import optimize_database; optimize_database()"
```

### Running the Application
```bash
# Development server
python app.py
# or
flask run

# Production with Gunicorn
gunicorn --config gunicorn.conf.py app:app
```

### Testing
```bash
# Run all tests
pytest

# Run specific test categories
pytest -m unit          # Unit tests only
pytest -m integration   # Integration tests only
pytest -m database     # Database tests
pytest -m upload       # Upload functionality tests
pytest -m "not slow"   # Skip slow tests

# Run with coverage
pytest --cov=pykes --cov=app --cov-report=html
```

### Linting and Code Quality
```bash
# Code formatting
black .

# Linting
flake8

# Import sorting
isort .
```

### File Management
```bash
# Clean old uploaded files (30+ days)
flask cleanup-files

# Manual cleanup
find logs/ -name "*.log*" -mtime +30 -delete  # Linux/Mac
# Windows equivalent would use PowerShell Get-ChildItem with -Recurse
```

### Docker Deployment
```bash
# Build image
docker build -t surveytray .

# Run container
docker run -d \
  --name surveytray \
  -p 5000:5000 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  -e FLASK_ENV=production \
  surveytray
```

## Architecture Overview

### Core Application Structure
- **Factory Pattern**: `create_app()` function in `app.py` for flexible application creation
- **Modular Design**: Core functionality in `pykes/` package with separate modules
- **Blueprint Architecture**: Separate blueprints for admin (`app_admin.py`) and reports (`app_reports.py`)
- **Configuration Management**: Environment-based configs in `pykes/config.py` (Development/Production/Testing)

### Key Modules
- **`pykes/models.py`**: Database models and operations (SQLite with proper indexing)
- **`pykes/routes.py`**: Main route handlers and API endpoints
- **`pykes/config.py`**: Environment-based configuration classes
- **`pykes/utils.py`**: Utility functions and validation
- **`pykes/logging_config.py`**: Comprehensive logging setup with rotation
- **`pykes/image_handler.py`**: Image processing with Pillow (optimization, thumbnails)

### Database Schema
- **users**: User accounts with role-based access (`admin`, `field_agent`, `supervisor`)
- **outlets**: Retail outlet information with geographic organization
- **executions**: Field visit records with images, GPS coordinates, product availability
- **profile**: Application branding and configuration

### Security Features
- **Rate Limiting**: Flask-Limiter with configurable limits
- **CSRF Protection**: Flask-WTF with token validation
- **Input Validation**: Comprehensive validation in utils.py
- **File Upload Security**: Type validation, size limits, automatic optimization
- **Session Management**: Secure cookie settings, proper timeout handling

### Error Handling
- **Comprehensive Error Handlers**: 400, 401, 403, 404, 413, 429, 500 with JSON/HTML responses
- **Database Error Handling**: Custom DatabaseError class with proper cleanup
- **Security Event Logging**: Automated logging of unauthorized access attempts
- **Request Lifecycle Hooks**: Before/after request processing with cleanup

## Environment Configuration

### Development Environment
- **Database**: Local SQLite (`maindatabase.db`)
- **Debug Mode**: Enabled with detailed logging
- **CSRF**: Disabled for easier development
- **File Uploads**: Local `static/uploads/` directory

### Production Environment
- **Security**: HTTPS enforcement, secure cookies, CSRF enabled
- **Logging**: JSON logging to syslog, structured logging with rotation
- **Performance**: Gunicorn with multiple workers, connection pooling
- **Caching**: Simple in-memory caching (configurable to Redis)

### Testing Environment
- **Database**: In-memory SQLite for isolation
- **Rate Limiting**: Disabled
- **Upload Folder**: Temporary `tests/temp_uploads/`
- **Fixtures**: Comprehensive test fixtures in `tests/conftest.py`

## API Endpoints

### Main APIs
- **`/api/posm_deployments`**: Field execution data with pagination and filtering
- **`/api/agent_performance`**: Agent performance metrics with coverage calculations
- **Health Checks**: `/health` and `/health/ready` for monitoring

### Authentication & Authorization
- **Role-based Access**: Different permissions for admin, field_agent, supervisor
- **Session-based Auth**: Secure session management with proper cleanup
- **Regional Filtering**: Automatic filtering based on user's assigned region/state

## Data Processing

### Image Handling
- **Automatic Optimization**: Resize and compress images using Pillow
- **Thumbnail Generation**: Automatic thumbnail creation for performance
- **Format Support**: PNG, JPG, JPEG, GIF, WebP
- **Security**: File type validation, size limits (16MB default)

### Data Export
- **Multiple Formats**: CSV, Excel (openpyxl/xlsxwriter), PDF (reportlab)
- **Filtering Support**: By date range, region, agent, status
- **Large Dataset Handling**: Pagination and chunked processing

### Performance Optimization
- **Database Indexing**: Proper indexes on frequently queried columns
- **Connection Pooling**: Efficient database connection management
- **Query Optimization**: Analyzed with EXPLAIN QUERY PLAN
- **Caching**: Template and data caching with configurable backends

## Testing Strategy

### Test Categories (using pytest markers)
- **unit**: Pure unit tests for individual functions
- **integration**: Integration tests with database interactions
- **database**: Database-specific tests with fixtures
- **upload**: File upload functionality tests
- **auth**: Authentication and authorization tests
- **api**: API endpoint tests
- **smoke**: Basic functionality verification

### Test Configuration
- **Coverage Requirement**: 80% minimum coverage
- **Fixtures**: Comprehensive test fixtures in `conftest.py`
- **Parallel Execution**: Supports pytest-xdist for faster test runs
- **Test Timeout**: 300 seconds maximum per test

## Deployment Considerations

### Docker Deployment
- **Multi-stage Build**: Optimized Docker image with non-root user
- **Health Checks**: Built-in health check endpoint
- **Volume Mounts**: Separate volumes for data and logs
- **Environment Variables**: Full environment variable support

### Traditional Server Deployment
- **Systemd Service**: Complete systemd service configuration provided
- **Gunicorn Configuration**: Production-ready gunicorn.conf.py
- **Process Management**: PID files, worker lifecycle hooks
- **Log Management**: Separate access/error logs with rotation

### Database Management
- **Backup Strategy**: Database and file backup commands provided
- **Migration Support**: Schema migration scripts available
- **Performance Monitoring**: Database statistics and optimization tools

## Common Development Tasks

### Adding New Features
1. Create feature branch
2. Add route handlers to appropriate blueprint
3. Update models if database changes needed
4. Add comprehensive tests with appropriate markers
5. Update API documentation if adding endpoints
6. Run full test suite before committing

### Debugging Issues
1. Check application logs in `logs/` directory
2. Use `/health` endpoint to verify system status
3. Run `flask db-stats` to check database state
4. Enable DEBUG logging in development
5. Use pytest with `-v` flag for detailed test output

### Performance Issues
1. Check database indexes in `pykes/models.py`
2. Monitor gunicorn worker performance
3. Review cache configuration in `pykes/config.py`
4. Analyze query performance with database statistics
5. Consider Redis caching for high-traffic deployments

## Security Best Practices

### Production Deployment
- Change default passwords immediately
- Use strong SECRET_KEY (auto-generated)
- Enable HTTPS and set SESSION_COOKIE_SECURE=True
- Configure firewall rules appropriately
- Regular security updates for dependencies
- Monitor logs for suspicious activity
- Implement regular backups

### File Upload Security
- File type validation enforced
- File size limits configurable
- Automatic image optimization prevents malicious content
- Consider virus scanning for production environments