# Full MCP handshake + tools/list probe against NVIDIA App MCP server
$ErrorActionPreference = 'Stop'
$base = 'http://127.0.0.1:13508/mcp'
$headers = @{ 'Accept' = 'application/json, text/event-stream'; 'Content-Type' = 'application/json' }

function Send-Mcp([string]$json, [hashtable]$extraHeaders) {
    $h = $headers.Clone()
    if ($extraHeaders) { foreach ($k in $extraHeaders.Keys) { $h[$k] = $extraHeaders[$k] } }
    $r = Invoke-WebRequest -Uri $base -Method Post -TimeoutSec 10 -Headers $h -Body $json -UseBasicParsing
    return $r
}

# 1) initialize
$initBody = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"dsh-probe","version":"1.0"}}}'
$r = Send-Mcp $initBody $null
Write-Host '=== initialize response headers ==='
$r.Headers.Keys | ForEach-Object { Write-Host ($_ + ': ' + $r.Headers[$_]) }
Write-Host '=== initialize body ==='
Write-Host $r.Content

$sessionId = $null
if ($r.Headers['Mcp-Session-Id']) { $sessionId = $r.Headers['Mcp-Session-Id'] }
Write-Host ('Session-Id: ' + $(if ($sessionId) { $sessionId } else { '(none)' }))

$sh = @{}
if ($sessionId) { $sh['Mcp-Session-Id'] = $sessionId }

# 2) initialized notification
try { Send-Mcp '{"jsonrpc":"2.0","method":"notifications/initialized"}' $sh | Out-Null } catch { Write-Host ('initialized notif: ' + $_.Exception.Message) }

# 3) tools/list
$tl = Send-Mcp '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' $sh
Write-Host '=== tools/list raw ==='
Write-Host $tl.Content