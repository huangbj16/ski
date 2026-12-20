<#
Run a step script inside Fusion through Fusion's local MCP server (http://127.0.0.1:27182/mcp).
PowerShell port of make4all/ski run.py, for this PC, which has no standalone Python.

  powershell -File tools\fusion_run.ps1 -Step steps\10_snap_variant.py [-Write] [-Doc vca_pod] [-Set key=value,...]

Read-only unless -Write: Fusion itself then refuses any change to the design.
The step is appended to prelude.py (next to this script, or the nearest one above it); a _common.py next to
the step goes in between. Outputs go to -Project, by default the folder above tools\.
-Doc TAG makes the step run in the open document tagged TAG (with -Write, a new document is made if none is).
Exit codes: 0 ran; 1 the script failed or a StepGuard rolled back; 2 bad arguments; 3 Fusion unreachable.
#>
param(
    [Parameter(Mandatory = $true)][string]$Step,
    [switch]$Write,
    [string]$Doc = '',
    [string[]]$Set = @(),
    [string]$Project = '',
    [int]$TimeoutSec = 900
)

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $Project) { $Project = Split-Path -Parent $here }
# prelude.py: next to this script, or the nearest one above it (the repo root's in make4all/ski)
$preludeDir = $here
while ($preludeDir -and -not (Test-Path (Join-Path $preludeDir 'prelude.py'))) { $preludeDir = Split-Path -Parent $preludeDir }
if (-not $preludeDir) { Write-Error 'No prelude.py next to or above tools/'; exit 2 }
$url = if ($env:FUSION_MCP_URL) { $env:FUSION_MCP_URL } else { 'http://127.0.0.1:27182/mcp' }

function PyStr([string]$s) {
    # Python string literal for a plain value (paths, tags)
    return "'" + ($s -replace '\\', '\\' -replace "'", "\'") + "'"
}

if (-not (Test-Path $Step)) { Write-Error "No step file $Step"; exit 2 }
$stepPath = (Resolve-Path $Step).Path
$prelude = [IO.File]::ReadAllText((Join-Path $preludeDir 'prelude.py'), [Text.Encoding]::UTF8)
$body = [IO.File]::ReadAllText($stepPath, [Text.Encoding]::UTF8)
$common = Join-Path (Split-Path -Parent $stepPath) '_common.py'
if ((Test-Path $common) -and ((Resolve-Path $common).Path -ne $stepPath)) {
    $body = [IO.File]::ReadAllText($common, [Text.Encoding]::UTF8) + "`n`n" + $body
}
$argPairs = @()
foreach ($kv in $Set) {
    $i = $kv.IndexOf('=')
    if ($i -lt 1) { Write-Error "Bad -Set $kv (want key=value)"; exit 2 }
    $argPairs += ((PyStr $kv.Substring(0, $i)) + ': ' + (PyStr $kv.Substring($i + 1)))
}
$argsPy = '{' + ($argPairs -join ', ') + '}'
$footer = @'


_step_run = run


def run(_context):
    try:
        return _step_run(_context)
    finally:
        _finish_once()
'@
$source = $prelude.Replace('__PROJECT_DIR__', (PyStr ($Project -replace '\\', '/'))).
    Replace('__ARGS__', $argsPy).
    Replace('__DOC__', (PyStr $Doc)).
    Replace('__WRITE__', $(if ($Write) { 'True' } else { 'False' })) + "`n`n" + $body + $footer

$script:session = $null
$script:nextId = 0

