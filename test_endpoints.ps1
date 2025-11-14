# ===================================================================
# File: test_endpoints.ps1
# PowerShell script to test all API endpoints (Fixed encoding issues)
# ===================================================================

# Set output encoding to UTF-8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$baseUrl = "http://localhost:8000"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "COVID-19 API Endpoint Testing" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Function to make API call and display result
function Test-Endpoint {
    param(
        [string]$Method = "GET",
        [string]$Endpoint,
        [string]$Description,
        [hashtable]$Body = $null,
        [switch]$IsBinary = $false
    )
    
    Write-Host "Testing: $Description" -ForegroundColor Yellow
    Write-Host "Endpoint: $Method $Endpoint" -ForegroundColor Gray
    
    try {
        if ($Body) {
            $jsonBody = $Body | ConvertTo-Json
            $response = Invoke-RestMethod -Uri "$baseUrl$Endpoint" -Method $Method -Body $jsonBody -ContentType "application/json"
        } else {
            $response = Invoke-RestMethod -Uri "$baseUrl$Endpoint" -Method $Method
        }
        
        Write-Host "✅ SUCCESS" -ForegroundColor Green
        
        # Handle binary responses (images)
        if ($IsBinary) {
            Write-Host "Response: [Binary image data - PNG file]" -ForegroundColor White
        } else {
            Write-Host "Response (first 500 chars):" -ForegroundColor Gray
            $responseText = ($response | ConvertTo-Json -Depth 3 -Compress)
            if ($responseText.Length -gt 500) {
                Write-Host $responseText.Substring(0, 500) "..." -ForegroundColor White
            } else {
                Write-Host $responseText -ForegroundColor White
            }
        }
    }
    catch {
        Write-Host "❌ FAILED" -ForegroundColor Red
        Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    }
    
    Write-Host ""
    Start-Sleep -Milliseconds 500
}

# ===================================================================
# ROOT & HEALTH CHECKS
# ===================================================================

Write-Host "`n=== ROOT & HEALTH CHECKS ===" -ForegroundColor Cyan

Test-Endpoint -Endpoint "/" -Description "Root endpoint"
Test-Endpoint -Endpoint "/health" -Description "Health check"
Test-Endpoint -Endpoint "/api/v1/info" -Description "API info"

# ===================================================================
# TIME SERIES ENDPOINTS
# ===================================================================

Write-Host "`n=== TIME SERIES ENDPOINTS ===" -ForegroundColor Cyan

Test-Endpoint -Endpoint "/api/v1/time-series/global" -Description "Global timeline"
Test-Endpoint -Endpoint "/api/v1/time-series/country/US" -Description "US country timeline"
Test-Endpoint -Endpoint "/api/v1/time-series/country/China" -Description "China country timeline"
Test-Endpoint -Endpoint "/api/v1/time-series/daily-statistics" -Description "Daily statistics"
Test-Endpoint -Endpoint "/api/v1/time-series/date-range" -Description "Date range"

# ===================================================================
# GEOGRAPHICAL ENDPOINTS
# ===================================================================

Write-Host "`n=== GEOGRAPHICAL ENDPOINTS ===" -ForegroundColor Cyan

Test-Endpoint -Endpoint "/api/v1/geographical/countries-summary" -Description "Countries summary"
Test-Endpoint -Endpoint "/api/v1/geographical/top-countries?metric=Confirmed&limit=10" -Description "Top 10 countries by confirmed cases"
Test-Endpoint -Endpoint "/api/v1/geographical/top-countries?metric=Deaths&limit=5" -Description "Top 5 countries by deaths"
Test-Endpoint -Endpoint "/api/v1/geographical/country/US/details" -Description "US country details"
Test-Endpoint -Endpoint "/api/v1/geographical/country/China/details" -Description "China country details"
Test-Endpoint -Endpoint "/api/v1/geographical/provinces/US" -Description "US provinces"
Test-Endpoint -Endpoint "/api/v1/geographical/compare-countries?countries=US&countries=China&countries=Italy" -Description "Compare US, China, Italy"

# ===================================================================
# STATISTICS ENDPOINTS
# ===================================================================

Write-Host "`n=== STATISTICS ENDPOINTS ===" -ForegroundColor Cyan

