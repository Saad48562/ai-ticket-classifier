#!/usr/bin/env python
"""Generate synthetic IT support tickets and SOP markdown files for testing."""
import json
import random
from pathlib import Path

TICKETS = [
    {"subject": "Laptop screen flickering intermittently", "description": "My Dell Latitude 7420 screen started flickering about 2 hours ago. It happens randomly, sometimes every few minutes. External monitor works fine. Tried updating graphics driver but issue persists. Asset tag: LT-2024-0156", "category": "hardware", "priority": "high"},
    {"subject": "Keyboard keys not responding on desktop", "description": "Several keys (E, R, T, Y) on my mechanical keyboard are not registering presses. Cleaned with compressed air, no improvement. Need replacement keyboard. Asset: DT-2023-0089", "category": "hardware", "priority": "medium"},
    {"subject": "Monitor not detected after docking station update", "description": "After Windows update, my second monitor (connected via USB-C docking station) is not detected. Laptop screen works. Tried different cables and ports. Dell WD19 dock, dual 27\" monitors.", "category": "hardware", "priority": "high"},
    {"subject": "Outlook crashes when opening large attachments", "description": "Outlook 365 crashes consistently when trying to open PDF attachments larger than 10MB. Event viewer shows 'OLK' error. Repaired Office installation, cleared cache, issue persists.", "category": "software", "priority": "medium"},
    {"subject": "Adobe Acrobat Pro license activation failing", "description": "Trying to activate Adobe Acrobat Pro with enterprise license. Getting error 'License server unavailable'. Other apps activate fine. Need to complete client proposal by EOD.", "category": "software", "priority": "high"},
    {"subject": "Windows 11 update stuck at 87%", "description": "Feature update 23H2 has been stuck at 87% for 3 hours. Tried restarting, same issue. Disk space is 45GB free. Laptop is needed for tomorrow's presentation.", "category": "software", "priority": "critical"},
    {"subject": "WiFi keeps disconnecting on 5GHz band", "description": "Laptop disconnects from 5GHz WiFi every 10-15 minutes. 2.4GHz is stable. Updated WiFi driver, reset network settings. Other devices on 5GHz work fine. Intel AX210 card.", "category": "network", "priority": "high"},
    {"subject": "Cannot access internal SharePoint site", "description": "Getting 'This site can't be reached' for sharepoint.company.com. External sites work. VPN is connected. DNS flush didn't help. Colleagues can access it fine.", "category": "network", "priority": "medium"},
    {"subject": "Slow internet speed on wired connection", "description": "Getting 15 Mbps on gigabit ethernet port. Speed test on phone (WiFi) shows 850 Mbps. Tried different cable, different switch port. Started yesterday after power outage.", "category": "network", "priority": "medium"},
    {"subject": "Account locked out after password change", "description": "Changed password via self-service portal. Now getting 'account locked' on all systems (VPN, email, Windows login). Tried waiting 30 mins, still locked. Need access for deployment window.", "category": "access", "priority": "critical"},
    {"subject": "Need access to Finance shared drive", "description": "New hire in Finance department needs access to \\\\fileserver\\finance\\budgets. Manager approved. Ticket raised 2 days ago, no update. Onboarding blocked.", "category": "access", "priority": "high"},
    {"subject": "MFA not working after phone change", "description": "Got new phone, Microsoft Authenticator codes not working. Can't access 365 portal to reconfigure. Backup codes not saved. Need admin to reset MFA.", "category": "access", "priority": "high"},
    {"subject": "Not receiving external emails since morning", "description": "Stopped receiving emails from outside domains (Gmail, Outlook.com, client domains) around 9 AM. Internal emails work. Sent test from personal Gmail - not received. No bounce messages.", "category": "email", "priority": "critical"},
    {"subject": "Sent emails stuck in Outbox", "description": "Emails with attachments >5MB stay in Outbox. Small emails send fine. Outbox shows 'Sending...' but never completes. Tried recreate profile, same issue. Outlook 365 on Windows 11.", "category": "email", "priority": "high"},
    {"subject": "Phishing email received - reporting", "description": "Received suspicious email claiming to be from IT support asking for credentials. Sender: it-support@company-services.xyz. Link goes to fake login page. Reporting per policy. Deleted email.", "category": "email", "priority": "low"},
    {"subject": "Printer showing 'Paper Jam' but no paper stuck", "description": "HP LaserJet Pro M404dn shows paper jam error. Checked all trays, rear door, toner area - no paper visible. Power cycled, error returns immediately. High volume printing needed for month-end.", "category": "printer", "priority": "high"},
    {"subject": "Print jobs stuck in queue on network printer", "description": "Multiple users report jobs stuck in queue for printer PRN-3F-01. Restarting print spooler on server didn't help. Printer web interface shows 'Ready' but nothing prints.", "category": "printer", "priority": "medium"},
    {"subject": "Cisco AnyConnect fails to connect - certificate error", "description": "VPN connection fails with 'Certificate validation failed' error. Certificate expires in 2025. Works on colleague's laptop. Reinstalled AnyConnect, same issue. Need VPN for remote work tonight.", "category": "vpn", "priority": "critical"},
    {"subject": "VPN connected but no access to internal resources", "description": "AnyConnect shows connected, but can't RDP to dev server (10.0.5.50) or access intranet. Ping fails. Split tunneling enabled. Worked yesterday. No config changes on my end.", "category": "vpn", "priority": "high"},
    {"subject": "Odoo ERP - Purchase Order approval workflow broken", "description": "PO approval workflow stuck at 'Waiting for Manager Approval' even though manager clicked Approve. Button shows 'Approved' but status doesn't change. No error in logs. Blocking procurement.", "category": "application", "priority": "high"},
    {"subject": "Qoyod - VAT return report showing incorrect totals", "description": "Qoyod VAT return for Q4 shows wrong taxable amounts. Compared with manual ledger - discrepancy of ~15,000 SAR. Need to file by Thursday. Checked tax codes, seem correct.", "category": "application", "priority": "critical"},
    {"subject": "SharePoint document library sync failing", "description": "OneDrive sync client shows 'Processing changes' for 2 hours on 'Project Documents' library. 2,400 files, 12 GB. Tried pause/resume, reset sync. Other libraries sync fine.", "category": "application", "priority": "medium"},
    {"subject": "SQL Server reporting services timeout on large report", "description": "Monthly sales report (500k rows) times out after 30 seconds in SSRS. Runs fine in SSMS (8 seconds). Report server config has 30s timeout. Need to increase timeout or optimize query.", "category": "database", "priority": "medium"},
    {"subject": "PostgreSQL connection pool exhausted", "description": "Application throwing 'connection pool exhausted' errors. Max connections set to 100. Active sessions show 95 idle connections. Suspect connection leak in new microservice deployed yesterday.", "category": "database", "priority": "critical"},
    {"subject": "Suspicious login attempt from unknown location", "description": "Azure AD sign-in log shows successful login from Russia at 3 AM for my account. I was asleep in Jeddah. MFA was prompted. Changed password immediately. Need security review.", "category": "security", "priority": "critical"},
    {"subject": "Windows Defender detected threat on USB drive", "description": "Plugged in client's USB drive, Defender alerted 'Trojan:Win32/Wacatac.B!ml'. Quarantined. Need to scan system and advise client. Drive had project files needed for demo.", "category": "security", "priority": "high"},
    {"subject": "Request new laptop for new hire", "description": "New developer starting Monday. Need laptop with 32GB RAM, 1TB SSD, Windows 11 Pro. Standard dev image with Docker, VS Code, Git. Budget approved by IT manager.", "category": "other", "priority": "medium"},
    {"subject": "Headset microphone not working in Teams", "description": "Jabra Evolve2 65 mic not picking up audio in Teams calls. Works in Windows sound settings and Zoom. Teams device settings show correct mic selected. Updated Teams, same issue.", "category": "other", "priority": "low"},
]

