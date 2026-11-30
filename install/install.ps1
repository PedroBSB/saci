# SACI installer for Windows (x64; CPU, or Vulkan GPU with $env:SACI_GPU="vulkan"). No admin rights.
#   irm https://raw.githubusercontent.com/PedroBSB/saci/main/install/install.ps1 | iex
$ErrorActionPreference = "Stop"
$repo = if ($env:SACI_REPO) { $env:SACI_REPO } else { "PedroBSB/saci" }
$ver = if ($env:SACI_VERSION) { $env:SACI_VERSION } else { "latest" }
$home_ = if ($env:SACI_HOME) { $env:SACI_HOME } else { "$env:USERPROFILE\.saci" }
$model = if ($env:SACI_MODEL) { $env:SACI_MODEL } else { "saci-4b-rot64-qkv8" }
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
Write-Host "Downloading the model $model (one time)"
& "$home_\bin\saci.exe" pull $model
if ($LASTEXITCODE -ne 0) { throw "model download failed" }
Write-Host "Done. Open a new terminal and run: saci"
