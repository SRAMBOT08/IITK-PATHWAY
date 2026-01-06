# Quick run script for Docker pipeline
# Usage: .\run_docker.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Pathway-based Backstory Evaluator" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is running
try {
    & docker ps | Out-Null
} catch {
    Write-Host "ERROR: Docker is not running. Please start Docker Desktop." -ForegroundColor Red
    exit 1
}

Write-Host "Running pipeline with Pathway framework..." -ForegroundColor Green
Write-Host ""

# Run pipeline and copy results back
# Make sure to set GEMINI_API_KEY environment variable first:
# $env:GEMINI_API_KEY="your_api_key_here"
docker run --rm `
    -e GEMINI_API_KEY=$env:GEMINI_API_KEY `
    -v "${PWD}:/host" `
    iitk-backstory-evaluator `
    --story-id large_test `
    --novel novel.txt `
    --backstory backstory.txt `
    --num-claims 8

# Copy results from container to Windows
Write-Host ""
Write-Host "Copying results to Windows..." -ForegroundColor Yellow
docker run --rm -v "${PWD}:/host" iitk-backstory-evaluator sh -c "cp -r results.csv *_details.json /host/ 2>/dev/null || true"

Write-Host ""
Write-Host "✓ Done! Check results.csv and *_details.json" -ForegroundColor Green
