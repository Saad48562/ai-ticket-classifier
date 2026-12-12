# SOP: Access Management & Account Issues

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
