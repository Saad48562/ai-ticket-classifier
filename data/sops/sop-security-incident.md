# SOP: Security Incident Response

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
