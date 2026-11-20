---
name: gregd
description: Extend, configure, or troubleshoot Greg's macOS background daemon, including display profiles and Downloads cleanup.
---

# Greg's daemon

Source lives in `~/.config/mise/scripts/gregd.m`; its build task and LaunchAgent
declaration live in `~/.config/mise/config.toml`. Edit these, not the generated
`~/.local/libexec/gregd` binary or `~/Library/LaunchAgents/dev.mise.gregd.plist`.

```sh
mise run bootstrap:gregd
mise bootstrap macos launchd-agents apply --yes
launchctl print "gui/$(id -u)/dev.mise.gregd"
tail -n 50 ~/Library/Logs/mise/gregd.log
```

The build task restarts a loaded agent when its source changes. launchd can delay
repeated restarts for 300 seconds; inspect its state before assuming a hang.

Display profiles live in `~/.config/mise/displays/*.json`, handled by
`scripts/displays.py`. Save the current arrangement with
`mise run displays:save NAME`; select with `displays:apply NAME` or cycle with
`displays:next`. Selection is remembered locally in
`~/.local/state/gregd/display-profiles.json`.

Automatic selection requires an exact display-set match. Notifications settle
for three seconds; ordinary manual layout changes are left alone. Keep AppKit's
application event loop: registering a Core Graphics callback alone is insufficient.
Verify real event delivery in the log; calling the callback directly cannot test it.

Downloads cleanup uses `NSBackgroundActivityScheduler`; its interval is a request,
not an exact execution time. Test cleanup against temporary fixtures, not the real
Downloads directory.
