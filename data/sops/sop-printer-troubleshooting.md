# SOP: Printer Troubleshooting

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
