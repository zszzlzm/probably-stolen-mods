# Probe v2: initialize then immediately tools/list with session id
$base = 'http://127.0.0.1:13508/mcp'
$headers = @{ 'Accept' = 'application/json, text/event-stream'; 'Content-Type' = 'application/json' }

function Send-Mcp([string]$json, [string]$sessionId) {
    $h = $headers.Clone()
    if ($sessionId) { $h['Mcp-Session-Id'] = $sessionId }
    return Invoke-WebRequest -Uri $base -Method Post -TimeoutSec 10 -Headers $h -Body $json -UseBasicParsing
}

$initBody = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"dsh-probe","version":"1.0"}}}'
$r = Send-Mcp $initBody $null
$sid = $r.Headers['Mcp-Session-Id']
Write-Host ('Session-Id: ' + $sid)

# tools/list right away, same session
try {
    $tl = Send-Mcp '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' $sid
    Write-Host ('tools/list StatusCode: ' + $tl.StatusCode)
    Write-Host $tl.Content
} catch {
    Write-Host ('tools/list failed: ' + $_.Exception.Message)
    # retry without session header
    try {
        $tl2 = Send-Mcp '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' $null
        Write-Host '--- without session header ---'
        Write-Host $tl2.Content
    } catch {
        Write-Host ('retry failed: ' + $_.Exception.Message)
    }
}