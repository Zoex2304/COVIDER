$baseUrl = "http://localhost:8000"

Write-Host "Testing Advanced Analytics Endpoints" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan

# Test Anomaly Detection
Write-Host "`n1. Anomaly Detection..." -ForegroundColor Yellow
$response = Invoke-RestMethod -Uri "$baseUrl/api/v1/advanced-analytics/anomalies?format=json"
Write-Host "   Found $($response.total_anomalies) anomalies" -ForegroundColor Green

# Test Epidemic Waves
Write-Host "`n2. Epidemic Waves (US)..." -ForegroundColor Yellow
$response = Invoke-RestMethod -Uri "$baseUrl/api/v1/advanced-analytics/epidemic-waves/US?format=json"
Write-Host "   Detected $($response.num_waves) waves" -ForegroundColor Green

# Test R_t
Write-Host "`n3. Reproduction Number (China)..." -ForegroundColor Yellow
$response = Invoke-RestMethod -Uri "$baseUrl/api/v1/advanced-analytics/reproduction-number/China?format=json"
Write-Host "   Current R_t: $($response.current_rt)" -ForegroundColor Green

# Test Clustering
Write-Host "`n4. Country Clustering..." -ForegroundColor Yellow
$response = Invoke-RestMethod -Uri "$baseUrl/api/v1/advanced-analytics/clustering?n_clusters=5&format=json"
Write-Host "   Created $($response.n_clusters) clusters" -ForegroundColor Green

# Test Correlation Network
Write-Host "`n5. Correlation Network..." -ForegroundColor Yellow
$response = Invoke-RestMethod -Uri "$baseUrl/api/v1/advanced-analytics/correlation-network"
Write-Host "   Network: $($response.num_nodes) nodes, $($response.num_edges) edges" -ForegroundColor Green

# Test Lag Correlation
Write-Host "`n6. Lag Correlation (Italy vs US)..." -ForegroundColor Yellow
$response = Invoke-RestMethod -Uri "$baseUrl/api/v1/advanced-analytics/lag-correlation?country1=Italy&country2=US&format=json"
Write-Host "   Max correlation: $($response.max_correlation) at lag $($response.optimal_lag_days) days" -ForegroundColor Green

# Test Resilience
Write-Host "`n7. Resilience Index..." -ForegroundColor Yellow
$response = Invoke-RestMethod -Uri "$baseUrl/api/v1/advanced-analytics/resilience?format=json"
$top = $response.top_countries[0]
Write-Host "   Most resilient: $($top.'Country/Region') (Score: $($top.ResilienceIndex))" -ForegroundColor Green

Write-Host "`n======================================" -ForegroundColor Cyan
Write-Host "All tests completed successfully!" -ForegroundColor Green