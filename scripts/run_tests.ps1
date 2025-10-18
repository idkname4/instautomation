param(
    [string]$EnvFile = ".env"
)

Write-Host "Creating and activating virtual environment..."
python -m venv .venv
.\.venv\Scripts\Activate.ps1

Write-Host "Installing dependencies..."
python -m pip install --upgrade pip
pip install -r requirements.txt

Write-Host "Setting TEST_DATABASE_URL to sqlite local test.db"
$env:TEST_DATABASE_URL = 'sqlite+aiosqlite:///./test.db'

Write-Host "Running migrations (SQLite)"
alembic upgrade head

Write-Host "Running pytest"
pytest -q
