# T0: registers the trial's pipeline agent as a Windows service. Run once, by Mohammad, in an elevated PowerShell:
#   powershell -ExecutionPolicy Bypass -File F:\ZatProj\ClaudeCode\AgenticTeam\pilot\t0\register-agent.ps1
# The token is read from pilot.env into this process's environment only (the agent reads VSTS_AGENT_INPUT_*), never onto a command
# line, the screen or a log. The service runs as NETWORK SERVICE; the environments' folder is granted to it.
$ErrorActionPreference = 'Stop'
$me = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
if (-not $me.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
  throw 'Not elevated: open PowerShell with "Run as administrator" (or approve the UAC prompt) and run this again.' }
$pilot = Split-Path -Parent $PSScriptRoot
$agent = Join-Path $pilot 'agent\a1'
$envs  = Join-Path $pilot 'agent\envs'
if (-not (Test-Path (Join-Path $agent 'config.cmd'))) { throw "The agent is not unpacked in $agent" }
$vals = @{}
Get-Content (Join-Path $pilot '.secrets\pilot.env') | Where-Object { $_ -match '^\s*[^#].*=' } | ForEach-Object {
  $k, $v = $_ -split '=', 2; $vals[$k.Trim()] = $v.Trim() }
if (-not $vals['AZDO_PAT']) { throw 'No token in pilot.env' }
$env:VSTS_AGENT_INPUT_URL   = "https://dev.azure.com/$($vals['AZDO_ORG'])"
$env:VSTS_AGENT_INPUT_AUTH  = 'pat'
$env:VSTS_AGENT_INPUT_TOKEN = $vals['AZDO_PAT']
$env:VSTS_AGENT_INPUT_POOL  = 'TestTeamWork-pilot'
$env:VSTS_AGENT_INPUT_AGENT = "$env:COMPUTERNAME-pilot-a1"
$env:VSTS_AGENT_INPUT_WORK  = '_work'
New-Item -ItemType Directory -Force $envs | Out-Null
Push-Location $agent
try {
  if (Test-Path '.agent') {
    # A half-finished earlier run left the agent configured here: remove it (here and from the pool) before configuring again.
    & .\config.cmd remove --unattended
    if ($LASTEXITCODE -ne 0) { throw "config.cmd remove exited $LASTEXITCODE" }
  }
  & .\config.cmd --unattended --runAsService --replace
  if ($LASTEXITCODE -ne 0) { throw "config.cmd exited $LASTEXITCODE" }
} finally {
  Pop-Location
  Remove-Item Env:VSTS_AGENT_INPUT_TOKEN -ErrorAction SilentlyContinue
}
icacls $envs /grant 'NT AUTHORITY\NETWORK SERVICE:(OI)(CI)M' | Out-Null
Get-Service | Where-Object { $_.Name -like 'vstsagent*pilot*' } | Select-Object Name, Status
Write-Host 'Done: the agent service is registered; the environments folder is granted to it.'