Test-Endpoint -Endpoint "/api/v1/statistics/global-metrics" -Description "Global metrics"
Test-Endpoint -Endpoint "/api/v1/statistics/mortality-rates" -Description "Mortality rates by country"
Test-Endpoint -Endpoint "/api/v1/statistics/recovery-rates" -Description "Recovery rates by country"
Test-Endpoint -Endpoint "/api/v1/statistics/correlation-matrix" -Description "Correlation matrix"
Test-Endpoint -Endpoint "/api/v1/statistics/distribution-stats?metric=Confirmed" -Description "Distribution stats for Confirmed"
Test-Endpoint -Endpoint "/api/v1/statistics/outliers?metric=Deaths" -Description "Outliers for Deaths"

# ===================================================================
# DASHBOARD ENDPOINTS
# ===================================================================

Write-Host "`n=== DASHBOARD ENDPOINTS ===" -ForegroundColor Cyan

Test-Endpoint -Endpoint "/api/v1/dashboard/summary" -Description "Dashboard summary"
Test-Endpoint -Endpoint "/api/v1/dashboard/kpis" -Description "KPIs"
Test-Endpoint -Endpoint "/api/v1/dashboard/recent-updates" -Description "Recent updates"

# ===================================================================
# PREDICTIONS ENDPOINTS
# ===================================================================

Write-Host "`n=== PREDICTIONS ENDPOINTS ===" -ForegroundColor Cyan

Test-Endpoint -Endpoint "/api/v1/predictions/country/US?days=7&format=json" -Description "Predict US cases for 7 days"
Test-Endpoint -Endpoint "/api/v1/predictions/country/China?days=14&format=json" -Description "Predict China cases for 14 days"

# ===================================================================
# TABLE ENDPOINTS
# ===================================================================

Write-Host "`n=== TABLE ENDPOINTS ===" -ForegroundColor Cyan

Test-Endpoint -Endpoint "/api/v1/tables/all-data?page=1&page_size=10" -Description "All data (paginated)"
Test-Endpoint -Endpoint "/api/v1/tables/countries-list" -Description "Countries list"
Test-Endpoint -Endpoint "/api/v1/tables/daily-summary?page=1&page_size=10" -Description "Daily summary (paginated)"
Test-Endpoint -Endpoint "/api/v1/tables/country-timeline/US?page=1&page_size=10" -Description "US timeline (paginated)"

# ===================================================================
# ANALYSIS ENDPOINTS (with data processing)
# ===================================================================

Write-Host "`n=== ANALYSIS ENDPOINTS ===" -ForegroundColor Cyan

Test-Endpoint -Method "POST" -Endpoint "/api/v1/analysis/process-raw-data" -Description "Process raw data" -Body @{
    filename = "covid_19_data.csv"
}

Test-Endpoint -Endpoint "/api/v1/analysis/global-report-image" -Description "Global report image" -IsBinary

# ===================================================================
# VISUALIZATION ENDPOINTS (Image generation)
# ===================================================================

Write-Host "`n=== VISUALIZATION ENDPOINTS ===" -ForegroundColor Cyan

Test-Endpoint -Endpoint "/api/v1/visualizations/time-series-chart" -Description "Time series chart" -IsBinary
Test-Endpoint -Endpoint "/api/v1/visualizations/geographical-chart" -Description "Geographical chart" -IsBinary
Test-Endpoint -Endpoint "/api/v1/visualizations/top-countries-chart?metric=Confirmed&limit=10" -Description "Top countries chart" -IsBinary

# ===================================================================
# COMPARISON ENDPOINTS
# ===================================================================

Write-Host "`n=== COMPARISON ENDPOINTS ===" -ForegroundColor Cyan

Test-Endpoint -Endpoint "/api/v1/comparisons/timeline-chart?countries=US&countries=China&countries=Italy" -Description "Timeline comparison" -IsBinary
Test-Endpoint -Endpoint "/api/v1/comparisons/composition-chart?n=15" -Description "Composition chart" -IsBinary

# ===================================================================
# SUMMARY
# ===================================================================

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Testing Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📊 Check the output above for any failed endpoints" -ForegroundColor Yellow
Write-Host "📚 Visit http://localhost:8000/docs for interactive API documentation" -ForegroundColor Yellow
Write-Host ""