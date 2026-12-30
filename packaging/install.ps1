# GraphMatrix PowerShell installer for Windows.
param(
  [string]$Repo = "hitaishi2222/GraphMatrix",
  [string]$Version = "latest"
)
$ErrorActionPreference = "Stop"
if ($Version -eq "latest") {
  $base = "https://github.com/$Repo/releases/latest/download"
} else {
  $tag = if ($Version.StartsWith("v")) { $Version } else { "v$Version" }
  $base = "https://github.com/$Repo/releases/download/$tag"
}
$setup = "GraphMatrix-windows-x64-setup.exe"
$tmp = Join-Path $env:TEMP ("GraphMatrix-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
  $dest = Join-Path $tmp $setup
  Write-Host "Downloading $base/$setup"
  Invoke-WebRequest -Uri "$base/$setup" -OutFile $dest
  Start-Process -FilePath $dest -Wait -ArgumentList "/VERYSILENT","/SUPPRESSMSGBOXES","/NORESTART"
  Write-Host "GraphMatrix installed."
} finally {
  Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
}
