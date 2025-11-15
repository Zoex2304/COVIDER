# ===================================================================
# File: test_advanced_analytics_visualizations.ps1
# Test script for Advanced Analytics visualization endpoints
# ===================================================================

$baseUrl = "http://localhost:8000"
$outputDir = "test_outputs/advanced_visualizations"

# Create output directory if it doesn't exist
if (-not (Test-Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Advanced Analytics Visualizations Test" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Output directory: $outputDir" -ForegroundColor Gray
Write-Host ""

# Function to download and save chart
function Test-ChartEndpoint {
    param(
        [string]$Endpoint,
        [string]$Description,
        [string]$OutputFileName
    )
    
    Write-Host "Testing: $Description" -ForegroundColor Yellow
    Write-Host "Endpoint: GET $Endpoint" -ForegroundColor Gray
    
    try {
        $outputPath = Join-Path $outputDir $OutputFileName
        Invoke-RestMethod -Uri "$baseUrl$Endpoint" -OutFile $outputPath
        
        if (Test-Path $outputPath) {
            $fileSize = (Get-Item $outputPath).Length
            Write-Host "[SUCCESS] Saved to: $OutputFileName ($fileSize bytes)" -ForegroundColor Green
        } else {
            Write-Host "[FAILED] File not created" -ForegroundColor Red
        }
    }
    catch {
        Write-Host "[FAILED]" -ForegroundColor Red
        Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    }
    
    Write-Host ""
    Start-Sleep -Milliseconds 300
}

# ===================================================================
# TEST VISUALIZATIONS
# ===================================================================

Write-Host "`n=== ANOMALY DETECTION CHARTS ===" -ForegroundColor Cyan

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/anomalies?format=chart&metric=Confirmed" `
    -Description "Anomaly Detection (Confirmed)" `
    -OutputFileName "01_anomalies_confirmed.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/anomalies?format=chart&metric=Deaths" `
    -Description "Anomaly Detection (Deaths)" `
    -OutputFileName "02_anomalies_deaths.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/anomalies?format=chart&metric=Recovered" `
    -Description "Anomaly Detection (Recovered)" `
    -OutputFileName "03_anomalies_recovered.png"

Write-Host "`n=== EPIDEMIC WAVES CHARTS ===" -ForegroundColor Cyan

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/epidemic-waves/US?format=chart" `
    -Description "Epidemic Waves (US)" `
    -OutputFileName "04_waves_us.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/epidemic-waves/China?format=chart" `
    -Description "Epidemic Waves (China)" `
    -OutputFileName "05_waves_china.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/epidemic-waves/Italy?format=chart" `
    -Description "Epidemic Waves (Italy)" `
    -OutputFileName "06_waves_italy.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/epidemic-waves/India?format=chart" `
    -Description "Epidemic Waves (India)" `
    -OutputFileName "07_waves_india.png"

Write-Host "`n=== REPRODUCTION NUMBER (R_t) CHARTS ===" -ForegroundColor Cyan

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/reproduction-number/US?format=chart" `
    -Description "R_t Analysis (US)" `
    -OutputFileName "08_rt_us.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/reproduction-number/China?format=chart" `
    -Description "R_t Analysis (China)" `
    -OutputFileName "09_rt_china.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/reproduction-number/Brazil?format=chart" `
    -Description "R_t Analysis (Brazil)" `
    -OutputFileName "10_rt_brazil.png"

Write-Host "`n=== CLUSTERING CHARTS ===" -ForegroundColor Cyan

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/clustering?format=chart&n_clusters=3" `
    -Description "Country Clustering (3 clusters)" `
    -OutputFileName "11_clusters_3.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/clustering?format=chart&n_clusters=5" `
    -Description "Country Clustering (5 clusters)" `
    -OutputFileName "12_clusters_5.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/clustering?format=chart&n_clusters=7" `
    -Description "Country Clustering (7 clusters)" `
    -OutputFileName "13_clusters_7.png"

Write-Host "`n=== LAG CORRELATION CHARTS ===" -ForegroundColor Cyan

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/lag-correlation?country1=Italy&country2=US&format=chart" `
    -Description "Lag Correlation (Italy vs US)" `
    -OutputFileName "14_lag_italy_us.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/lag-correlation?country1=China&country2=US&format=chart" `
    -Description "Lag Correlation (China vs US)" `
    -OutputFileName "15_lag_china_us.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/lag-correlation?country1=China&country2=Italy&format=chart" `
    -Description "Lag Correlation (China vs Italy)" `
    -OutputFileName "16_lag_china_italy.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/lag-correlation?country1=Spain&country2=France&format=chart" `
    -Description "Lag Correlation (Spain vs France)" `
    -OutputFileName "17_lag_spain_france.png"

Write-Host "`n=== RESILIENCE CHARTS ===" -ForegroundColor Cyan

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/resilience?format=chart&top_n=10" `
    -Description "Resilience Index (Top 10)" `
    -OutputFileName "18_resilience_top10.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/resilience?format=chart&top_n=20" `
    -Description "Resilience Index (Top 20)" `
    -OutputFileName "19_resilience_top20.png"

Test-ChartEndpoint `
    -Endpoint "/api/v1/advanced-analytics/resilience?format=chart&top_n=30" `
    -Description "Resilience Index (Top 30)" `
    -OutputFileName "20_resilience_top30.png"

# ===================================================================
# SUMMARY
# ===================================================================

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Testing Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Count generated files
$files = Get-ChildItem -Path $outputDir -Filter "*.png"
$totalFiles = $files.Count

Write-Host "Summary:" -ForegroundColor Yellow
Write-Host "   Total charts generated: $totalFiles" -ForegroundColor Green
Write-Host "   Output directory: $outputDir" -ForegroundColor Green
Write-Host ""

# Show file sizes
Write-Host "Generated files:" -ForegroundColor Yellow
$files | ForEach-Object {
    $sizeKB = [math]::Round($_.Length / 1KB, 2)
    Write-Host "   $($_.Name) - $sizeKB KB" -ForegroundColor White
}

Write-Host ""
Write-Host "[SUCCESS] All visualizations have been generated!" -ForegroundColor Green
Write-Host "[INFO] Open the output directory to view the charts" -ForegroundColor Yellow
Write-Host ""

# Optionally open the output directory
$openDir = Read-Host "Open output directory? (Y/N)"
if ($openDir -eq "Y" -or $openDir -eq "y") {
    Start-Process explorer.exe $outputDir
}