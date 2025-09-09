# GreenOps Copilot - Database Setup

This document provides comprehensive instructions for setting up, managing, and maintaining the database for the GreenOps Copilot application. GreenOps Copilot helps development teams optimize their GitHub repositories and CI/CD pipelines for cost and carbon efficiency.

## Database Configuration

The application uses SQLAlchemy as the ORM and supports multiple database backends:

- **SQLite** (default, for development)
- **PostgreSQL** (recommended for production)

### Environment Variables

Configure your database connection using environment variables:

```bash
# SQLite (default)
DATABASE_URL=sqlite:///./greenops_copilot.db

# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost:5432/greenops_copilot
```

## Setup Instructions

### 1. Install Dependencies

Make sure you have the required Python packages installed:

```bash
pip install -r requirements.txt
pip install alembic psycopg2-binary  # For PostgreSQL support
```

### 2. Initialize the Database

Run the following command to create all database tables:

```bash
python -m scripts.init_db
```

### 3. Set Up Migrations (Alembic)

If you haven't set up Alembic migrations yet, run:

```bash
python -m scripts.setup_database
```

This will:
1. Initialize Alembic if needed
2. Create an initial migration
3. Apply all pending migrations

### 4. Seed the Database (Optional)

To populate the database with test data for development:

```bash
python -m scripts.seed_database
```

## Managing Migrations

### Create a New Migration

When you make changes to the database models, create a new migration:

```bash
python -m scripts.create_migration -m "Your migration message"
```

### Apply Migrations

To apply all pending migrations:

```bash
alembic upgrade head
# or
python -m scripts.create_migration upgrade
```

### Revert a Migration

To revert the last migration:

```bash
alembic downgrade -1
# or
python -m scripts.create_migration downgrade -1
```

## Database Schema

### Core Tables

- `users` - Application users
- `repositories` - GitHub repositories being analyzed
- `workflows` - GitHub Actions workflows
- `workflow_runs` - Individual workflow runs
- `repository_analyses` - Repository-level analysis results
- `workflow_analyses` - Workflow-level analysis results
- `optimizations` - Optimization suggestions and their status

### Integration Tables

- `github_installations` - GitHub App installations
- `github_repositories` - GitHub repositories (denormalized)
- `slack_installations` - Slack app installations
- `slack_messages` - Messages sent to Slack

## Backup and Restore

### Backup Database

```bash
# SQLite
cp ecocommit.db ecocommit.backup.$(date +%Y%m%d).db

# PostgreSQL
pg_dump -U username -d ecocommit > ecocommit_backup_$(date +%Y%m%d).sql
```

### Restore Database

```bash
# SQLite
cp ecocommit.backup.db ecocommit.db

# PostgreSQL
psql -U username -d ecocommit < ecocommit_backup.sql
```

## Troubleshooting

### Database Connection Issues

1. **SQLite**: Ensure the database file is writable by the application
2. **PostgreSQL**:
   - Check if the database exists
   - Verify the user has proper permissions
   - Ensure the server is running and accessible

### Migration Issues

1. If migrations fail, check the `alembic_version` table to see the current version
2. To reset the database, delete it and run the initialization script again
3. For complex migrations, create a custom migration script

## Production Considerations

1. **Use PostgreSQL** for better performance and reliability
2. **Enable connection pooling** (e.g., PgBouncer)
3. **Set up regular backups**
4. **Monitor database performance**
5. **Use read replicas** for scaling read operations

## License

This project is licensed under the MIT License - see the [LICENSE](../LICENSE) file for details.
