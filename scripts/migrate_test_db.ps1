$ErrorActionPreference = "Stop"

if (-not $env:TEST_DATABASE_URL) {
    throw "Set TEST_DATABASE_URL to a dedicated local PostgreSQL test database."
}

$testUrl = [System.Uri]$env:TEST_DATABASE_URL
if ($testUrl.Scheme -notin @("postgresql", "postgresql+psycopg") -or
    $testUrl.Host -notin @("localhost", "127.0.0.1", "::1") -or
    $testUrl.AbsolutePath -notmatch "test") {
    throw "Refusing migration: TEST_DATABASE_URL must target localhost and a database name containing 'test'."
}

$env:DATABASE_URL = $env:TEST_DATABASE_URL
Push-Location (Join-Path $PSScriptRoot "..")
try {
    alembic -c backend\alembic.ini upgrade head
}
finally {
    Pop-Location
}
