# FloodSense 0.1.4

Unsigned, local Windows x64 development preview for the fixed D: project. No GitHub publication. See [How to use](HOW_TO_USE.md) and [validation](VALIDATION.md).

Run .\packaging\windows\build.ps1 from the prepared source root with an empty build destination. Verify dist/windows/SHA256SUMS.txt before use. The portable folder contains GeoRescueAI.exe and its private runtime. GeoRescueAI-Setup-x64.exe needs FloodSense-0.1.4.zip alongside it and verifies its embedded hash before extracting into installed/FloodSense-0.1.4. It creates no global shortcuts. Existing installations are preserved. This is a custom local extractor and launcher. Inno Setup and PyInstaller were not used.

Keep private data, logs, settings, prompts, retired packages and environments out of publication. Clean-machine tests, upgrade and removal, signing and licensing review are outstanding. No operational or redistribution approval.