function Invoke-Mcp($payload, [int]$timeout = 60) {
    $json = $payload | ConvertTo-Json -Depth 20 -Compress
    $bytes = [Text.Encoding]::UTF8.GetBytes($json)
    $req = [Net.HttpWebRequest]::Create($url)
    $req.Method = 'POST'
    $req.ContentType = 'application/json'
    $req.Accept = 'application/json, text/event-stream'
    $req.Timeout = $timeout * 1000
    $req.ReadWriteTimeout = $timeout * 1000
    $req.Proxy = $null
    if ($script:session) { $req.Headers.Add('Mcp-Session-Id', $script:session) }
    $s = $req.GetRequestStream(); $s.Write($bytes, 0, $bytes.Length); $s.Close()
    $resp = $req.GetResponse()
    $sid = $resp.Headers['Mcp-Session-Id']
    if ($sid) { $script:session = $sid }
    $ctype = $resp.ContentType
    $reader = New-Object IO.StreamReader($resp.GetResponseStream(), [Text.Encoding]::UTF8)
    $text = $reader.ReadToEnd(); $reader.Close(); $resp.Close()
    if (-not $text.Trim()) { return $null }
    if ($ctype -like '*text/event-stream*') {
        $msgs = @()
        foreach ($line in ($text -split "`n")) {
            $l = $line.TrimEnd("`r")
            if ($l.StartsWith('data:') -and $l.Substring(5).Trim()) { $msgs += ($l.Substring(5).Trim() | ConvertFrom-Json) }
        }
        foreach ($m in $msgs) { if ($payload.id -and $m.id -eq $payload.id) { return $m } }
        if ($msgs.Count) { return $msgs[-1] } else { return $null }
    }
    return ($text | ConvertFrom-Json)
}

function Request-Mcp([string]$method, $params, [int]$timeout = 60) {
    $script:nextId++
    $msg = [ordered]@{ jsonrpc = '2.0'; id = $script:nextId; method = $method }
    if ($null -ne $params) { $msg.params = $params }
    $reply = Invoke-Mcp $msg $timeout
    if ($null -eq $reply) { throw "No reply to $method" }
    if ($reply.error) { throw ("$method failed: " + ($reply.error | ConvertTo-Json -Compress)) }
    return $reply.result
}

try {
    [void](Request-Mcp 'initialize' ([ordered]@{ protocolVersion = '2025-03-26'; capabilities = @{}; clientInfo = @{ name = 'fusion_run.ps1'; version = '1' } }))
    [void](Invoke-Mcp ([ordered]@{ jsonrpc = '2.0'; method = 'notifications/initialized' }))
    $tools = (Request-Mcp 'tools/list' $null).tools
    $toolName = $null
    foreach ($t in $tools) {
        $ft = $t.inputSchema.properties.featureType
        if ($ft -and ($ft.enum -contains 'script')) { $toolName = $t.name; break }
    }
    if (-not $toolName) { throw 'This Fusion MCP server offers no script-execution tool.' }
    $last = Join-Path $Project '_last_output.txt'
    if (Test-Path $last) { Remove-Item $last -Force }
    $result = Request-Mcp 'tools/call' ([ordered]@{ name = $toolName; arguments = [ordered]@{ featureType = 'script'; object = [ordered]@{ script = $source; readOnly = (-not $Write) } } }) $TimeoutSec
} catch [Net.WebException] {
    [Console]::Error.WriteLine("Cannot reach Fusion's MCP server at $url ($($_.Exception.Message)). Is Fusion open, and is 'Fusion MCP Server (runs locally on this device)' ticked under Preferences > General > API?")
    exit 3
} catch {
    [Console]::Error.WriteLine("The connection to Fusion failed: $($_.Exception.Message)")
    exit 3
}

$raw = (@($result.content) | Where-Object { $_.type -eq 'text' } | ForEach-Object { $_.text }) -join "`n"
$message = $raw; $err = ''
try {
    $reply = $raw | ConvertFrom-Json
    if ($reply -is [psobject] -and ($reply.PSObject.Properties.Name -contains 'success')) {
        $message = [string]$reply.message
        if ($reply.success -eq $false) { $err = if ($reply.error) { [string]$reply.error } else { 'Fusion reported that the script failed.' } }
    }
} catch {}
if (-not $message.Trim() -and (Test-Path $last)) { $message = [IO.File]::ReadAllText($last, [Text.Encoding]::UTF8) }
if ($message.Trim()) { Write-Output $message } elseif (-not $err) { Write-Output '(no output: check Fusion, the script may still have run)' }
if ($err) { [Console]::Error.WriteLine($err.Trim()); exit 1 }
if ($result.isError) { [Console]::Error.WriteLine('(Fusion reported an error)'); exit 1 }
if ($message -match '\] FAILED:') { [Console]::Error.WriteLine('(a StepGuard caught a failure and rolled the step back)'); exit 1 }
exit 0
