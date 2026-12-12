# SOP: Hardware Troubleshooting Procedures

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
