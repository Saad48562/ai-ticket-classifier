# SOP: Network Connectivity Troubleshooting

## Scope
Procedures for WiFi, wired, VPN, and internal resource access issues.

## WiFi Connectivity Issues
### Intermittent Disconnects (5GHz Band)
1. **Check signal strength** - Must be > -65 dBm for reliable 5GHz
2. **Update WiFi driver** - Manufacturer website (Intel, Realtek, Qualcomm)
3. **Disable power saving** - Device Manager > Network Adapter > Properties > Power Management > Uncheck "Allow computer to turn off this device"
4. **Change roaming aggressiveness** - Set to "Medium" or "Low" in driver properties
5. **Check for channel interference** - Use WiFi Analyzer, recommend channels 36, 40, 44, 48 (UNII-1)
6. **Test 2.4GHz stability** - If stable, may be 5GHz hardware limitation

### Cannot Access Internal Sites
1. **Verify VPN connection** - Check AnyConnect status, reconnect
2. **Flush DNS** - `ipconfig /flushdns`
3. **Check DNS settings** - Should use corporate DNS (10.0.0.10, 10.0.0.11)
4. **Test with IP directly** - Bypass DNS (e.g., `ping 10.0.5.50`)
5. **Check proxy settings** - Internet Options > Connections > LAN Settings
6. **Try different browser/incognito** - Rule out cache/extension issues

## Wired Connection Slow
1. **Verify link speed** - Settings > Network > Ethernet > Hardware properties > Link speed (should show 1.0 Gbps or 2.5 Gbps)
2. **Test with known good cable** - Cat5e minimum for 1Gbps, Cat6 for 2.5G+
3. **Check switch port** - Move to different port, check for errors on switch
4. **Disable Energy Efficient Ethernet** - Driver properties > Power Management
5. **Update NIC driver** - Motherboard or add-in card manufacturer

## Network Diagnostics Commands
```powershell
# Basic connectivity
Test-NetConnection -ComputerName sharepoint.company.com -Port 443
Test-NetConnection -ComputerName 10.0.5.50 -Port 3389

# DNS resolution
Resolve-DnsName sharepoint.company.com -Server 10.0.0.10

# Trace route
tracert sharepoint.company.com

# Flush and register DNS
ipconfig /flushdns
ipconfig /registerdns
```
