$root = "C:\Projets\MHM_311"
$dataDir = "$root\donnees"
$historyDir = "$root\donnees\historique"
$logFile = "$root\veille\journal_mise_a_jour.txt"

$url = "https://donnees.montreal.ca/dataset/5866f832-676d-4b07-be6a-e99c21eb17e4/resource/2cfa0e06-9be4-49a6-b7f1-ee9f2363a872/download/requetes311.csv"

$date = Get-Date -Format "yyyy-MM-dd"
$activeFile = "$dataDir\requetes_311.csv"
$previousFile = "$dataDir\requetes_311_precedent.csv"
$historyFile = "$historyDir\requetes_311_$date.csv"
$partFile = "$historyFile.part"

New-Item -ItemType Directory -Force -Path $dataDir | Out-Null
New-Item -ItemType Directory -Force -Path $historyDir | Out-Null
New-Item -ItemType Directory -Force -Path "$root\veille" | Out-Null

$seuil = 0
if (Test-Path $activeFile) {
    $seuil = (Get-Item $activeFile).Length * 0.95
}

try {
    Write-Host "Telechargement des donnees 311 (reprise possible)..."
    & curl.exe -L -C - --retry 10 --retry-delay 5 --fail -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64)" -o $partFile $url
    if ($LASTEXITCODE -ne 0) { throw "curl a echoue (code $LASTEXITCODE)" }

    $taille = (Get-Item $partFile).Length
    if ($taille -lt $seuil) {
        throw "Fichier trop petit : $([math]::Round($taille/1MB,1)) Mo, seuil $([math]::Round($seuil/1MB,1)) Mo"
    }

    Move-Item $partFile $historyFile -Force

    if (Test-Path $activeFile) { Copy-Item $activeFile $previousFile -Force }
    Copy-Item $historyFile $activeFile -Force

    $message = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') | Succes | $date | $([math]::Round($taille/1MB,1)) Mo"
    Add-Content -Path $logFile -Value $message -Encoding UTF8
    Write-Host $message
}
catch {
    $message = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') | Echec | $($_.Exception.Message)"
    Add-Content -Path $logFile -Value $message -Encoding UTF8
    Write-Host $message
}