SOPS = {
    "sop-hardware-troubleshooting.md": """# SOP: Hardware Troubleshooting Procedures

## Scope
Standard procedures for diagnosing and resolving common hardware issues on company-issued devices.

## Laptop Display Issues
### Symptoms: Screen flickering, no display, external monitor works
1. **Check cable connections** - Ensure display cable is seated properly (if accessible)
2. **Update graphics drivers** - Download latest from manufacturer website (Intel/AMD/NVIDIA)
3. **Test with external monitor** - Isolate laptop panel vs GPU issue
4. **Run hardware diagnostics** - Dell: F12 at boot > Diagnostics; HP: F2 > System Diagnostics
5. **Check for BIOS/firmware updates** - Especially for display-related fixes
6. **If external works but internal doesn't** - Likely panel or cable failure, arrange replacement

### Escalation
- If under warranty: Log vendor ticket (Dell/HP/Lenovo)
- If out of warranty: Procure replacement via IT procurement process

## Keyboard/Mouse Issues
### Symptoms: Keys not responding, erratic behavior
1. **Clean device** - Compressed air, isopropyl alcohol (70%) on cloth
2. **Test on another computer** - Isolate device vs port/driver issue
3. **Update/reinstall drivers** - Device Manager > Keyboards > Uninstall > Scan for hardware changes
4. **Check for physical damage** - Liquid spills, impact damage
5. **Replace if unresponsive after steps 1-4**

## Docking Station Issues
### Symptoms: Monitors not detected, peripherals not working
1. **Update dock firmware** - Critical for DisplayLink/Thunderbolt docks
2. **Update laptop BIOS and Thunderbolt/USB-C controller drivers**
3. **Try different cable/port** - Cable quality matters for high-res displays
4. **Check power delivery** - Dock must be powered for video output
5. **Reset dock** - Unplug power, hold power button 30s, reconnect

## Asset Tag Reference
Always record asset tag (format: LT-YYYY-NNNN or DT-YYYY-NNNN) in ticket for tracking.
""",

    "sop-software-troubleshooting.md": """# SOP: Software Troubleshooting Procedures

## Scope
Standard procedures for common software issues on Windows 10/11 and Microsoft 365 Apps.

## Office 365 Application Crashes
### Outlook Crashes on Large Attachments
1. **Run Online Repair** - Settings > Apps > Microsoft 365 > Modify > Online Repair
2. **Disable Add-ins** - File > Options > Add-ins > COM Add-ins > Uncheck all
3. **Create new Outlook profile** - Control Panel > Mail > Show Profiles > Add
4. **Check for corrupted OST file** - Delete OST (recreates on sync), location: %localappdata%\\Microsoft\\Outlook
5. **Update to latest Current Channel** - File > Office Account > Update Options > Update Now

### Adobe Activation Issues
1. **Verify internet connectivity** - Required for license validation
2. **Check Creative Cloud desktop app** - Sign out/in, check for updates
3. **Run Adobe Cleaner Tool** - Remove all Adobe licensing files
4. **Verify enterprise license assignment** - Admin Center > Users > Licenses
5. **Contact Adobe Enterprise Support** if license shows assigned but fails

## Windows Update Stuck
### Feature Update Hangs at Percentage
1. **Wait up to 4 hours** - Some phases appear stuck but are processing
2. **Restart once** - Ctrl+Alt+Del > Power > Restart (not Shutdown)
3. **Run Windows Update Troubleshooter** - Settings > System > Troubleshoot > Other troubleshooters
4. **Reset Windows Update components**:
   ```
   net stop wuauserv
   net stop bits
   ren %systemroot%\\SoftwareDistribution SoftwareDistribution.old
   ren %systemroot%\\System32\\catroot2 catroot2.old
   net start wuauserv
   net start bits
   ```
5. **Use Media Creation Tool** for in-place upgrade if persistent

## General Application Issues
1. **Repair/Reset via Settings** - Apps > Installed apps > App > Advanced options > Repair/Reset
2. **Check Event Viewer** - Windows Logs > Application > Error (source: Application Error)
3. **Verify disk space** - Minimum 10GB free for updates
4. **Run SFC/DISM**:
   ```
   sfc /scannow
   dism /online /cleanup-image /restorehealth
   ```
""",

    "sop-network-troubleshooting.md": """# SOP: Network Connectivity Troubleshooting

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
""",

    "sop-access-management.md": """# SOP: Access Management & Account Issues

## Scope
Procedures for account lockouts, permission requests, MFA issues, and access provisioning.

## Account Lockout Resolution
### User Reports Locked Account
1. **Verify identity** - Confirm user details (employee ID, department, manager)
2. **Check Azure AD Sign-in Logs** - Filter by user, look for "Failure" status with "Account locked" error
3. **Identify source** - Common: cached credentials on phone, old password in credential manager, scheduled tasks
4. **Unlock in Azure AD** - Azure Portal > Users > [User] > Authentication methods > Unlock
5. **Clear cached credentials** - User runs: `rundll32.exe keymgr.dll, KRShowKeyMgr` > Remove all entries
6. **Advise password change** - If suspicious activity detected

### Password Reset After Lockout
1. **Self-Service Password Reset (SSPR)** - Direct user to aka.ms/sspr
2. **Admin reset** - Azure Portal > Users > [User] > Reset password (temp password)
3. **Require MFA re-registration** - If compromise suspected

## Access Request Process
### Shared Drive / Application Access
1. **Verify requestor and approver** - Ticket must have manager approval
2. **Check existing groups** - Use naming convention: `GG-Dept-Function-AccessLevel` (e.g., GG-Finance-Budgets-RW)
3. **Add to appropriate group** - Azure AD > Groups > Members > Add
4. **Verify replication** - Wait 15-30 min for Azure AD Connect sync
5. **Test access** - User logs out/in, attempts access
6. **Document in ticket** - Group added, time, verified by

## MFA Issues
### New Phone / Lost Authenticator
1. **Verify identity** - Video call or in-person with ID badge
2. **Admin: Reset MFA** - Azure Portal > Users > [User] > Authentication methods > Require re-register MFA
3. **User: Re-register** - Sign in at myaccount.microsoft.com > Security info > Add method > Authenticator app
4. **Remove old methods** - Delete old phone/Authenticator entries
5. **Test** - Sign out/in, verify MFA prompt works

### MFA Not Prompting / Loop
1. **Check Conditional Access policies** - May exclude user/group/location
2. **Clear browser cache/cookies** - Or use incognito/private mode
3. **Try different browser** - Rule out extension interference
4. **Check "Stay signed in" prompt** - Select "No" for shared devices
""",

    "sop-email-troubleshooting.md": """# SOP: Email (Exchange Online / Outlook) Troubleshooting

## Scope
Procedures for mail flow issues, Outlook client problems, and security reporting.

## Not Receiving External Emails
### Diagnosis Steps
1. **Check Message Trace** - Exchange Admin Center > Mail flow > Message trace
   - Sender: external address, Recipient: user, Last 24 hours
   - Look for "Delivered", "Failed", "Pending" status
2. **Check Spam/Junk folders** - Including "Quarantine" in Security portal
3. **Verify accepted domains** - Exchange > Mail flow > Accepted domains
4. **Check MX records** - `nslookup -type=mx company.com` (should point to company-com.mail.protection.outlook.com)
5. **Check Transport Rules** - Rules that may redirect/block external mail
6. **Test with specific sender** - Have them send test, trace immediately

### Common Causes
- Sender on block list (tenant or user level)
- Transport rule redirecting to quarantine
- Mailbox full (check quota: 50GB default)
- Domain not verified in Microsoft 365

## Emails Stuck in Outbox
### Large Attachment Issues
1. **Check attachment size limit** - Default 35MB (can be up to 150MB via policy)
2. **Use OneDrive/SharePoint link** - Attach as cloud link instead
3. **Disable add-ins** - Especially antivirus/scanner integration
4. **Recreate Outlook profile** - Control Panel > Mail > Show Profiles > Add
5. **Check network** - Large uploads need stable connection
6. **Outlook Web App test** - Send same attachment via OWA to isolate client vs server

## Phishing Reporting
### User Reports Suspicious Email
1. **Do NOT click links** - Forward to phish@company.com
2. **Use "Report Message" add-in** - In Outlook: Home > Report Message > Phishing
3. **Delete email** - From Inbox and Deleted Items
4. **IT Security actions**:
   - Check Message Trace for other recipients
   - Submit to Microsoft for analysis (Security portal > Submissions)
   - Block sender/domain in Tenant Allow/Block List
   - Send awareness notification if widespread
5. **User guidance** - Verify sender address (not just display name), hover links, report urgency/threats
""",

    "sop-printer-troubleshooting.md": r"""# SOP: Printer Troubleshooting

## Scope
Network and local printer issues for HP, Canon, Brother enterprise devices.

## False Paper Jam Error
### Printer Shows Jam but No Paper Visible
1. **Power cycle fully** - Off, unplug 60 seconds, plug in, on
2. **Check ALL access points**:
   - Paper trays (pull completely out)
   - Rear duplexer/door
   - Toner cartridge area (remove toner)
   - Fuser area (CAUTION: HOT)
3. **Clean paper path sensors** - Compressed air on sensor flags (small plastic levers)
4. **Check for torn paper fragments** - Especially in fuser and duplexer
5. **Update printer firmware** - HP: Embedded Web Server > Tools > Firmware Update
6. **Reset to factory defaults** - Menu > Administration > Restore Factory Settings

## Print Jobs Stuck in Queue
### Multiple Users Affected (Print Server)
1. **Restart Print Spooler on server**:
   ```
   net stop spooler
   del %systemroot%\System32\spool\PRINTERS\* /Q
   net start spooler
   ```
2. **Check printer web interface** - Status, error logs, job queue
3. **Verify driver version** - All users should use same driver (HP Universal Print Driver recommended)
4. **Check disk space on print server** - Spool folder needs free space
5. **Restart printer** - Power cycle clears printer memory

### Single User Affected
1. **Clear local print queue** - Settings > Printers > Open queue > Cancel all
2. **Restart Print Spooler locally** (same commands as above)
3. **Remove and re-add printer** - Use IP address or print server name
4. **Update/reinstall driver** - Download latest from manufacturer

## Network Printer Not Responding
1. **Ping printer IP** - Verify network connectivity
2. **Access web interface (EWS)** - http://printer-ip/ - Check status, alerts
3. **Check VLAN/port** - Printer on correct VLAN, switch port not error-disabled
4. **Verify SNMP** - Monitoring tools need SNMP v2c/v3 for status
5. **Firmware update** - Often fixes connectivity bugs
""",

    "sop-vpn-troubleshooting.md": r"""# SOP: VPN (Cisco AnyConnect) Troubleshooting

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
""",

    "sop-erp-odoo-qoyod.md": """# SOP: ERP Systems (Odoo & Qoyod) Troubleshooting

## Scope
Common issues for Odoo (self-hosted) and Qoyod (SaaS) ERP platforms used in KSA operations.

## Odoo: Purchase Order Approval Workflow Stuck
### Symptoms: PO shows "Waiting for Approval" but manager clicked Approve
1. **Check workflow instance** - Debug mode > Technical > Workflows > Instances > Search PO reference
2. **Verify user permissions** - Manager must have "Purchase Manager" role or approval rights on PO
3. **Check record rules** - May filter POs by company/warehouse (multi-company setup)
4. **Review server logs** - `/var/log/odoo/odoo-server.log` for "workflow" or "access" errors
5. **Restart Odoo service** - `systemctl restart odoo` (clears stuck workers)
6. **Force transition via debug** - Debug > Execute Python:
   ```python
   po = env['purchase.order'].browse(PO_ID)
   po.button_approve(force=True)
   ```

### Common Causes
- Manager not in approval matrix for PO company/amount
- Concurrent modification (another user clicked same time)
- Custom module overriding standard workflow

## Qoyod: VAT Return Discrepancies
### Symptoms: VAT return totals don't match manual ledger
1. **Verify tax codes** - Settings > Taxes > Check each code rate (15% standard, 0% zero-rated, exempt)
2. **Check invoice dates** - VAT return uses invoice date, not payment date
3. **Review credit notes** - Must be linked to original invoice for correct adjustment
4. **Export detailed report** - Reports > VAT Return > "Detailed" > Export Excel
5. **Compare line by line** - Filter by tax code, check each invoice
6. **Common issues**:
   - Invoices marked "Draft" not included
   - Wrong tax code on product/service
   - Intra-GCC transactions need special handling (reverse charge)

## Odoo: Database Performance / Timeout
### Long-running Reports
1. **Check PostgreSQL logs** - `/var/log/postgresql/postgresql-14-main.log`
2. **Analyze slow queries** - `EXPLAIN ANALYZE` on report query
3. **Add indexes** - Common: `date_order`, `partner_id`, `state` on purchase.order
4. **Increase timeout** - Odoo config: `limit_time_real = 600` (10 min)
5. **Use read replica** - For heavy reporting, configure separate read-only DB

## Access Issues
### User Cannot See Records
1. **Check record rules** - Settings > Technical > Record Rules > Model: [model]
2. **Verify user groups** - User must be in correct access group
3. **Multi-company** - User's "Allowed Companies" must include record's company
4. **Archive status** - Archived records hidden by default (domain: `[('active', '=', True)]`)
""",

    "sop-database-troubleshooting.md": """# SOP: Database (SQL Server & PostgreSQL) Troubleshooting

## Scope
Performance, connectivity, and maintenance procedures for production databases.

## SQL Server: Report Timeout (SSRS)
### Report Times Out in SSRS But Runs Fast in SSMS
1. **Check SSRS execution log** - ReportServer database > ExecutionLog3 view
2. **Compare query plans** - SSMS vs SSRS may use different plans (parameter sniffing)
3. **OPTIMIZE FOR UNKNOWN** - Add to stored procedure:
   ```sql
   CREATE PROCEDURE usp_SalesReport @DateFrom DATE, @DateTo DATE
   WITH RECOMPILE
   AS SELECT ... OPTION (OPTIMIZE FOR UNKNOWN)
   ```
4. **Increase SSRS timeout** - Report Manager > Properties > Processing > Timeout (seconds)
5. **Use snapshot/rendering** - Pre-generate report on schedule

## PostgreSQL: Connection Pool Exhausted
### "Connection pool exhausted" / "Too many connections"
1. **Check active connections**:
   ```sql
   SELECT count(*), state, usename, application_name
   FROM pg_stat_activity
   GROUP BY state, usename, application_name
   ORDER BY count(*) DESC;
   ```
2. **Identify idle connections** - `state = 'idle'` and `state_change < now() - interval '10 minutes'`
3. **Kill idle connections**:
   ```sql
   SELECT pg_terminate_backend(pid)
   FROM pg_stat_activity
   WHERE state = 'idle' AND state_change < now() - interval '10 minutes'
   AND pid <> pg_backend_pid();
   ```
4. **Fix connection leak** - Application must use connection pooling (PgBouncer) and close connections
5. **Increase max_connections** - `postgresql.conf`: `max_connections = 200` (requires restart)
6. **Configure PgBouncer** - Transaction pooling mode, `pool_mode = transaction`

## General Maintenance
### Index Maintenance
```sql
-- SQL Server: Rebuild fragmented indexes (>30% fragmentation)
ALTER INDEX ALL ON [Schema].[Table] REBUILD;

-- PostgreSQL: Reindex (locks table, use CONCURRENTLY for production)
REINDEX INDEX CONCURRENTLY index_name;
```

### Statistics Update
```sql
-- SQL Server
UPDATE STATISTICS [Schema].[Table] WITH FULLSCAN;

-- PostgreSQL
ANALYZE VERBOSE [Schema].[Table];
```
""",

    "sop-security-incident.md": """# SOP: Security Incident Response

## Scope
Procedures for suspected compromise, malware, phishing, and unauthorized access.

## Suspicious Login / Impossible Travel
### Azure AD Sign-in from Unusual Location
1. **Immediate: Reset password** - Azure Portal > User > Reset password (generate temp)
2. **Revoke all refresh tokens** - Azure Portal > User > Authentication methods > Revoke sessions
3. **Require MFA re-registration** - "Require re-register MFA"
4. **Check sign-in logs** - Last 30 days for other anomalies
5. **Check for mailbox rules** - Attackers create forwarding rules: `Get-InboxRule -Mailbox user@company.com`
6. **Check for delegated permissions** - `Get-MailboxPermission`, `Get-RecipientPermission`
7. **Enable "Risky sign-ins" policy** - Conditional Access > Block access for high risk
8. **Notify user** - Confirm legitimate activity, advise personal account security

## Malware Detection on Endpoint
### Windows Defender / EDR Alert
1. **Isolate device** - Network quarantine (EDR) or disable switch port
2. **Collect artifacts** - Defender: "Collect investigation package", EDR: memory dump, process list
3. **Identify malware family** - Threat name, MITRE ATT&CK techniques
4. **Check lateral movement** - Other devices with same file hash, network connections
5. **Remediate** - Defender: "Start automated investigation", or manual: delete files, remove persistence
6. **Verify cleanup** - Full scan, check scheduled tasks, services, startup, registry Run keys
7. **User education** - Source: email, download, USB, drive-by

## USB Drive Malware
### Client/External USB Infected
1. **Do NOT open files** - Quarantine drive immediately
2. **Scan with multiple engines** - VirusTotal upload (if non-sensitive), or offline scanner
3. **Check for autorun.inf** - Common USB worm persistence
4. **Clean or destroy** - If company data: clean and verify. If unknown: destroy.
5. **Scan host system** - Full AV scan, check for lateral spread
6. **Report** - Security team logs incident, checks for campaign indicators

## Phishing Campaign Response
1. **Block sender/domain** - Tenant Allow/Block List > Domains
2. **Message trace** - Identify all recipients
3. **Submit to Microsoft** - Security portal > Submissions > Phish
4. **User notification** - "Phishing campaign detected, delete emails from X"
5. **Simulated phishing** - Consider follow-up training campaign
""",

    "sop-general-it-support.md": """# SOP: General IT Support Procedures

## Scope
Standard operating procedures for L1/L2 IT support ticket handling.

## Ticket Triage Process
### Initial Assessment (First 15 Minutes)
1. **Acknowledge ticket** - Reply to user: "Received, investigating"
2. **Gather information**:
   - What changed? (Updates, hardware, location, software)
   - When did it start?
   - Scope: Single user, department, company-wide?
   - Business impact: Critical deadline, revenue impact, blocked work?
3. **Check for known issues** - Status page, recent changes, similar tickets
4. **Categorize and prioritize**:
   - Critical: Business stopped, revenue impact, security breach
   - High: Single user blocked, deadline today
   - Medium: Workaround exists, non-urgent
   - Low: Enhancement, cosmetic, "when convenient"

## Standard Troubleshooting Flow
1. **Restart/Reconnect** - Device, application, network, VPN
2. **Check basics** - Power, cables, internet, updates, disk space
3. **Isolate** - Different device, different network, different user, incognito mode
4. **Check logs** - Event Viewer, application logs, cloud service health
5. **Apply known fix** - KB article, vendor workaround, previous resolution
6. **Escalate if needed** - L2/L3, vendor support, specialized team

## Documentation Requirements
Every ticket must have:
- **Root cause** - What actually caused the issue
- **Resolution steps** - What was done to fix it
- **Prevention** - How to avoid recurrence
- **Time spent** - For metrics and SLA tracking

## Knowledge Base Updates
- New solutions -> Create/Update SOP
- Recurring issues (>3/month) -> Proactive communication, automation
- User-facing guides -> Self-service portal articles

## Hardware Request Process
### New Laptop/Device Request
1. **Verify approval** - Manager + IT Manager approval in ticket
2. **Check inventory** - Available stock in Asset Management System
3. **Configure standard image** - MDT/Autopilot profile for role (Dev, Standard, Admin)
4. **Record asset tag** - Assign to user in AMS
5. **Handoff** - User signs receipt, initial setup assistance
6. **Follow-up** - 1-week check-in for issues
""",
}


