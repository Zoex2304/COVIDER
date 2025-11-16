# ===================================================================
# File: test_population_endpoint.ps1
# Test script for the new Population data endpoint
# ===================================================================

$baseUrl = "http://localhost:8000"

# --- Test Counters ---
$script:successCount = 0
$script:failCount = 0

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Population API Endpoint Test" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Base URL: $baseUrl" -ForegroundColor Gray
Write-Host ""

# Function to test JSON endpoint and check response
function Test-JsonEndpoint {
    param(
        [string]$Endpoint,
        [string]$Description
    )
    
    Write-Host "Testing: $Description" -ForegroundColor Yellow
    Write-Host "Endpoint: GET $Endpoint" -ForegroundColor Gray
    
    try {
        # Panggil endpoint dan simpan respons
        $response = Invoke-RestMethod -Uri "$baseUrl$Endpoint"
        
        # Validasi respons
        if ($response.status -eq "success" -and $null -ne $response.data) {
            $recordCount = $response.data.Count
            $totalRecords = $response.pagination.total_records
            Write-Host "[SUCCESS] Received $recordCount records (Total: $totalRecords)" -ForegroundColor Green
            $script:successCount++
        } else {
            Write-Host "[FAILED] Response status not 'success' or data is null" -ForegroundColor Red
            Write-Host "Response: $($response | ConvertTo-Json -Depth 3)" -ForegroundColor Red
            $script:failCount++
        }
    }
    catch {
        Write-Host "[FAILED]" -ForegroundColor Red
        Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
        $script:failCount++
    }
    
    Write-Host ""
    Start-Sleep -Milliseconds 300
}

# ===================================================================
# TEST JSON ENDPOINTS
# ===================================================================

Write-Host "`n=== POPULATION DATA TESTS ===" -ForegroundColor Cyan

Test-JsonEndpoint `
    -Endpoint "/api/v1/population/all" `
    -Description "Default (Page 1, 20 results, sort by population desc)"

Test-JsonEndpoint `
    -Endpoint "/api/v1/population/all?page=2" `
    -Description "Page 2"

Test-JsonEndpoint `
    -Endpoint "/api/v1/population/all?page_size=5" `
    -Description "Page Size 5"

Test-JsonEndpoint `
    -Endpoint "/api/v1/population/all?sort_by=country&sort_order=asc" `
    -Description "Sort by Country ASC"

Test-JsonEndpoint `
    -Endpoint "/api/v1/population/all?sort_by=region&sort_order=asc&page_size=10" `
    -Description "Sort by Region ASC (10 results)"

Test-JsonEndpoint `
    -Endpoint "/api/v1/population/all?sort_by=invalid_column" `
    -Description "Invalid Sort Column (should use default)"

# ===================================================================
# SUMMARY
# ===================================================================

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Testing Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$totalTests = $script:successCount + $script:failCount

Write-Host "Summary:" -ForegroundColor Yellow
Write-Host "   Total Tests: $totalTests"
Write-Host "   Successful: $script:successCount" -ForegroundColor Green
Write-Host "   Failed: $script:failCount" -ForegroundColor Red
Write-Host ""

if ($script:failCount -eq 0) {
    Write-Host "[SUCCESS] All population API tests passed!" -ForegroundColor Green
} else {
    Write-Host "[FAILED] Some population API tests failed." -ForegroundColor Red
}

Write-Host ""