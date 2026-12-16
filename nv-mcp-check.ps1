# Check whether the NVIDIA App MCP server is reachable on this machine
Write-Host '--- NVIDIA processes ---'
Get-Process | Where-Object { $_.Name -like '*NVIDIA*' -or $_.Name -like '*NvContainer*' } |
    Select-Object Name, Id | Format-Table -AutoSize

Write-Host '--- port 13508 listener ---'
$conns = Get-NetTCPConnection -LocalPort 13508 -State Listen -ErrorAction SilentlyContinue
if ($conns) {
    $conns | Select-Object LocalAddress, LocalPort, OwningProcess | Format-Table -AutoSize
} else {
    Write-Host 'No listener on 13508'
}

Write-Host '--- MCP initialize probe ---'
$body = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"dsh-probe","version":"1.0"}}}'
try {
    $r = Invoke-WebRequest -Uri 'http://127.0.0.1:13508/mcp' -Method Post -TimeoutSec 5 `
        -Headers @{ 'Accept' = 'application/json, text/event-stream'; 'Content-Type' = 'application/json' } `
        -Body $body -UseBasicParsing
    Write-Host ('StatusCode: ' + $r.StatusCode)
    Write-Host $r.Content
} catch {
    Write-Host ('Probe failed: ' + $_.Exception.Message)
}