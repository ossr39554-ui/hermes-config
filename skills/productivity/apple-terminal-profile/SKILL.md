---
name: apple-terminal-profile
description: Configure custom color schemes for Apple Terminal on macOS. Documents why programmatic plist manipulation fails, and what actually works (manual UI or UI automation).
---

# Apple Terminal Profile Configuration

Configure custom color schemes for Apple Terminal (macOS) programmatically via plist manipulation.

## Environment
- macOS with Apple Terminal (`TERM_PROGRAM=Apple_Terminal`)
- Shell: zsh, TERM=xterm-256color

## The Problem
Apple Terminal stores profiles in `~/Library/Preferences/com.apple.Terminal.plist` under the `Window Settings` key. Colors are stored as NSKeyedArchiver binary blobs, which Python's standard `plistlib` cannot generate correctly.

## Approaches That DON'T Work

### biplist/plistlib to Terminal.plist — DOES NOT WORK
Despite being the intuitive solution, writing color dicts via biplist to `~/Library/Preferences/com.apple.Terminal.plist` fails silently. Terminal.app reads colors expecting NSKeyedArchiver binary blobs, but biplist's output is interpreted as plain data (strings or raw dicts), not as archived NSColor objects. When you check the plist after writing, colors appear as `{r, g, b, a}` strings instead of proper binary NSColor data.

### .terminal files — DOES NOT WORK
Exporting a `.terminal` file and double-clicking to import doesn't work either. Terminal.app doesn't recognize the biplist-generated color data in these files as valid NSColor archives.

### AppleScript Terminal dictionary — FRAGILE / NOT SUPPORTED
AppleScript scripts using Terminal's scripting dictionary fail with cryptic errors like `"Expected class name but found identifier" (-2741)` because Terminal.app's scripting interface doesn't expose profile creation/duplication. The `profile` class exists in the dictionary but operations like `duplicate` or `make new profile` are not implemented or accessible.

## Working Solutions

### Option 1: Manual UI (Fastest)
1. Open Terminal → **Terminal** menu → **Settings** (or `Cmd + ,`)
2. Click **Profiles** → **+** → **Duplicate Profile "Basic"**
3. Rename to desired name (double-click the name in the left list)
4. Set colors using the color picker for each ANSI color
5. Click **Default** to make it the default profile

### Option 2: UI Automation via System Events
If accessibility permissions are granted (System Settings → Privacy & Security → Accessibility), you can automate the UI:

```python
import subprocess, time

def run(scpt):
    return subprocess.run(['osascript', '-e', scpt], capture_output=True, text=True)

# Open Settings window
run('''tell application "Terminal" to activate''')
time.sleep(0.3)
run('''tell application "System Events"
    tell process "Terminal"
        click menu item "Settings…" of menu "Terminal" of menu bar 1
    end tell
end tell''')
time.sleep(1)
# Then use System Events to click through the UI...
```

### Option 3: Proper NSKeyedArchiver via PyObjC (Most Complex)
Requires PyObjC installed: `pip3 install pyobjc`. Then use `NSKeyedArchiver` and `NSColor` from Cocoa to generate proper binary NSColor data, then inject that binary data into the plist.

## Open New Terminal Window

```bash
open -a Terminal
```

## Key Learnings

1. **biplist → Terminal.plist does NOT work** for colors — Terminal.app stores NSColor as NSKeyedArchiver binary blobs, not as biplist dict structures
2. **.terminal files don't import properly** — the same NSKeyedArchiver format issue
3. **AppleScript for profile creation is broken** — Terminal.app's scripting dictionary doesn't implement profile duplication/modification
4. **Manual UI is the reliable path** — the Settings UI properly generates the NSKeyedArchiver data
5. **Workaround: Duplicate an existing profile** — you can write a partial profile to the plist with correct NSKeyedArchiver color data if you can source that data from an already-correct profile (copy from Grass or another existing profile and modify the binary RGB values)