def main():
    base_dir = Path(__file__).parent.parent
    tickets_dir = base_dir / "data" / "tickets"
    sops_dir = base_dir / "data" / "sops"

    tickets_dir.mkdir(parents=True, exist_ok=True)
    sops_dir.mkdir(parents=True, exist_ok=True)

    tickets_with_ids = []
    for i, ticket in enumerate(TICKETS, 1):
        ticket["id"] = f"TKT-{i:04d}"
        ticket["created_at"] = f"2024-11-{random.randint(1,28):02d}T{random.randint(8,18):02d}:{random.randint(0,59):02d}:00"
        tickets_with_ids.append(ticket)

    tickets_file = tickets_dir / "sample_tickets.json"
    tickets_file.write_text(json.dumps(tickets_with_ids, indent=2), encoding="utf-8")
    print(f"Generated {len(tickets_with_ids)} tickets -> {tickets_file}")

    for filename, content in SOPS.items():
        sop_file = sops_dir / filename
        sop_file.write_text(content, encoding="utf-8")
        print(f"Generated SOP -> {sop_file}")

    print(f"\nDone! Total: {len(TICKETS)} tickets, {len(SOPS)} SOPs")
    print(f"Tickets: {tickets_dir}")
    print(f"SOPs: {sops_dir}")


if __name__ == "__main__":
    main()