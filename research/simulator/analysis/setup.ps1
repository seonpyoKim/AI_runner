# Portable, per-user toolchain. No machine-wide environment changes.
$ErrorActionPreference = 'Stop'
$tools = Join-Path $env:LOCALAPPDATA 'AI_runner\tools'
New-Item -ItemType Directory -Force -Path $tools | Out-Null

function Install-ResearchArchive($name, $directory, $url, $sha256) {
    $archive = Join-Path $tools "$name.zip"
    if (!(Test-Path -LiteralPath $archive)) {
        curl.exe -fsSL --retry 2 -o "$archive.part" $url
        if ($LASTEXITCODE) { throw "Download failed for $name" }
        Move-Item -LiteralPath "$archive.part" -Destination $archive
    }
    if ((Get-FileHash -LiteralPath $archive).Hash -ne $sha256) {
        throw "Checksum mismatch for $archive"
    }
    if (!(Test-Path -LiteralPath (Join-Path $tools $directory))) {
        tar.exe -xf $archive -C $tools
        if ($LASTEXITCODE) { throw "Extraction failed for $name" }
    }
}

Install-ResearchArchive 'jdk' 'jdk-25.0.5.1+2' 'https://github.com/adoptium/temurin25-binaries/releases/download/jdk-25.0.5.1%2B2/OpenJDK25U-jdk_x64_windows_hotspot_25.0.5.1_2.zip' '849d380ab0a64d9098e7d3a2de28beb73841c3b255c8284f019ccd8748c5eb5b'
Install-ResearchArchive 'ghidra' 'ghidra_12.2_PUBLIC' 'https://github.com/NationalSecurityAgency/ghidra/releases/download/Ghidra_12.2_build/ghidra_12.2_PUBLIC_20261016.zip' '2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67'
npm.cmd install --prefix $tools --ignore-scripts --no-audit --no-fund --save-exact rea-agents@7.2.0
if ($LASTEXITCODE) { throw "REA installation failed" }
python "$PSScriptRoot\probe.py"
if ($LASTEXITCODE) { throw "REA fixture check failed" }
