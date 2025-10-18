# InstaAuto

InstaAuto is a production-ready FastAPI application for automated Instagram content generation and publishing.

## Features

- JWT-based authentication
- Instagram OAuth integration
- Automated content analysis and generation using LLMs
- Background video generation with multiple vendor support (Pika, Runway, Stability)
- Secure Instagram access token storage
- Automated publishing with retry logic
- Comprehensive monitoring and observability
- Docker-based deployment

## Prerequisites

- Docker and Docker Compose
- Instagram Developer Account and App
- AWS Account (for S3 storage)
- API keys for chosen video generation vendors

## Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/instaatho.git
   cd instaatho
   ```

2. Copy the example environment file and fill in your credentials:
   ```bash
   cp app/.env.example .env
   ```

3. Start the services:
   ```bash
   docker-compose up -d
   ```

4. Run database migrations:
   ```bash
   docker-compose exec web alembic upgrade head
   ```

The API will be available at http://localhost:8000
OpenAPI documentation is available at http://localhost:8000/docs

## Development

### Running Tests

```bash
docker-compose exec web pytest
```

### Running tests locally without Docker (Option B)

If you prefer not to use Docker, a helper PowerShell script is available to create a virtualenv, install dependencies and run tests against a local SQLite DB:

```powershell
.\scripts\run_tests.ps1
```

The script sets `TEST_DATABASE_URL` to `sqlite+aiosqlite:///./test.db` for the test run and will create `test.db` in the repo root. The `.gitignore` excludes `test.db` and `.env` so secrets will not be committed.

### CI (example)

Use the following commands in CI to run the app's tests in a containerized environment:

```powershell
# Build services
docker-compose build --pull --no-cache

# Run migrations
docker-compose run --rm web alembic upgrade head

# Run tests
docker-compose run --rm web pytest -q
```

### Code Style

The project uses black for code formatting and flake8 for linting:

```bash
docker-compose exec web black .
docker-compose exec web flake8
```

## Security Notes

- Instagram access tokens are encrypted at rest
- Implement token rotation every 60 days
- All user data can be deleted via the admin dashboard
- GDPR compliance features are available through the API

## API Documentation

Detailed API documentation is available in:
- OpenAPI (Swagger) UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Postman Collection: [docs/postman/InstaAuto.postman_collection.json](docs/postman/InstaAuto.postman_collection.json)

## Monitoring

- Prometheus metrics: http://localhost:8000/metrics
- Admin dashboard: http://localhost:8000/admin (requires admin privileges)
- Sentry integration for error tracking

## Rate Limits

- Instagram Publishing: 25 posts per day
- Video Generation API: 100 requests per hour per vendor

## License

MIT