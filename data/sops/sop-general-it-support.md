# SOP: General IT Support Procedures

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
