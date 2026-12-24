# FloodSense 0.1.5 · local preview

| File in dist/windows | SHA-256 |
|---|---|
| GeoRescueAI/GeoRescueAI.exe | 7ED1D7994FD16FBFF3118F8D6D89AE6658721E371ACC32F059445E126AA23B41 |
| FloodSense-0.1.5.zip | 980CC24125CE8A86216BB1BFA99F49F487ACECA36E1CA24B186F734ECE79BFD5 |
| GeoRescueAI-Setup-x64.exe | 6143B9EBBF829A90949AC0B4BAB4DB4D1879F9B4114B942A314C885E95D34B22 |

Unsigned local build of 2026-12-25. On this computer setup filled an empty folder, refused an occupied one, and removing the program kept every run, review and setting. Going back to 0.1.3 and forward again worked. tests/lifecycle.py repeats these checks. A clean Windows account, signing and redistribution review are still open.

The build scripts run in the PowerShell included with Windows. The interface keeps its blue, orange and white colours with new roles: blue header, white page, navy side panel and orange actions. An open window now follows a live Windows light or dark change.

## Previous release notes

# FloodSense 0.1.4

Unsigned, local Windows x64 development preview for the fixed D: project. No GitHub publication. See [How to use](HOW_TO_USE.md) and [validation](VALIDATION.md).

Run .\packaging\windows\build.ps1 from the prepared source root with an empty build destination. Verify dist/windows/SHA256SUMS.txt before use. The portable folder contains GeoRescueAI.exe and its private runtime. GeoRescueAI-Setup-x64.exe needs FloodSense-0.1.4.zip alongside it and verifies its embedded hash before extracting into installed/FloodSense-0.1.4. It creates no global shortcuts. Existing installations are preserved. This is a custom local extractor and launcher. Inno Setup and PyInstaller were not used.

Keep private data, logs, settings, prompts, retired packages and environments out of publication. Clean-machine tests, upgrade and removal, signing and licensing review are outstanding. No operational or redistribution approval.


