# Probe v3: call read-only MCP tools to prove end-to-end usability
$base = 'http://127.0.0.1:13508/mcp'
$headers = @{ 'Accept' = 'application/json, text/event-stream'; 'Content-Type' = 'application/json' }

function Send-Mcp([string]$json, [string]$sessionId) {
    $h = $headers.Clone()
    if ($sessionId) { $h['Mcp-Session-Id'] = $sessionId }
    return Invoke-WebRequest -Uri $base -Method Post -TimeoutSec 15 -Headers $h -Body $json -UseBasicParsing
}

$initBody = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"dsh-probe","version":"1.0"}}}'
$r = Send-Mcp $initBody $null
$sid = $r.Headers['Mcp-Session-Id']
Write-Host ('Session: ' + $sid)

function Call-Tool([int]$id, [string]$name, [string]$argsJson) {
    $body = '{"jsonrpc":"2.0","id":' + $id + ',"method":"tools/call","params":{"name":"' + $name + '","arguments":' + $argsJson + '}}'
    try {
        $resp = Send-Mcp $body $script:sid
        Write-Host ('=== ' + $name + ' (HTTP ' + $resp.StatusCode + ') ===')
        Write-Host $resp.Content
    } catch {
        Write-Host ('=== ' + $name + ' FAILED: ' + $_.Exception.Message)
    }
    Write-Host ''
}

Call-Tool 2 'nvapp_client_get_driver_status' '{}'
Call-Tool 3 'nvapp_overlay_get_current_game_info' '{}'
Call-Tool 4 'nvapp_overlay_get_status' '{}'
Call-Tool 5 'nvapp_client_get_applications' '{}'