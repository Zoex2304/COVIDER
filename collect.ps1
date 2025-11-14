param(
    [Parameter(Mandatory=$false, ValueFromRemainingArguments=$true)]
    $Arguments
)

$Target = "all"
$FolderPath = ""

if ($Arguments) {
    if ($Arguments[0] -eq "-all" -or $Arguments[0] -eq "all") {
        $Target = "all"
    } elseif ($Arguments[0] -like "-*") {
        $Target = $Arguments[0] -replace "^-"
    } else {
        $Target = $Arguments[0]
    }
    if ($Arguments.Count -gt 1) {
        $FolderPath = $Arguments[1]
    }
}

function Get-RootFolder {
    $currentPath = Get-Location
    if ((Test-Path "$currentPath\covid-BE")) {
        return "$currentPath\covid-BE"
    } elseif ((Split-Path $currentPath) -eq $currentPath) {
        return $currentPath
    }
    return $currentPath
}

function Format-FileContent {
    param(
        [string]$FilePath,
        [string]$RootPath
    )
    $relativePath = Resolve-Path $FilePath -Relative
    $content = Get-Content $FilePath -Raw
    $separator = "=" * 80
@"
$separator
FILE: $FilePath
RELATIVE PATH: $relativePath
$separator
$content

"@
}

$ExcludeFoldersRegex = "data|venv|\.venv|env|node_modules|\.git|\.github|\.idea|\.vscode|__pycache__|vendor|dist|build|logs|\.gradle|\.mvn|docs|.vscode|.pytest_cache"
$ExcludeExtensions = @(".ps1",".exe",".dll",".so",".zip",".tar",".gz",".7z",".rar",".jpg",".jpeg",".png",".gif",".mp4",".mp3",".avi",".mov",".sqlite",".db")

$root = Get-RootFolder
Set-Location $root

Write-Host "[INFO] Root Folder: $root" -ForegroundColor Cyan
Write-Host "[INFO] Target: $Target" -ForegroundColor Yellow

$targetPath = if ($Target -eq "all") { $root } elseif ($FolderPath) { Join-Path $root $FolderPath } else { Join-Path $root $Target }

if (-not (Test-Path $targetPath)) {
    Write-Host "[ERROR] Path tidak ditemukan: $targetPath" -ForegroundColor Red
    exit 1
}

$docsFolder = Join-Path $root "docs"
if (-not (Test-Path $docsFolder)) {
    New-Item -ItemType Directory -Path $docsFolder | Out-Null
    Write-Host "[OK] Folder docs dibuat" -ForegroundColor Green
}

if ((Get-Item $targetPath).PSIsContainer) {
    $files = Get-ChildItem -Path $targetPath -File -Recurse -ErrorAction SilentlyContinue |
        Where-Object {
            -not ($_.FullName -match $ExcludeFoldersRegex) -and
            -not ($ExcludeExtensions -contains $_.Extension) -and
            -not ($_.Attributes -match "Hidden")
        }
} else {
    $files = @(Get-Item $targetPath)
}

if ($files.Count -eq 0) {
    Write-Host "[WARNING] Tidak ada file ditemukan di: $targetPath" -ForegroundColor Yellow
    exit 0
}

$baseFileName = "full_code"
$fileCount = 1
$outputFile = Join-Path $docsFolder "$baseFileName.txt"

while (Test-Path $outputFile) {
    $fileCount++
    $outputFile = Join-Path $docsFolder "$baseFileName`_v$fileCount.txt"
}

Write-Host "[INFO] Mengumpulkan file... (Total: $($files.Count) file)" -ForegroundColor Cyan

$allContent = @()
$allContent += "COLLECTION REPORT"
$allContent += "Generated: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")"
$allContent += "Target: $Target"
$allContent += "Total Files: $($files.Count)"
$allContent += "=" * 80
$allContent += "`n`n"

foreach ($file in $files) {
    try {
        if ($file.Length -gt 10MB) {
            Write-Host "[SKIP] File terlalu besar: $($file.FullName)" -ForegroundColor DarkYellow
            continue
        }
        $allContent += Format-FileContent -FilePath $file.FullName -RootPath $root
        Write-Host "[OK] $($file.FullName)" -ForegroundColor Green
    }
    catch {
        Write-Host "[ERROR] Error reading $($file.FullName): $_" -ForegroundColor Red
    }
}

$allContent -join "" | Out-File -FilePath $outputFile -Encoding UTF8

Write-Host ""
Write-Host "[SUCCESS] SELESAI!" -ForegroundColor Green
Write-Host "[OUTPUT] File tersimpan di: $outputFile" -ForegroundColor Cyan
Write-Host "[STATS] Total: $($files.Count) file(s) terkumpul" -ForegroundColor Cyan
