# The factory's PC setup: one pass, run once per PC from the clone, safe to run again. It needs no Python.
#   powershell -ExecutionPolicy Bypass -File .factory\tools\dev-pc\setup.ps1          set up what is missing
#   powershell -ExecutionPolicy Bypass -File .factory\tools\dev-pc\setup.ps1 -Check   report only: changes nothing, asks nothing
# Each item is done by the script, or printed as the exact step for the developer and checked again on the next run.
# The list is dev-pc.manifest.json (tools, dotnetTools, npmGlobals, userSettings), the same file `factory doctor` reads; each of
# doctor's checks is named below («# doctor: <check>»), done here or doctor's alone. It never reads or prints the token.
[CmdletBinding()]
param([switch]$Check)

$ErrorActionPreference = 'Continue'
try { [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch { }
$OutputEncoding = New-Object System.Text.UTF8Encoding $false

$DevPc = $PSScriptRoot
$Kit = Split-Path -Parent (Split-Path -Parent $DevPc)          # <clone>\.factory
$Root = Split-Path -Parent $Kit                                # the clone
$Manifest = Get-Content -Raw -Encoding UTF8 (Join-Path $DevPc 'dev-pc.manifest.json') | ConvertFrom-Json
$script:n = 0
$script:open = 0

function Show-Item([string]$Mark, [string]$Name, [string]$Text) {
    $script:n++
    if ($Mark -eq [string][char]0x2717) { $script:open++ }
    Write-Output ("{0,3}. {1} [{2}] {3}" -f $script:n, $Mark, $Name, $Text)
}
$Ok = [string][char]0x2713       # done
$No = [string][char]0x2717       # still to do: the line says how
$Skip = '-'                      # not checked in check mode

function Ask([string]$Question) {
    if ($Check) { return $false }
    $a = Read-Host "$Question [y/N]"
    return ($a -match '^(y|yes)$')
}

function Update-SessionPath {
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
}

function Test-Tool([string]$Cmd) {
    if (-not (Get-Command $Cmd -ErrorAction SilentlyContinue)) { return $false }
    if ($Cmd -eq 'python') {
        # The Windows Store alias is a python.exe that prints nothing and exits 9009: only an answer counts.
        & python -c "import sys" *> $null
        return ($LASTEXITCODE -eq 0)
    }
    return $true
}

function Install-Winget([string]$Id, [string]$Version) {
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        Write-Output "     winget is missing: install «App Installer» from the Microsoft Store, then run this script again."
        return $false
    }
    $wingetArgs = @('install', '--exact', '--id', $Id)
    if ($Version) { $wingetArgs += @('--version', $Version) }
    Write-Output ("     winget install --exact --id {0}{1}" -f $Id, $(if ($Version) { " --version $Version" } else { '' }))
    & winget @wingetArgs
    Update-SessionPath
    return ($LASTEXITCODE -eq 0)
}

function Get-PinnedSdk {
    $files = @(Get-ChildItem -Path $Root -Filter global.json -File -ErrorAction SilentlyContinue)
    $files += @(Get-ChildItem -Path $Root -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -notmatch '^(\.|node_modules)' } |
        ForEach-Object { Get-ChildItem -Path $_.FullName -Filter global.json -File -ErrorAction SilentlyContinue })
    foreach ($f in $files) {
        try { $v = (Get-Content -Raw $f.FullName | ConvertFrom-Json).sdk.version; if ($v) { return $v } } catch { }
    }
    return $null
}

Write-Output ("The factory's PC setup for {0}{1}" -f $Root, $(if ($Check) { '  (check only: nothing is changed)' } else { '' }))
Write-Output ''

# ---- 1. Tools: dev-pc.manifest.json «tools», in its order. Required ones are installed; optional ones are asked.
# doctor: python
# doctor: git
# doctor: dotnet
# doctor: node
# doctor: pc tools
$pinned = Get-PinnedSdk
foreach ($t in $Manifest.tools) {
    $name = $t.cmd
    $have = Test-Tool $name
    if ($have -and $name -eq 'dotnet' -and $pinned) {
        $have = [bool]((& dotnet --list-sdks 2>$null) -match ("^" + [regex]::Escape($pinned) + " "))
    }
    $what = "{0} ({1})" -f $t.winget, $t.for
    if ($have) { Show-Item $Ok $name "already here: $what"; continue }
    if ($Check) { Show-Item $No $name ("missing: winget install --exact --id {0}" -f $t.winget); continue }
    $want = $t.required -or (Ask ("Install the optional {0}, for {1}?" -f $name, $t.for))
    if (-not $want) { Show-Item $Ok $name "optional, not wanted on this PC"; continue }
    $version = $null
    if ($name -eq 'dotnet') { $version = $pinned }
    if ((Install-Winget $t.winget $version) -and (Test-Tool $name)) { Show-Item $Ok $name "installed: $what" }
    else { Show-Item $No $name ("not installed: run «winget install --exact --id {0}», then this script again" -f $t.winget) }
}

