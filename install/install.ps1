# SACI installer for Windows (x64; CPU, or Vulkan GPU with $env:SACI_GPU="vulkan"). No admin rights.
#   irm https://raw.githubusercontent.com/PedroBSB/saci/main/install/install.ps1 | iex
$ErrorActionPreference = "Stop"
$repo = if ($env:SACI_REPO) { $env:SACI_REPO } else { "PedroBSB/saci" }
$ver = if ($env:SACI_VERSION) { $env:SACI_VERSION } else { "latest" }
$home_ = if ($env:SACI_HOME) { $env:SACI_HOME } else { "$env:USERPROFILE\.saci" }
$model = $env:SACI_MODEL
$target = "x86_64-pc-windows-msvc" + $(if ($env:SACI_GPU) { "-$env:SACI_GPU" } else { "" })
# SACI_DOWNLOAD_BASE points at a mirror or a local folder (file:///C:/release) for tests
$base = if ($env:SACI_DOWNLOAD_BASE) { $env:SACI_DOWNLOAD_BASE }
        elseif ($ver -eq "latest") { "https://github.com/$repo/releases/latest/download" }
        else { "https://github.com/$repo/releases/download/$ver" }
if (-not $env:SACI_REGISTRY) { $env:SACI_REGISTRY = $base }
if (-not (Get-Command curl.exe -ErrorAction SilentlyContinue)) { throw "curl.exe is required (included in Windows 10 version 1803 and later)" }
Write-Host "Installing SACI for $target into $home_"
New-Item -ItemType Directory -Force -Path "$home_\bin" | Out-Null
$zip = Join-Path $env:TEMP "saci-$PID.zip"
curl.exe -fsSL "$base/saci-$target.zip" -o $zip
if ($LASTEXITCODE -ne 0) { throw "download failed: $base/saci-$target.zip" }
Expand-Archive $zip -DestinationPath "$home_\bin" -Force
Remove-Item $zip
$path = [Environment]::GetEnvironmentVariable("Path", "User")
if ($path -notlike "*$home_\bin*") { [Environment]::SetEnvironmentVariable("Path", "$home_\bin;$path", "User") }
$env:Path = "$home_\bin;$env:Path"
if (-not $model) {
    # These releases predate the model catalog.
    if ($ver -in "v0.1.0", "v0.1.1") { $model = "saci-4b-base" }
    elseif ($ver -eq "v0.1.2") { $model = "saci-4b-rot64-qkv8" }
    else {
        $packages = & "$home_\bin\saci.exe" pull
        if ($LASTEXITCODE -ne 0) { throw "Could not read the model catalog. Set SACI_MODEL to choose a package." }
        $defaults = @(foreach ($row in $packages) {
            if ($row -cmatch '^([A-Za-z0-9][A-Za-z0-9._-]*)\s+.*\s\(default\)\s*$') { $Matches[1] }
        })
        if ($defaults.Count -ne 1) { throw "The release catalog must mark one default model. Set SACI_MODEL to choose a package." }
        $model = $defaults[0]
    }
}
Write-Host "Downloading the model $model (one time)"
& "$home_\bin\saci.exe" pull $model
if ($LASTEXITCODE -ne 0) { throw "model download failed" }
Write-Host "Done. Open a new terminal and run: saci"
