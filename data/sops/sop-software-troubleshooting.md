# SOP: Software Troubleshooting Procedures

## Scope
Standard procedures for common software issues on Windows 10/11 and Microsoft 365 Apps.

## Office 365 Application Crashes
### Outlook Crashes on Large Attachments
1. **Run Online Repair** - Settings > Apps > Microsoft 365 > Modify > Online Repair
2. **Disable Add-ins** - File > Options > Add-ins > COM Add-ins > Uncheck all
3. **Create new Outlook profile** - Control Panel > Mail > Show Profiles > Add
4. **Check for corrupted OST file** - Delete OST (recreates on sync), location: %localappdata%\Microsoft\Outlook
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
   ren %systemroot%\SoftwareDistribution SoftwareDistribution.old
   ren %systemroot%\System32\catroot2 catroot2.old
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
