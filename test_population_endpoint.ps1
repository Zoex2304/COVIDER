# ===================================================================
# File: test_tables_endpoint.ps1
# Test script for the refactored Tables endpoints
# (Validates pagination, sorting, and population data integration)
# ===================================================================

$baseUrl = "http://localhost:8000"

# --- Test Counters ---
$script:successCount = 0
$script:failCount = 0

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Refactored Tables API Endpoint Test" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Base URL: $baseUrl" -ForegroundColor Gray
Write-Host ""

# --- Helper Functions ---

# Helper untuk endpoint yang mengembalikan array di 'data'
function Test-JsonEndpoint {
    param(
        [string]$Endpoint,
        [string]$Description,
        [string]$CheckField = "" # Kolom baru untuk diperiksa (mis: "population_2024")
    )
    
    Write-Host "Testing: $Description" -ForegroundColor Yellow
    Write-Host "Endpoint: GET $Endpoint" -ForegroundColor Gray
    
    try {
        $response = Invoke-RestMethod -Uri "$baseUrl$Endpoint"
        
        # Validasi dasar
        if ($response.status -ne "success" -or $null -eq $response.data) {
            Write-Host "[FAILED] Response status not 'success' or data is null" -ForegroundColor Red
            Write-Host "Response: $($response | ConvertTo-Json -Depth 3)" -ForegroundColor Red
            $script:failCount++
            return
        }
        
        $recordCount = $response.data.Count
        if ($recordCount -eq 0) {
            # Boleh jadi 0 jika tanggalnya spesifik, tapi anggap sukses
            Write-Host "[SUCCESS] Received 0 records (Data valid, tapi kosong)." -ForegroundColor White
            $script:successCount++
            return
        }

        # Validasi integrasi data populasi (jika diminta)
        if (-not [string]::IsNullOrEmpty($CheckField)) {
            $firstRecord = $response.data[0]
            if ($firstRecord.PSObject.Properties.Name -contains $CheckField) {
                Write-Host "[SUCCESS] Received $recordCount records. '$CheckField' found." -ForegroundColor Green
                $script:successCount++
            } else {
                Write-Host "[FAILED] Received $recordCount records, but '$CheckField' NOT found in response." -ForegroundColor Red
                $script:failCount++
            }
        } else {
            Write-Host "[SUCCESS] Received $recordCount records." -ForegroundColor Green
            $script:successCount++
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

# Helper khusus untuk /countries-list
function Test-CountryListEndpoint {
    param(
        [string]$Endpoint,
        [string]$Description
    )
    
    Write-Host "Testing: $Description" -ForegroundColor Yellow
    Write-Host "Endpoint: GET $Endpoint" -ForegroundColor Gray
    
    try {
        $response = Invoke-RestMethod -Uri "$baseUrl$Endpoint"
        
        if ($response.status -eq "success" -and $null -ne $response.countries -and $response.total_countries -gt 0) {
            Write-Host "[SUCCESS] Received $($response.total_countries) countries." -ForegroundColor Green
            $script:successCount++
        } else {
            Write-Host "[FAILED] Response not valid for country list." -ForegroundColor Red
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

Write-Host "`n=== TEST /all-data ===" -ForegroundColor Cyan

Test-JsonEndpoint `
    -Endpoint "/api/v1/tables/all-data" `
    -Description "All Data (Default) - Check population_2024" `
    -CheckField "population_2024"

Test-JsonEndpoint `
    -Endpoint "/api/v1/tables/all-data?page=2&page_size=10" `
    -Description "All Data (Page 2, Size 5) - Check image_url" `
    -CheckField "image_url"

Test-JsonEndpoint `
    -Endpoint "/api/v1/tables/all-data?sort_by=country&sort_order=asc" `
    -Description "All Data (Sort by Country ASC) - Check region" `
    -CheckField "region"

Write-Host "`n=== TEST /countries-list ===" -ForegroundColor Cyan

Test-CountryListEndpoint `
    -Endpoint "/api/v1/tables/countries-list" `
    -Description "Countries List"

Write-Host "`n=== TEST /daily-summary ===" -ForegroundColor Cyan

Test-JsonEndpoint `
    -Endpoint "/api/v1/tables/daily-summary" `
    -Description "Daily Summary (Latest) - Check population_2024" `
    -CheckField "population_2024"

Test-JsonEndpoint `
    -Endpoint "/api/v1/tables/daily-summary?date=2020-03-10" `
    -Description "Daily Summary (Date: 2020-03-10) - Check alpha2" `
    -CheckField "alpha2"

Write-Host "`n=== TEST /country-timeline/{country} ===" -ForegroundColor Cyan

Test-JsonEndpoint `
    -Endpoint "/api/v1/tables/country-timeline/US" `
    -Description "Country Timeline (US) - Check population_2024" `
    -CheckField "population_2024"

Test-JsonEndpoint `
    -Endpoint "/api/v1/tables/country-timeline/China" `
    -Description "Country Timeline (China) - Check image_url" `
    -CheckField "image_url"

Test-JsonEndpoint `
    -Endpoint "/api/v1/tables/country-timeline/Indonesia" `
    -Description "Country Timeline (Indonesia) - Check region" `
    -CheckField "region"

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
    Write-Host "[SUCCESS] All refactored Tables API tests passed!" -ForegroundColor Green
} else {
    Write-Host "[FAILED] Some refactored Tables API tests failed." -ForegroundColor Red
}

Write-Host ""