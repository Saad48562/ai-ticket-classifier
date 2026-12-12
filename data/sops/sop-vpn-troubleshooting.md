# SOP: VPN (Cisco AnyConnect) Troubleshooting

## Scope
Remote access VPN issues for Windows/macOS clients.

## Certificate Validation Failed
### AnyConnect Certificate Error
1. **Check system date/time** - Must be accurate (certificate validity)
2. **Clear AnyConnect cache**:
   - Windows: `%localappdata%\Cisco\Cisco AnyConnect Secure Mobility Client\` - delete contents
   - Mac: `~/Library/Caches/com.cisco.anyconnect.gui/`
3. **Reinstall AnyConnect** - Download latest from portal.vpn.company.com
4. **Verify trusted root CAs** - Certmgr.msc > Trusted Root Certification Authorities > Certificates > Look for company CA
5. **Check for conflicting certificates** - Personal certificates with same subject
6. **Try different VPN profile** - If multiple profiles configured

## VPN Connected But No Resource Access
### Split Tunnel Issues
1. **Verify split tunnel policy** - Admin: ASA/FTD > Group Policy > Split Tunneling > Network List
2. **Check routing table** - `route print` (Windows) / `netstat -rn` (Mac) - Verify routes for 10.0.0.0/8 point to VPN adapter
3. **Disable IPv6 on VPN adapter** - Known issue with some AnyConnect versions
4. **Test with specific IP** - `ping 10.0.5.50` (dev server) vs hostname
5. **Check DNS resolution** - `nslookup devserver.internal 10.0.0.10` (corporate DNS)
6. **Restart AnyConnect service** - Services.msc > Cisco AnyConnect Secure Mobility Agent > Restart

## Common Error Codes
- **Error 22**: Certificate validation failed
- **Error 23**: User authentication failed
- **Error 24**: VPN gateway unreachable
- **Error 27**: Split tunnel routing conflict
- **Error 429**: Too many connections (license limit)

## macOS Specific
1. **Allow System Extension** - System Settings > General > Login Items > Cisco AnyConnect
2. **Full Disk Access** - Required for newer macOS versions
3. **Keychain Access** - Delete old "AnyConnect" entries, let it recreate