# ---- 2. Claude Code: the native installer, then the developer's own sign-in.
# doctor: claude
if (-not (Test-Tool 'claude') -and -not $Check) {
    Write-Output "     Installing Claude Code with its native installer (https://claude.ai/install.ps1)"
    Invoke-RestMethod https://claude.ai/install.ps1 | Invoke-Expression
    Update-SessionPath
    $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}
if (-not (Test-Tool 'claude')) {
    Show-Item $No 'claude' "missing: run «irm https://claude.ai/install.ps1 | iex» in PowerShell, then this script again"
} else {
    $status = (& claude auth status 2>$null) -join "`n"
    if ($status -match '"loggedIn"\s*:\s*true') { Show-Item $Ok 'claude' 'installed and signed in' }
    else { Show-Item $No 'claude' 'installed, not signed in: open a new terminal, run «claude» once and sign in in the browser' }
}

# ---- 3. .NET tools and npm globals of the manifest.
$dotnetList = ''
if (Test-Tool 'dotnet') { $dotnetList = ((& dotnet tool list -g 2>$null) -join "`n").ToLower() }
foreach ($t in $Manifest.dotnetTools) {
    if ($dotnetList.Contains($t.id.ToLower())) { Show-Item $Ok $t.id "already here ($($t.for))"; continue }
    if ($Check -or -not (Test-Tool 'dotnet')) { Show-Item $No $t.id "missing: dotnet tool install -g $($t.id)"; continue }
    if (-not $t.required -and -not (Ask ("Install the optional {0}, for {1}?" -f $t.id, $t.for))) {
        Show-Item $Ok $t.id 'optional, not wanted on this PC'; continue
    }
    & dotnet tool install -g $t.id
    if ($LASTEXITCODE -eq 0) { Show-Item $Ok $t.id 'installed' } else { Show-Item $No $t.id "not installed: dotnet tool install -g $($t.id)" }
}
$npmList = ''
if (Test-Tool 'npm') { $npmList = ((& npm ls -g --depth=0 2>$null) -join "`n").ToLower() }
foreach ($t in $Manifest.npmGlobals) {
    if ($npmList.Contains($t.id.ToLower())) { Show-Item $Ok $t.id "already here ($($t.for))"; continue }
    if ($Check -or -not (Test-Tool 'npm')) { Show-Item $No $t.id "missing: npm install -g $($t.id)"; continue }
    if (-not $t.required -and -not (Ask ("Install the optional {0}, for {1}?" -f $t.id, $t.for))) {
        Show-Item $Ok $t.id 'optional, not wanted on this PC'; continue
    }
    & npm install -g $t.id
    if ($LASTEXITCODE -eq 0) { Show-Item $Ok $t.id 'installed' } else { Show-Item $No $t.id "not installed: npm install -g $($t.id)" }
}

# ---- 4. Git: long paths and the credential manager.
# doctor: git config
if (Test-Tool 'git') {
    if ((& git config --global --get core.longpaths) -ne 'true') {
        if ($Check) { Show-Item $No 'git long paths' 'off: git config --global core.longpaths true' }
        else { & git config --global core.longpaths true; Show-Item $Ok 'git long paths' 'turned on (core.longpaths true)' }
    } else { Show-Item $Ok 'git long paths' 'on' }
    $helper = & git config --get credential.helper
    if ($helper) { Show-Item $Ok 'git credential.helper' $helper }
    elseif ($Check) { Show-Item $No 'git credential.helper' 'none: git config --global credential.helper manager' }
    else { & git config --global credential.helper manager; Show-Item $Ok 'git credential.helper' 'set to manager (Git Credential Manager)' }
} else { Show-Item $No 'git config' 'Git is missing (item above)' }

