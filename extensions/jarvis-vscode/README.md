# JARVIS selected-code companion
Open this folder in VS Code and launch Extension Development Host (F5, with a standard
extension-host launch configuration). In the JARVIS expansion panel, approve the bug-review
feature, then select code and invoke `JARVIS: Review Selected Code`. It asks before transmitting
the selection to the loopback API, uses the existing local session, and displays an untitled
review document. No workspace changes, telemetry, automatic scanning, or cloud requests.
Functional testing is deferred; extension packaging and reviewable diff application remain outstanding.
