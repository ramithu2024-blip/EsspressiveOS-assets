# Official system resources

This directory is the immutable, versioned resource namespace for firmware-owned
recovery and timezone data. Community appearance themes stay in the repository
root and are not allowed to replace these resources.

`manifest.json` records SHA-256 and byte length for every resource file other
than the manifest itself. Verify those values before publishing or consuming a
resource. Update the version whenever a file changes.

`timezone-rules.json` publishes the supported IANA-name to POSIX-rule mapping
as an independent resource. This is currently the firmware's 34-zone supported
set, not the complete IANA tzdb/TZif history. POSIX rules handle the configured
modern/future transition rules; historical political changes that are not
expressible in POSIX syntax are outside this format. The firmware fallback
table remains available offline.

`error-screens/` contains official display-sized RGB565 big-endian recovery
screens. Existing root-level copies are kept for compatibility with current
theme/repository URLs. Firmware also retains its small built-in recovery
renderer and does not depend on a successful download to show recovery
instructions.

Regenerate `manifest.json` after changing any resource. Check the hash/size
entries using:

```sh
python tools/verify_system_resources.py
```