# ---- 5. The work folder and the PC name: the clone lives at <work folder>\<pc>\<repository>.
# doctor: work folder
$pcDir = Split-Path -Parent $Root
$pcName = Split-Path -Leaf $pcDir
$workDefault = Split-Path -Parent $pcDir
$pcs = [Environment]::GetEnvironmentVariable('FACTORY_PCS', 'User')
if (-not $pcs -and -not $Check) {
    $answer = Read-Host "The work folder that holds <pc>\<repository> [$workDefault]"
    $pcs = $(if ($answer) { $answer } else { $workDefault })
    [Environment]::SetEnvironmentVariable('FACTORY_PCS', $pcs, 'User')
}
if (-not $pcs) { Show-Item $No 'FACTORY_PCS' "not set: the work folder, here $workDefault" }
elseif (-not (Test-Path $pcs)) { Show-Item $No 'FACTORY_PCS' "names a missing folder: $pcs" }
else { Show-Item $Ok 'FACTORY_PCS' $pcs }
if ($pcs -and ((Split-Path -Parent $pcDir) -ne $pcs.TrimEnd('\'))) {
    Show-Item $No 'pc name' "the clone is not at <work folder>\<pc>\<repository>: move it to $pcs\<pc>\$(Split-Path -Leaf $Root)"
} else { Show-Item $Ok 'pc name' "$pcName (give it as --pc $pcName)" }

# ---- 6. The factory command on PATH (the user's own PATH, read and written whole: never cut at 1024 characters).
$bin = Join-Path $Kit 'tools\bin'
$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
$parts = @($userPath -split ';' | Where-Object { $_ })
if ($parts -contains $bin) { Show-Item $Ok 'PATH' "has $bin" }
elseif ($Check) { Show-Item $No 'PATH' "lacks $bin" }
else {
    [Environment]::SetEnvironmentVariable('Path', (($parts + $bin) -join ';'), 'User')
    Show-Item $Ok 'PATH' "added $bin (a new terminal sees it)"
}

# ---- 7. The token file: made from a template and opened in Notepad; the developer types the token. Never read here.
# doctor: token file
$envFile = [Environment]::GetEnvironmentVariable('FACTORY_ENV', 'User')
if (-not $envFile) { $envFile = Join-Path $env:USERPROFILE '.factory\factory.env' }
if (-not (Test-Path $envFile) -and -not $Check) {
    $org = '<org>'; $project = '<project>'
    $url = & git -C $Root remote get-url origin 2>$null
    if ($url -match 'dev\.azure\.com/([^/]+)/([^/]+)/_git/') { $org = $Matches[1]; $project = [Uri]::UnescapeDataString($Matches[2]) }
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $envFile) | Out-Null
    $template = @(
        '# The factory''s token file. Never commit it, never paste the token anywhere else.',
        '# Make the token in Azure DevOps: User settings -> Personal access tokens, for this organisation, with two scopes:',
        '#   Work Items: Read & write;  Code: Read & write.  (The lead adds Process: Read, write, & manage, for factory setup.)',
        '# Paste it after AZDO_PAT= below, save, close Notepad.',
        "AZDO_ORG=$org",
        "AZDO_PROJECT=$project",
        'AZDO_PAT='
    )
    [IO.File]::WriteAllLines($envFile, $template, (New-Object System.Text.UTF8Encoding $false))
    Write-Output "     Notepad opens $envFile : paste your token after AZDO_PAT=, save and close it."
    Start-Process notepad -ArgumentList "`"$envFile`"" -Wait
}
if (-not $Check -and [Environment]::GetEnvironmentVariable('FACTORY_ENV', 'User') -ne $envFile -and (Test-Path $envFile)) {
    [Environment]::SetEnvironmentVariable('FACTORY_ENV', $envFile, 'User')
}
if (Test-Path $envFile) { Show-Item $Ok 'token file' "$envFile (factory doctor checks its keys; the token is never shown)" }
else { Show-Item $No 'token file' "missing: $envFile with AZDO_ORG, AZDO_PROJECT, AZDO_PAT (scopes: Work Items and Code, Read & write)" }

# ---- 8. The prompt guard's blocked words: until the list holds one word, every message is stopped. Words are never printed.
# doctor: blocked words
$words = Join-Path $Kit 'tools\guards\blocked-words.txt'
if (-not (Test-Path $words) -and -not $Check) {
    Copy-Item (Join-Path $Kit 'tools\guards\blocked-words.example.txt') $words
    Write-Output "     Notepad opens $words : add the project's words, one per line (ask the lead). Until it lists one word, Claude stops every message."
    Start-Process notepad -ArgumentList "`"$words`"" -Wait
}
$count = 0
if (Test-Path $words) {
    $count = @(Get-Content -Encoding UTF8 $words | ForEach-Object { $_.Trim() } | Where-Object { $_ -and -not $_.StartsWith('#') -and -not $_.StartsWith('!') }).Count
}
if ($count -gt 0) { Show-Item $Ok 'blocked words' "$count word(s) listed" }
else { Show-Item $No 'blocked words' "no word yet: copy blocked-words.example.txt to blocked-words.txt in .factory\tools\guards and add the project's words" }

# ---- 9. Sign-ins: Azure Repos (Git Credential Manager opens the browser once) and the second-family reviewer.
# doctor: azure — doctor also checks the token against the project
if ($Check) { Show-Item $Skip 'azure repos' 'sign-in not checked in check mode' }
elseif (Test-Tool 'git') {
    & git -C $Root ls-remote --heads origin *> $null
    if ($LASTEXITCODE -eq 0) { Show-Item $Ok 'azure repos' 'signed in: the clone reads origin' }
    else { Show-Item $No 'azure repos' "not signed in: run «git -C $Root fetch origin» and sign in in the browser" }
}
if (Test-Tool 'codex') {
    & codex login status *> $null
    if ($LASTEXITCODE -eq 0) { Show-Item $Ok 'codex' 'signed in' } else { Show-Item $No 'codex' 'not signed in: run «codex login»' }
}

# ---- 10. Claude Code's own settings that save tokens (manifest «userSettings»), in <home>\.claude\settings.json.
# doctor: settings
$userSettings = Join-Path $env:USERPROFILE '.claude\settings.json'
if (-not (Test-Path $userSettings)) {
    Show-Item $No 'claude settings' 'no <home>\.claude\settings.json yet: run «claude» once, then this script again'
} else {
    try {
        $s = Get-Content -Raw -Encoding UTF8 $userSettings | ConvertFrom-Json
        $wrong = @($Manifest.userSettings | Where-Object { "$($s.($_.key))" -ne "$($_.value)" })
        if ($wrong.Count -eq 0) { Show-Item $Ok 'claude settings' 'the token-saving keys are set' }
        elseif ($Check) { Show-Item $No 'claude settings' ("to set: " + (($wrong | ForEach-Object { "$($_.key)=$($_.value)" }) -join ', ')) }
        else {
            Copy-Item $userSettings "$userSettings.bak-factory" -Force
            foreach ($k in $wrong) { $s | Add-Member -NotePropertyName $k.key -NotePropertyValue $k.value -Force }
            [IO.File]::WriteAllText($userSettings, ($s | ConvertTo-Json -Depth 50), (New-Object System.Text.UTF8Encoding $false))
            Show-Item $Ok 'claude settings' ("set " + (($wrong | ForEach-Object { $_.key }) -join ', ') + " (the old file is settings.json.bak-factory)")
        }
    } catch { Show-Item $No 'claude settings' "<home>\.claude\settings.json is not valid JSON: fix it by hand" }
}

# ---- 11. The project restored in the clone, so the first task's verify does not fail on a cold PC (factory.json names both).
$config = $null
$configPath = Join-Path $Root 'factory.json'
if (Test-Path $configPath) { try { $config = Get-Content -Raw -Encoding UTF8 $configPath | ConvertFrom-Json } catch { } }
$solution = $null
if ($config -and $config.verify -and $config.verify.build) { $solution = @($config.verify.build | Where-Object { "$_" -match '\.slnx?$' })[0] }
if (-not $solution) { Show-Item $Skip 'dotnet restore' 'factory.json names no solution in verify.build' }
elseif ($Check) { Show-Item $Skip 'dotnet restore' "not run in check mode ($solution)" }
elseif (-not (Test-Tool 'dotnet')) { Show-Item $No 'dotnet restore' '.NET SDK is missing (item above)' }
else {
    Push-Location $Root; & dotnet restore $solution; $code = $LASTEXITCODE; Pop-Location
    if ($code -eq 0) { Show-Item $Ok 'dotnet restore' $solution } else { Show-Item $No 'dotnet restore' "failed: run «dotnet restore $solution» in $Root and read its error" }
}
$client = $null
if ($config -and $config.client -and $config.client.root) { $client = Join-Path $Root $config.client.root }
if (-not $client -or -not (Test-Path (Join-Path $client 'package-lock.json'))) { Show-Item $Skip 'npm ci' 'factory.json names no client with a package-lock.json' }
elseif ($Check) { Show-Item $Skip 'npm ci' "not run in check mode ($client)" }
elseif (-not (Test-Tool 'npm')) { Show-Item $No 'npm ci' 'Node is missing (item above)' }
else {
    Push-Location $client; & npm ci; $code = $LASTEXITCODE; Pop-Location
    if ($code -eq 0) { Show-Item $Ok 'npm ci' $client } else { Show-Item $No 'npm ci' "failed: run «npm ci» in $client and read its error" }
}

# doctor: guard — doctor's alone: it runs the hooks, which need Python
# doctor: branch policies — doctor's alone: the lead's Azure policies (FACTORY.md step 1)
# doctor: skills — doctor's alone: a personal copy of a kit skill
# doctor: plugins — doctor's alone: a language-server plugin that competes with project-lsp
# doctor: skill cost — doctor's alone: what the skills' descriptions cost
Write-Output ''
if ($script:open -eq 0) { Write-Output 'Nothing left to do here.' } else { Write-Output ("{0} item(s) left: each line above says how." -f $script:open) }
Write-Output 'Last: open a new terminal (it sees the new PATH and variables), then run: factory doctor   (no FAIL means the PC is ready)'
if ($Check -or $script:open -eq 0) { exit 0 } else { exit 1 }
