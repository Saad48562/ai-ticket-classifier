# SOP: Email (Exchange Online / Outlook) Troubleshooting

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
