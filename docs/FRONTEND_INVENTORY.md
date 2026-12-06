# Frontend inventory — static candidates (PARTIAL)

HTML parser scans root HTML and embedded JS markup. Dynamic/generated controls and event delegation may require browser enumeration; rows may overlap and are not unique live controls. Packaged binaries excluded. Group mapping is proposed by keyword, not final UI design.

| Source | Line | Tag | ID | View | Name | Type | Accessible label / placeholder | Text | Proposed group |
|---|---:|---|---|---|---|---|---|---|---|
| annotate.html | 5 | input | ink |  |  | color |  |  | COMMAND CORE |
| annotate.html | 5 | input | size |  |  | range |  |  | COMMAND CORE |
| annotate.html | 5 | button | clear |  |  |  |  | CLEAR DRAWING | COMMAND CORE |
| annotate.html | 5 | button | exit |  |  |  |  | EXIT OVERLAY × | COMMAND CORE |
| complete-view.html | 1 | section | view-complete | complete |  |  |  |  | COMMAND CORE |
| complete-view.html | 7 | button |  |  |  |  |  | ◉ CHECK ACTUAL READINESS | SYSTEM & GUARDIAN |
| complete-view.html | 7 | button |  |  |  |  |  | EXPLORE FEATURE ATLAS ↗ | COMMAND CORE |
| complete-view.html | 25 | button |  |  |  |  |  | RUN READ-ONLY HEALTH CHECK | SYSTEM & GUARDIAN |
| complete-view.html | 25 | button |  |  |  |  |  | OPEN V16 COCKPIT | COMMAND CORE |
| complete-view.html | 31 | input | completePassphrase |  |  | password | Enter local passphrase |  | COMMAND CORE |
| complete-view.html | 32 | button |  |  |  |  |  | FIRST-TIME ENROLL | COMMAND CORE |
| complete-view.html | 32 | button |  |  |  |  |  | UNLOCK 10 MIN | COMMAND CORE |
| complete-view.html | 32 | button |  |  |  |  |  | LOCK NOW | COMMAND CORE |
| complete-view.html | 39 | select | completeTheme |  |  |  |  | Cyan NebulaViolet QuantumAmber ReactorIce White | COMMAND CORE |
| complete-view.html | 40 | select | completeLayout |  |  |  |  | Mission BridgeFocusOperations | MISSIONS |
| complete-view.html | 41 | select | completeMotion |  |  |  |  | CinematicReduced motion | COMMAND CORE |
| complete-view.html | 43 | button |  |  |  |  |  | SAVE SETTINGS | SYSTEM & GUARDIAN |
| complete-view.html | 43 | button |  |  |  |  |  | OLDER SETTINGS ↗ | SYSTEM & GUARDIAN |
| complete-view.html | 50 | select | completeStepKind |  |  |  |  | Write reviewed textCreate folderCopy workspace fileVerify file hashRead excerpt | WORKSPACE & KNOWLEDGE |
| complete-view.html | 51 | input | completeStepPath |  |  |  | demo/notes.md |  | COMMAND CORE |
| complete-view.html | 52 | input | completeStepSource |  |  |  | demo/source.md |  | COMMAND CORE |
| complete-view.html | 54 | textarea | completeStepContent |  |  |  | # Example\nOnly approved text files will be changed. |  | COMMAND CORE |
| complete-view.html | 55 | button |  |  |  |  |  | + ADD STEP | COMMAND CORE |
| complete-view.html | 55 | button |  |  |  |  |  | PREVIEW + HASH | COMMAND CORE |
| complete-view.html | 55 | button | completeExecute |  |  |  |  | APPROVE & EXECUTE | COMMAND CORE |
| complete-view.html | 55 | button | completeRollback |  |  |  |  | VERIFY & ROLLBACK | COMMAND CORE |
| complete-view.html | 62 | input | completeMemoryQuery |  |  |  | Search saved knowledge... |  | AI BRAIN |
| complete-view.html | 62 | button |  |  |  |  |  | SEARCH | WORKSPACE & KNOWLEDGE |
| complete-view.html | 68 | input | completeSyncPass |  |  | password | 14+ characters |  | COMMUNICATIONS |
| complete-view.html | 69 | input | completeSyncPath |  |  |  | Absolute path inside data/exports or JARVIS_WORKSPACE |  | COMMUNICATIONS |
| complete-view.html | 70 | button |  |  |  |  |  | ENCRYPT EXPORT | COMMAND CORE |
| complete-view.html | 70 | button |  |  |  |  |  | REVIEW IMPORT | COMMAND CORE |
| complete-view.html | 70 | button | completeSyncImport |  |  |  |  | APPROVE IMPORT | COMMUNICATIONS |
| complete-view.html | 76 | input | completeUpdateManifest |  |  |  | updates/release.json |  | SYSTEM & GUARDIAN |
| complete-view.html | 77 | input | completeUpdateArchive |  |  |  | updates/release.zip |  | SYSTEM & GUARDIAN |
| complete-view.html | 78 | input | completeUpdateKey |  |  |  | updates/trusted.pub |  | SYSTEM & GUARDIAN |
| complete-view.html | 79 | button |  |  |  |  |  | VERIFY SIGNATURE + HASH | COMMAND CORE |
| complete-view.html | 85 | input | completeNoteTitle |  |  |  | Mission finished |  | COMMAND CORE |
| complete-view.html | 86 | textarea | completeNoteMessage |  |  |  | Your message... |  | COMMUNICATIONS |
| complete-view.html | 87 | button |  |  |  |  |  | SAVE NOTIFICATION | COMMUNICATIONS |
| complete-view.html | 87 | button |  |  |  |  |  | VIEW INBOX | COMMAND CORE |
| complete-view.html | 87 | button |  |  |  |  |  | ACTIVITY HISTORY | COMMAND CORE |
| complete-view.html | 93 | button |  |  |  |  |  | ◇ AI CONVERSATION ↗ | COMMAND CORE |
| complete-view.html | 93 | button |  |  |  |  |  | ⇄ DEVICES & VOICE ↗ | VISION & DEVICES |
| complete-view.html | 94 | button |  |  |  |  |  | ✧ AGENT BLUEPRINTS ↗ | MISSIONS |
| complete-view.html | 94 | button |  |  |  |  |  | ⌘ CODE & DOCUMENTS ↗ | WORKSPACE & KNOWLEDGE |
| complete-view.html | 95 | button |  |  |  |  |  | ◎ SCREEN AWARENESS ↗ | COMMAND CORE |
| complete-view.html | 95 | button |  |  |  |  |  | ⬡ PRIVACY & RECOVERY ↗ | SYSTEM & GUARDIAN |
| complete-view.html | 96 | button |  |  |  |  |  | ✦ MULTIMEDIA STUDIO ↗ | COMMAND CORE |
| complete-view.html | 96 | button |  |  |  |  |  | ▦ FULL FEATURE ATLAS ↗ | COMMAND CORE |
| index.html | 32 | a |  | dashboard |  |  | JARVIS dashboard | J.A.R.V.I.S.INFINITY INTELLIGENCE OS | COMMAND CORE |
| index.html | 38 | button |  | dashboard |  |  |  | ◈Command center01 | COMMAND CORE |
| index.html | 39 | button |  | v19 |  |  |  | ⬡TEST-READY INTEGRATIONS19 | COMMAND CORE |
| index.html | 40 | button |  | pro |  |  |  | ✦PRO OPERATIONS BRIDGE18 | COMMAND CORE |
| index.html | 41 | button |  | complete |  |  |  | ✺COMPLETE COMMAND CORE17 | COMMAND CORE |
| index.html | 42 | button |  | stable |  |  |  | ✧STABLE COMMAND COCKPIT16 | COMMAND CORE |
| index.html | 43 | button |  | completion |  |  |  | ◉INTEGRATION COMPLETIONNEW | COMMAND CORE |
| index.html | 44 | button |  | showcase |  |  |  | ✳ALL FEATURES • FACULTY DEMO★ | COMMAND CORE |
| index.html | 45 | button |  | infinity-core |  |  |  | ✺INFINITY CORE51 | COMMAND CORE |
| index.html | 46 | button |  | infinity-missions |  |  |  | ◈Mission Intelligence52 | MISSIONS |
| index.html | 47 | button |  | infinity-workspace |  |  |  | ⌘Workspace Superpowers53 | WORKSPACE & KNOWLEDGE |
| index.html | 48 | button |  | infinity-devices |  |  |  | ✧Connected Universe54 | VISION & DEVICES |
| index.html | 49 | button |  | infinity-guardian |  |  |  | ⬡Guardian Protocol55 | SYSTEM & GUARDIAN |
| index.html | 50 | button |  | nebula |  |  |  | ✧NEBULA Command46 | COMMAND CORE |
| index.html | 51 | button |  | nebula-missions |  |  |  | ⬡Mission Engine47 | MISSIONS |
| index.html | 52 | button |  | nebula-tools |  |  |  | ⌘Real-World Controls48 | COMMAND CORE |
| index.html | 53 | button |  | nebula-connect |  |  |  | ◈NEBULA Connected49 | COMMAND CORE |
| index.html | 54 | button |  | nebula-guard |  |  |  | ⬖Production Readiness50 | SYSTEM & GUARDIAN |
| index.html | 55 | button |  | horizon |  |  |  | ✦HORIZON Command41 | COMMAND CORE |
| index.html | 56 | button |  | horizon-studio |  |  |  | ◈Creative Studio42 | COMMAND CORE |
| index.html | 57 | button |  | horizon-devices |  |  |  | ⌘Connected Devices43 | VISION & DEVICES |
| index.html | 58 | button |  | horizon-archive |  |  |  | ◷Memory Time Machine44 | AI BRAIN |
| index.html | 59 | button |  | horizon-lab |  |  |  | ✧Evaluation Lab45 | ANALYTICS |
| index.html | 60 | button |  | eclipse |  |  |  | ✹ECLIPSE Command36 | COMMAND CORE |
| index.html | 61 | button |  | eclipse-missions |  |  |  | ◉Mission Intelligence37 | MISSIONS |
| index.html | 62 | button |  | eclipse-desktop |  |  |  | ⌘Desktop Intelligence38 | COMMAND CORE |
| index.html | 63 | button |  | eclipse-theater |  |  |  | ◷Replay Theater39 | COMMAND CORE |
| index.html | 64 | button |  | eclipse-guardian |  |  |  | ⬟ECLIPSE Guardian40 | SYSTEM & GUARDIAN |
| index.html | 65 | button |  | apex |  |  |  | ✦APEX Command31 | COMMAND CORE |
| index.html | 66 | button |  | apex-missions |  |  |  | ◇Mission Autopilot32 | MISSIONS |
| index.html | 67 | button |  | apex-engineering |  |  |  | ⌬Engineering Oracle33 | COMMAND CORE |
| index.html | 68 | button |  | apex-vision |  |  |  | ◉Vision 36034 | VISION & DEVICES |
| index.html | 69 | button |  | apex-guardian |  |  |  | ⬟Reality Guardian35 | SYSTEM & GUARDIAN |
| index.html | 70 | button |  | titan |  |  |  | ✺TITAN Command26 | COMMAND CORE |
| index.html | 71 | button |  | titan-mind |  |  |  | ◈Titan Intelligence27 | COMMAND CORE |
| index.html | 72 | button |  | titan-engineering |  |  |  | ⌬Titan Developer28 | COMMAND CORE |
| index.html | 73 | button |  | titan-devices |  |  |  | ⬡Titan Devices29 | VISION & DEVICES |
| index.html | 74 | button |  | titan-guardian |  |  |  | ⬟Titan Guardian30 | SYSTEM & GUARDIAN |
| index.html | 75 | button |  | prime |  |  |  | ✺OMEGA PRIME22 | COMMAND CORE |
| index.html | 76 | button |  | prime-brain |  |  |  | ♧Mission Intelligence23 | MISSIONS |
| index.html | 77 | button |  | prime-engineering |  |  |  | ⌁Developer Laboratory24 | COMMAND CORE |
| index.html | 78 | button |  | prime-guardian |  |  |  | ⬟Prime Guardian25 | SYSTEM & GUARDIAN |
| index.html | 79 | button |  | cosmos |  |  |  | ✳COSMOS Bridge18 | COMMAND CORE |
| index.html | 80 | button |  | cosmos-workshop |  |  |  | ⚙COSMOS Workshop19 | COMMAND CORE |
| index.html | 81 | button |  | cosmos-agents |  |  |  | ⬡Agent Constellation20 | AI BRAIN |
| index.html | 82 | button |  | cosmos-trust |  |  |  | ⬖Trust Center21 | COMMAND CORE |
| index.html | 83 | button |  | chat |  |  |  | ▤AI conversation02 | AI BRAIN |
| index.html | 84 | button |  | automation |  |  |  | ⌘Automations03 | COMMAND CORE |
| index.html | 85 | button |  | memory |  |  |  | ◫Memory vault04 | SYSTEM & GUARDIAN |
| index.html | 86 | button |  | intelligence |  |  |  | ◇Knowledge lab05 | WORKSPACE & KNOWLEDGE |
| index.html | 87 | button |  | productivity |  |  |  | ◷Mission control06 | MISSIONS |
| index.html | 88 | button |  | vision |  |  |  | ◉Vision studio07 | VISION & DEVICES |
| index.html | 89 | button |  | connect |  |  |  | ⌁Connected world08 | COMMAND CORE |
| index.html | 90 | button |  | omega |  |  |  | ✧Omega lab09 | COMMAND CORE |
| index.html | 91 | button |  | infinity |  |  |  | ⬡Infinity studio10 | COMMAND CORE |
| index.html | 92 | button |  | security |  |  |  | ⬖Neural vault11 | SYSTEM & GUARDIAN |
| index.html | 93 | button |  | singularity |  |  |  | ☄Singularity core12 | COMMAND CORE |
| index.html | 94 | button |  | forge |  |  |  | ⚒Project forge13 | WORKSPACE & KNOWLEDGE |
| index.html | 95 | button |  | aegis |  |  |  | ⬡Aegis command14 | COMMAND CORE |
| index.html | 96 | button |  | quantum |  |  |  | ✺Quantum Nexus15 | COMMAND CORE |
| index.html | 97 | button |  | quantum-lab |  |  |  | ⌬Quantum Lab16 | COMMAND CORE |
| index.html | 98 | button |  | quantum-guard |  |  |  | ◈Quantum Guard17 | SYSTEM & GUARDIAN |
| index.html | 103 | button |  | settings |  |  |  | ⚙Preferences | SYSTEM & GUARDIAN |
| index.html | 118 | button | omegaFocus |  |  |  |  | ◈ FOCUS | COMMAND CORE |
| index.html | 119 | button | omegaCinema |  |  |  |  | ✧ CINEMA | COMMAND CORE |
| index.html | 120 | button | infinityOverlay |  |  |  |  | ⬡ FLOATING HUD | COMMAND CORE |
| index.html | 122 | button | openPalette |  |  |  | Open command palette | ⌕ | COMMAND CORE |
| index.html | 127 | section | view-v19 | v19 |  |  |  |  | COMMAND CORE |
| index.html | 132 | button |  |  |  |  |  | RUN READINESS CHECK | SYSTEM & GUARDIAN |
| index.html | 132 | button |  |  |  |  |  | VIEW DEVICE TEST RESULT | VISION & DEVICES |
| index.html | 132 | button |  |  |  |  |  | PRO SECURITY ↗ | SYSTEM & GUARDIAN |
| index.html | 139 | input | v19Pass |  |  | password | Existing PRO passphrase |  | COMMAND CORE |
| index.html | 139 | button |  |  |  |  |  | UNLOCK | COMMAND CORE |
| index.html | 139 | button |  |  |  |  |  | WINDOWS HELLO | COMMAND CORE |
| index.html | 139 | button |  |  |  |  |  | LOCK | COMMAND CORE |
| index.html | 140 | textarea | v19Workflow |  |  |  |  | [{"action":"open_app","app":"notepad"}] | MISSIONS |
| index.html | 140 | button |  |  |  |  |  | REVIEW STEPS | COMMAND CORE |
| index.html | 140 | button |  |  |  |  |  | RUN APPROVED PLAN | MISSIONS |
| index.html | 140 | button |  |  |  |  |  | CANCEL AFTER STEP | COMMAND CORE |
| index.html | 141 | button |  |  |  |  |  | LAST HARDWARE REPORT | ANALYTICS |
| index.html | 141 | button |  |  |  |  |  | OPEN VISION | VISION & DEVICES |
| index.html | 141 | button |  |  |  |  |  | OPEN VOICE CHAT | AI BRAIN |
| index.html | 142 | button |  |  |  |  |  | ENCRYPTED BACKUP TOOLS | SYSTEM & GUARDIAN |
| index.html | 142 | button |  |  |  |  |  | PAIRING READINESS ↗ | SYSTEM & GUARDIAN |
| index.html | 143 | input | v19Manifest |  |  |  | releases/v19.json |  | COMMAND CORE |
| index.html | 143 | input | v19Archive |  |  |  | releases/jarvis-update.zip |  | COMMAND CORE |
| index.html | 143 | input | v19Key |  |  |  | releases/release.pub |  | COMMAND CORE |
| index.html | 143 | button |  |  |  |  |  | VERIFY AND STAGE UPDATE | SYSTEM & GUARDIAN |
| index.html | 144 | button |  |  |  |  |  | SETUP & RECOVERY | COMMAND CORE |
| index.html | 148 | button |  |  |  |  |  | CHECK SOFTWARE READINESS | SYSTEM & GUARDIAN |
| index.html | 148 | button |  |  |  |  |  | CHECK ON-DEVICE RESULTS | VISION & DEVICES |
| index.html | 153 | div | view-dashboard | dashboard |  |  |  |  | COMMAND CORE |
| index.html | 162 | button |  |  |  |  |  | ENTER OMEGA LAB ↗ | COMMAND CORE |
| index.html | 170 | button |  |  |  |  |  | ✦Ask JARVISExplore capabilities↗ | COMMAND CORE |
| index.html | 171 | button |  |  |  |  |  | ⌘AutomateLaunch system actions↗ | COMMAND CORE |
| index.html | 172 | button |  |  |  |  |  | ▤Memory vaultRecall saved context↗ | SYSTEM & GUARDIAN |
| index.html | 173 | button |  |  |  |  |  | ◷Daily briefingPlan your day↗ | MISSIONS |
| index.html | 193 | button |  |  |  | button |  | ◉ REACTOR | COMMAND CORE |
| index.html | 193 | button |  |  |  | button |  | ◈ AVATAR | COMMAND CORE |
| index.html | 193 | button |  |  |  | button |  | ◎ WORLD | COMMAND CORE |
| index.html | 193 | button | mic |  |  |  |  | 🎙ACTIVATE VOICE MODE↗ | COMMAND CORE |
| index.html | 210 | button |  |  |  |  |  | OPEN CONVERSATION ↗ | COMMAND CORE |
| index.html | 214 | input | quickPrompt |  |  |  | Enter a quick command |  | AI BRAIN |
| index.html | 214 | button | quickSend |  |  |  | Send quick command | EXECUTE ↗ | COMMAND CORE |
| index.html | 219 | div | view-chat | chat |  |  |  |  | AI BRAIN |
| index.html | 220 | button | copyChat |  |  |  |  | COPY TRANSCRIPT | AI BRAIN |
| index.html | 220 | button | clearChat |  |  |  |  | CLEAR VIEW | AI BRAIN |
| index.html | 221 | button |  |  |  |  |  | What can you do? | COMMAND CORE |
| index.html | 221 | button |  |  |  |  |  | Plan my day | MISSIONS |
| index.html | 221 | button |  |  |  |  |  | Productivity tip | COMMAND CORE |
| index.html | 221 | input | prompt |  |  |  | Message JARVIS |  | AI BRAIN |
| index.html | 221 | button | send |  |  |  |  | SEND ↗ | COMMAND CORE |
| index.html | 224 | div | view-automation | automation |  |  |  |  | COMMAND CORE |
| index.html | 225 | div | view-memory | memory |  |  |  |  | AI BRAIN |
| index.html | 226 | div | view-intelligence | intelligence |  |  |  |  | COMMAND CORE |
| index.html | 229 | input | nx-search-query |  |  |  | Latest breakthroughs in robotics |  | WORKSPACE & KNOWLEDGE |
| index.html | 229 | button | nx-search-run |  |  |  |  | SEARCH THE WEB ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 230 | input | nx-screen-query |  |  |  |  |  | COMMAND CORE |
| index.html | 230 | button | nx-screen-run |  |  |  |  | ANALYZE MY SCREEN ↗ | COMMAND CORE |
| index.html | 231 | input | nx-code-task |  |  |  | Fix this Java exception and explain why |  | MISSIONS |
| index.html | 231 | textarea | nx-code-input |  |  |  | Paste code here... |  | WORKSPACE & KNOWLEDGE |
| index.html | 231 | button | nx-code-run |  |  |  |  | ANALYZE CODE ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 232 | input | nx-file-path |  |  |  | C:\Users\You\Documents\report.pdf |  | WORKSPACE & KNOWLEDGE |
| index.html | 232 | button | nx-file-browse |  |  |  |  | BROWSE DOCUMENTS... | WORKSPACE & KNOWLEDGE |
| index.html | 232 | textarea | nx-file-question |  |  |  |  | Summarize the main points and action items. | WORKSPACE & KNOWLEDGE |
| index.html | 232 | button | nx-file-run |  |  |  |  | ANALYZE DOCUMENT ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 235 | div | view-productivity | productivity |  |  |  |  | COMMAND CORE |
| index.html | 238 | input | nx-task-title |  |  |  | Submit project report |  | MISSIONS |
| index.html | 238 | input | nx-task-when |  |  | datetime-local |  |  | MISSIONS |
| index.html | 238 | button | nx-task-add |  |  |  |  | CREATE REMINDER ↗ | MISSIONS |
| index.html | 239 | textarea | nx-agent-task |  |  |  | Open Notepad and type my daily priorities |  | MISSIONS |
| index.html | 239 | button | nx-agent-plan |  |  |  |  | GENERATE EXECUTION PLAN ↗ | MISSIONS |
| index.html | 239 | button | nx-agent-execute |  |  |  |  | CONFIRM & EXECUTE PLAN | MISSIONS |
| index.html | 239 | input | nx-schedule-date |  |  | datetime-local |  |  | MISSIONS |
| index.html | 239 | button | nx-agent-schedule |  |  |  |  | SCHEDULE PLAN FOR APPROVAL ↗ | MISSIONS |
| index.html | 243 | div | view-vision | vision |  |  |  |  | VISION & DEVICES |
| index.html | 246 | button | nx-face-enroll |  |  |  |  | ENROLL FACE SAMPLE | VISION & DEVICES |
| index.html | 246 | button | nx-face-check |  |  |  |  | CHECK CAMERA FACE | VISION & DEVICES |
| index.html | 246 | button | nx-face-delete |  |  |  |  | DELETE STORED FACE DATA | VISION & DEVICES |
| index.html | 247 | button | nx-gesture-scan |  |  |  |  | RECOGNIZE ONE GESTURE | VISION & DEVICES |
| index.html | 247 | button | nx-gesture-start |  |  |  |  | START GESTURE CONTROL | VISION & DEVICES |
| index.html | 247 | button | nx-gesture-stop |  |  |  |  | STOP GESTURE CONTROL | VISION & DEVICES |
| index.html | 248 | button | nx-camera-off |  |  |  |  | RELEASE CAMERA | VISION & DEVICES |
| index.html | 251 | div | view-connect | connect |  |  |  |  | COMMAND CORE |
| index.html | 254 | button | nx-phone-on |  |  |  |  | ENABLE PHONE PAIRING | COMMUNICATIONS |
| index.html | 254 | button | nx-phone-off |  |  |  |  | DISABLE PHONE BRIDGE | COMMUNICATIONS |
| index.html | 255 | input | nx-mail-to |  |  | email | recipient@example.com |  | COMMAND CORE |
| index.html | 255 | input | nx-mail-subject |  |  |  | Project update |  | COMMAND CORE |
| index.html | 255 | textarea | nx-mail-body |  |  |  | Hello... |  | COMMAND CORE |
| index.html | 255 | button | nx-mail-send |  |  |  |  | REVIEW & SEND EMAIL | COMMUNICATIONS |
| index.html | 255 | button | nx-mail-inbox |  |  |  |  | READ INBOX HEADERS | COMMAND CORE |
| index.html | 255 | button | nx-whatsapp |  |  |  |  | OPEN WHATSAPP DRAFT | COMMUNICATIONS |
| index.html | 256 | select | nx-language |  |  |  |  | EnglishHindiTeluguSpanishFrenchJapanese | COMMAND CORE |
| index.html | 256 | select | nx-locale |  |  |  |  | English (India)English (US)HindiTeluguSpanishFrenchJapanese | COMMAND CORE |
| index.html | 256 | select | nx-vosk-model |  |  |  |  | Default English Vosk | AI BRAIN |
| index.html | 261 | div | view-omega | omega |  |  |  |  | COMMAND CORE |
| index.html | 271 | button | omegaScanModels |  |  |  |  | SCAN INSTALLED MODELS ↗ | AI BRAIN |
| index.html | 276 | input | omegaSkillName |  |  |  | My morning workspace |  | COMMAND CORE |
| index.html | 277 | select | omegaStepAction |  |  |  |  | Launch approved appOpen websitePC shortcutSearch filesWait brieflySave screenshot | WORKSPACE & KNOWLEDGE |
| index.html | 277 | select | omegaStepPreset |  |  |  | Step option |  | COMMAND CORE |
| index.html | 277 | input | omegaStepValue |  |  |  | https://example.com |  | COMMAND CORE |
| index.html | 277 | button | omegaStepAdd |  |  |  |  | + ADD | COMMAND CORE |
| index.html | 279 | button | omegaSkillSave |  |  |  |  | SAVE BLUEPRINT ↗ | MISSIONS |
| index.html | 279 | button | omegaSkillReset |  |  |  |  | RESET | COMMAND CORE |
| index.html | 280 | button | omegaSkillRefresh |  |  |  |  | ↻ REFRESH | COMMAND CORE |
| index.html | 284 | button | omegaJournalRefresh |  |  |  |  | REFRESH TIMELINE | ANALYTICS |
| index.html | 284 | button | omegaJournalClear |  |  |  |  | CLEAR HISTORY | ANALYTICS |
| index.html | 284 | button | omegaJournalExport |  |  |  |  | EXPORT LOG | ANALYTICS |
| index.html | 286 | button | omegaPresetCyber |  |  |  |  | CYBER CYAN | COMMAND CORE |
| index.html | 286 | button | omegaPresetCrimson |  |  |  |  | CRIMSON | COMMAND CORE |
| index.html | 286 | button | omegaPresetIce |  |  |  |  | ICE WHITE | COMMAND CORE |
| index.html | 286 | button | omegaPresetFocus |  |  |  |  | ◈ FOCUS MODE | COMMAND CORE |
| index.html | 286 | button | omegaPresetCinema |  |  |  |  | ✧ CINEMATIC HUD | COMMAND CORE |
| index.html | 286 | button | omegaEndSessions |  |  |  |  | ■ END ACTIVE SESSIONS | COMMAND CORE |
| index.html | 289 | div | view-infinity | infinity |  |  |  |  | COMMAND CORE |
| index.html | 291 | button | infOverlayHero |  |  |  |  | LAUNCH FLOATING HUD ↗ | COMMAND CORE |
| index.html | 291 | button | infModelProbe |  |  |  |  | CHECK LOCAL BRAIN | AI BRAIN |
| index.html | 293 | textarea | infTeamTask |  |  |  | Design an AI portfolio project, architecture and launch checklist |  | MISSIONS |
| index.html | 293 | input | infTeamCloud |  |  | checkbox |  |  | COMMAND CORE |
| index.html | 293 | button | infTeamRun |  |  |  |  | ASSEMBLE AGENT TEAM ↗ | AI BRAIN |
| index.html | 294 | textarea | infTranslateInput |  |  |  | Type or paste text for translation... |  | AI BRAIN |
| index.html | 294 | select | infTranslateLang |  |  |  |  | HindiTeluguEnglishSpanishFrenchJapaneseArabicGerman | AI BRAIN |
| index.html | 294 | input | infLiveCaptions |  |  | checkbox |  |  | COMMAND CORE |
| index.html | 294 | button | infTranslate |  |  |  |  | TRANSLATE TEXT ↗ | AI BRAIN |
| index.html | 294 | button | infSpeakTranslation |  |  |  |  | SPEAK LAST TRANSLATION | COMMAND CORE |
| index.html | 295 | input | infRouteTask |  |  |  | Explain the architecture of a distributed system |  | MISSIONS |
| index.html | 295 | button | infRoute |  |  |  |  | EXPLAIN MODEL ROUTING | AI BRAIN |
| index.html | 295 | input | infBenchmarkModel |  |  |  | Local Ollama model (e.g., qwen2.5:3b) |  | ANALYTICS |
| index.html | 295 | button | infBenchmark |  |  |  |  | BENCHMARK LOCAL MODEL ↗ | ANALYTICS |
| index.html | 296 | select | infCodeLang |  |  |  |  | PythonJavaScriptTypeScript | WORKSPACE & KNOWLEDGE |
| index.html | 296 | textarea | infCodeInput |  |  |  | Paste source code... | print("Hello, JARVIS!") | WORKSPACE & KNOWLEDGE |
| index.html | 296 | button | infCodeInspect |  |  |  |  | INSPECT CODE WITHOUT RUNNING ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 297 | input | infMacroName |  |  |  | Name this recorded mission |  | COMMAND CORE |
| index.html | 297 | button | infRecordStart |  |  |  |  | ● START RECORDING | COMMAND CORE |
| index.html | 297 | button | infRecordStop |  |  |  |  | ■ STOP & SAVE | COMMAND CORE |
| index.html | 297 | button |  |  |  |  |  | OPEN OMEGA BUILDER ↗ | COMMAND CORE |
| index.html | 298 | button | infClipboardRead |  |  |  |  | READ CURRENT CLIPBOARD | COMMAND CORE |
| index.html | 298 | textarea | infClipboardText |  |  |  | Clipboard text will appear here after approval... |  | COMMAND CORE |
| index.html | 298 | button | infClipboardSummarize |  |  |  |  | SUMMARIZE SELECTION ↗ | COMMAND CORE |
| index.html | 299 | input | infProactive |  |  | checkbox |  |  | COMMAND CORE |
| index.html | 302 | div | view-security | security |  |  |  |  | SYSTEM & GUARDIAN |
| index.html | 305 | input | infNodeTitle |  |  |  | Node title e.g. Jarvis INFINITY |  | COMMAND CORE |
| index.html | 305 | select | infNodeKind |  |  |  |  | projectideataskresourcepersonnote | MISSIONS |
| index.html | 305 | textarea | infNodeDetail |  |  |  | Short description... |  | COMMAND CORE |
| index.html | 305 | button | infNodeAdd |  |  |  |  | ADD KNOWLEDGE NODE ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 305 | select | infNodeFrom |  |  |  | Relationship source |  | COMMAND CORE |
| index.html | 305 | select | infNodeTo |  |  |  | Relationship target |  | COMMAND CORE |
| index.html | 305 | input | infLinkLabel |  |  |  |  |  | COMMAND CORE |
| index.html | 305 | button | infNodeLink |  |  |  |  | CONNECT NODES | COMMAND CORE |
| index.html | 306 | input | infVaultTitle |  |  |  | Secret note title |  | SYSTEM & GUARDIAN |
| index.html | 306 | textarea | infVaultBody |  |  |  | Private note content |  | SYSTEM & GUARDIAN |
| index.html | 306 | input | infVaultPassword |  |  | password | Passphrase (at least 10 characters) |  | SYSTEM & GUARDIAN |
| index.html | 306 | button | infVaultSave |  |  |  |  | ENCRYPT & SAVE ↗ | SYSTEM & GUARDIAN |
| index.html | 307 | input | infSnapshotPath |  |  |  | C:\Users\You\Documents\project.py |  | WORKSPACE & KNOWLEDGE |
| index.html | 307 | button | infSnapshotBrowse |  |  |  |  | CHOOSE LOCAL FILE | WORKSPACE & KNOWLEDGE |
| index.html | 307 | button | infSnapshotSave |  |  |  |  | CREATE VERIFIED SNAPSHOT ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 308 | button | infToolsRefresh |  |  |  |  | REFRESH TOOL HUB | COMMAND CORE |
| index.html | 309 | input | infVisionTask |  |  |  | Identify the visible error and suggest my next steps |  | VISION & DEVICES |
| index.html | 309 | button | infVisionRead |  |  |  |  | REVIEW MY SCREEN WITH CONSENT ↗ | VISION & DEVICES |
| index.html | 309 | button | infVisionPlan |  |  |  |  | SUGGEST A WORKFLOW | VISION & DEVICES |
| index.html | 309 | button | infVisionExecute |  |  |  |  | REVIEW & RUN APPROVED PLAN | VISION & DEVICES |
| index.html | 310 | button | infSkillsRefresh |  |  |  |  | SCAN SKILL PACKS | COMMAND CORE |
| index.html | 311 | textarea | infDebugLog |  |  |  | Paste a traceback or crash log... |  | COMMAND CORE |
| index.html | 311 | button | infDebugExplain |  |  |  |  | EXPLAIN ERRORS ↗ | COMMAND CORE |
| index.html | 312 | button | infRecovery |  |  |  |  | RUN INTEGRATION DIAGNOSTICS | SYSTEM & GUARDIAN |
| index.html | 312 | button |  |  |  |  |  | VIEW ACTIVITY JOURNAL | ANALYTICS |
| index.html | 316 | section | view-singularity | singularity |  |  |  |  | COMMAND CORE |
| index.html | 318 | button |  |  |  |  |  | ▶ REPLAY STARTUP | COMMAND CORE |
| index.html | 318 | button |  |  |  |  |  | OPEN PROJECT FORGE ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 318 | button |  |  |  |  |  | PRIVACY COMMAND ↗ | SYSTEM & GUARDIAN |
| index.html | 321 | button |  |  |  |  |  | RESET PANEL POSITIONS | COMMAND CORE |
| index.html | 323 | textarea | sgKeyboardText |  |  |  | Build your command here... |  | COMMAND CORE |
| index.html | 323 | button |  |  |  |  |  | SEND TO CHAT EDITOR ↗ | AI BRAIN |
| index.html | 323 | button |  |  |  |  |  | CLEAR | COMMAND CORE |
| index.html | 324 | select | sgAmbient |  |  |  |  | Time adaptiveNebula stormMidnight observatoryArctic auroraMinimal | COMMAND CORE |
| index.html | 324 | button |  |  |  |  |  | PREVIEW PROCESSING STATE | COMMAND CORE |
| index.html | 324 | button |  |  |  |  |  | RESET MOOD | COMMAND CORE |
| index.html | 325 | button |  |  |  |  |  | CHECK WEBXR SUPPORT | COMMAND CORE |
| index.html | 325 | button | sgXRLaunch |  |  |  |  | ENTER IMMERSIVE VIEW | COMMAND CORE |
| index.html | 326 | select | sgGesture |  |  |  |  | Open palmPointFist | VISION & DEVICES |
| index.html | 326 | select | sgGestureAction |  |  |  |  | Stop speakingOpen chatCommand centerProject forgeNo action | VISION & DEVICES |
| index.html | 326 | button |  |  |  |  |  | SAVE GESTURE MAPPING | VISION & DEVICES |
| index.html | 330 | section | view-forge | forge |  |  |  |  | COMMAND CORE |
| index.html | 333 | textarea | sgArchitectTask |  |  |  | Project brief |  | MISSIONS |
| index.html | 333 | button |  |  |  |  |  | GENERATE ARCHITECTURE PLAN | MISSIONS |
| index.html | 333 | input | sgProjectName |  |  |  | Project folder name |  | WORKSPACE & KNOWLEDGE |
| index.html | 333 | select | sgProjectType |  |  |  | Template | HTML + CSS + JSPython starter | WORKSPACE & KNOWLEDGE |
| index.html | 333 | button |  |  |  |  |  | PREVIEW FILES | WORKSPACE & KNOWLEDGE |
| index.html | 333 | button | sgProjectCreate |  |  |  |  | CONFIRM & CREATE | WORKSPACE & KNOWLEDGE |
| index.html | 334 | input | sgContextPath |  |  |  | Selected file path |  | COMMAND CORE |
| index.html | 334 | button |  |  |  |  |  | BROWSE FILE | WORKSPACE & KNOWLEDGE |
| index.html | 334 | button |  |  |  |  |  | INSPECT SELECTED CONTEXT | COMMAND CORE |
| index.html | 335 | textarea | sgTwinSteps |  |  |  | JSON workflow steps | [{"action":"open_app","app":"notepad"},{"action":"wait","seconds":1}] | COMMAND CORE |
| index.html | 335 | button |  |  |  |  |  | SIMULATE SAFE WORKFLOW | MISSIONS |
| index.html | 335 | button |  |  |  |  |  | OPEN VISUAL WORKFLOW BUILDER ↗ | MISSIONS |
| index.html | 336 | input | sgDbPath |  |  |  | SQLite database path |  | COMMAND CORE |
| index.html | 336 | button |  |  |  |  |  | SELECT DATABASE | COMMAND CORE |
| index.html | 336 | button |  |  |  |  |  | INSPECT TABLES | COMMAND CORE |
| index.html | 336 | input | sgDbQuestion |  |  |  | Natural language database question |  | COMMAND CORE |
| index.html | 336 | button |  |  |  |  |  | DRAFT SQL FROM QUESTION | WORKSPACE & KNOWLEDGE |
| index.html | 336 | textarea | sgSql |  |  |  | Read-only SQL query | SELECT name FROM sqlite_master WHERE type='table' LIMIT 10 | WORKSPACE & KNOWLEDGE |
| index.html | 336 | button |  |  |  |  |  | REVIEW & RUN SELECT | COMMAND CORE |
| index.html | 337 | input | sgSlideTitle |  |  |  | Presentation title |  | COMMAND CORE |
| index.html | 337 | textarea | sgSlideTopics |  |  |  | Slide topics |  | COMMAND CORE |
| index.html | 337 | button |  |  |  |  |  | PREVIEW SLIDES | COMMAND CORE |
| index.html | 337 | button | sgSlidesCreate |  |  |  |  | CONFIRM PPTX EXPORT | COMMAND CORE |
| index.html | 338 | input | sgDocsFolder |  |  |  | Project folder |  | COMMAND CORE |
| index.html | 338 | button |  |  |  |  |  | PREVIEW GUIDE | COMMAND CORE |
| index.html | 338 | button | sgDocsCreate |  |  |  |  | CONFIRM & SAVE GUIDE | COMMAND CORE |
| index.html | 339 | input | sgGitFolder |  |  |  | Git folder |  | WORKSPACE & KNOWLEDGE |
| index.html | 339 | button |  |  |  |  |  | SCAN GIT REPOSITORY | WORKSPACE & KNOWLEDGE |
| index.html | 340 | textarea | sgStudyNotes |  |  |  | Study source notes |  | WORKSPACE & KNOWLEDGE |
| index.html | 340 | button |  |  |  |  |  | GENERATE FLASHCARDS | COMMAND CORE |
| index.html | 340 | button |  |  |  |  |  | CREATE PRACTICE QUIZ | COMMAND CORE |
| index.html | 341 | input | sgSearchText |  |  |  | Search term |  | WORKSPACE & KNOWLEDGE |
| index.html | 341 | button |  |  |  |  |  | SEARCH LOCAL WORKSPACE | WORKSPACE & KNOWLEDGE |
| index.html | 342 | button |  |  |  |  |  | PREVIEW FILE MOVES | WORKSPACE & KNOWLEDGE |
| index.html | 342 | button | sgDownloadsApply |  |  |  |  | CONFIRM MOVES | WORKSPACE & KNOWLEDGE |
| index.html | 342 | button | sgDownloadsUndo |  |  |  |  | UNDO LAST ORGANIZATION | WORKSPACE & KNOWLEDGE |
| index.html | 346 | section | view-aegis | aegis |  |  |  |  | COMMAND CORE |
| index.html | 349 | button |  |  |  |  |  | OPEN SESSION TERMINATION CONTROLS | COMMAND CORE |
| index.html | 350 | button |  |  |  |  |  | RUN READ-ONLY HEALTH CHECK | SYSTEM & GUARDIAN |
| index.html | 351 | button |  |  |  |  |  | REFRESH HISTORY | COMMAND CORE |
| index.html | 352 | button |  |  |  |  |  | REFRESH METRICS | ANALYTICS |
| index.html | 353 | input | sgVideoQuestion |  |  |  | Camera question |  | COMMAND CORE |
| index.html | 353 | button |  |  |  |  |  | CAPTURE ONCE & ANALYZE | COMMAND CORE |
| index.html | 354 | button |  |  |  |  |  | OPEN PHONE BRIDGE ↗ | COMMUNICATIONS |
| index.html | 354 | button |  |  |  |  |  | REFRESH PHONE NOTES | COMMUNICATIONS |
| index.html | 355 | button |  |  |  |  |  | SCAN INSTALLED EXTENSIONS | COMMAND CORE |
| index.html | 355 | button |  |  |  |  |  | REVIEW ACTIONS IN OMEGA ↗ | COMMAND CORE |
| index.html | 356 | button |  |  |  |  |  | OPEN WORKSPACE TIME MACHINE ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 356 | button |  |  |  |  |  | OPEN FILE ORGANIZER ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 361 | button | sgBootSkip |  |  |  |  | ENTER COMMAND CENTER ↗ | COMMAND CORE |
| index.html | 364 | section | view-quantum | quantum |  |  |  |  | COMMAND CORE |
| index.html | 368 | button |  |  |  |  |  | LIVE TELEMETRY | ANALYTICS |
| index.html | 368 | button |  |  |  |  |  | OPEN QUANTUM LAB ↗ | COMMAND CORE |
| index.html | 371 | button |  |  |  |  |  | RECALIBRATE NETWORK | COMMAND CORE |
| index.html | 372 | button |  |  |  |  |  | STOP SPEECH | COMMAND CORE |
| index.html | 372 | button |  |  |  |  |  | VOICE CONTROLS | COMMAND CORE |
| index.html | 373 | button |  |  |  |  |  | OPEN ANNOTATOR | COMMAND CORE |
| index.html | 373 | button |  |  |  |  |  | FLOATING HUD | COMMAND CORE |
| index.html | 373 | button |  |  |  |  |  | ARRANGE JARVIS | COMMAND CORE |
| index.html | 374 | input | qEnergySaver |  |  | checkbox |  |  | COMMAND CORE |
| index.html | 374 | input | qAccessMode |  |  | checkbox |  |  | COMMAND CORE |
| index.html | 374 | input | qNoise |  |  | checkbox |  |  | COMMAND CORE |
| index.html | 374 | button |  |  |  |  |  | CHECK MICROPHONE | COMMUNICATIONS |
| index.html | 374 | button |  |  |  |  |  | STOP PREVIEW | COMMAND CORE |
| index.html | 375 | input | qRate |  |  | range |  |  | COMMAND CORE |
| index.html | 375 | input | qPitch |  |  | range |  |  | COMMAND CORE |
| index.html | 375 | button |  |  |  |  |  | TEST VOICE | COMMAND CORE |
| index.html | 375 | button |  |  |  |  |  | SAVE PRESET | COMMAND CORE |
| index.html | 378 | section | view-quantum-lab | quantum-lab |  |  |  |  | COMMAND CORE |
| index.html | 381 | textarea | qResearch |  |  |  | What should I research? | How can local AI assistants improve desktop productivity? | WORKSPACE & KNOWLEDGE |
| index.html | 381 | input | qSynthesis |  |  | checkbox |  |  | COMMAND CORE |
| index.html | 381 | button |  |  |  |  |  | RESEARCH WITH SOURCES | WORKSPACE & KNOWLEDGE |
| index.html | 382 | input | qModelTask |  |  |  | Task category |  | MISSIONS |
| index.html | 382 | button |  |  |  |  |  | FIND INSTALLED MATCH | COMMAND CORE |
| index.html | 382 | select | qModelSelect |  |  |  |  | Discover models first | AI BRAIN |
| index.html | 382 | textarea | qModelPrompt |  |  |  | Ask the selected model a question | Describe an effective testing plan in three steps. | MISSIONS |
| index.html | 382 | button |  |  |  |  |  | ASK SELECTED MODEL | AI BRAIN |
| index.html | 383 | input | qSearchFolder |  |  |  | Approved project folder path |  | WORKSPACE & KNOWLEDGE |
| index.html | 383 | input | qSearchQuery |  |  |  | Find project files about... |  | WORKSPACE & KNOWLEDGE |
| index.html | 383 | button |  |  |  |  |  | LOCAL LEXICAL SEARCH | WORKSPACE & KNOWLEDGE |
| index.html | 383 | button |  |  |  |  |  | SEMANTIC EMBEDDINGS | AI BRAIN |
| index.html | 384 | button |  |  |  |  |  | SELECT CODE FILE | WORKSPACE & KNOWLEDGE |
| index.html | 384 | button |  |  |  |  |  | RUN STATIC CHECKS | COMMAND CORE |
| index.html | 384 | button |  |  |  |  |  | AI TEST SUGGESTIONS | COMMAND CORE |
| index.html | 384 | input | qTestPath |  |  |  | Full path to selected code file |  | COMMAND CORE |
| index.html | 385 | input | qBrowserUrl |  |  |  | Public HTTPS website |  | COMMAND CORE |
| index.html | 385 | button |  |  |  |  |  | READ PAGE OUTLINE | COMMAND CORE |
| index.html | 385 | button |  |  |  |  |  | OPEN IN BROWSER | COMMAND CORE |
| index.html | 385 | button |  |  |  |  |  | AI OUTLINE SUMMARY | COMMAND CORE |
| index.html | 386 | select | qSandboxLang |  |  |  |  | PythonJavaScript | COMMAND CORE |
| index.html | 386 | textarea | qSandboxCode |  |  |  |  | print('Hello from JARVIS Sandbox') | WORKSPACE & KNOWLEDGE |
| index.html | 386 | button |  |  |  |  |  | CHECK ISOLATION | COMMAND CORE |
| index.html | 386 | button |  |  |  |  |  | REVIEW & EXECUTE | COMMAND CORE |
| index.html | 387 | select | qTaskKind |  |  |  |  | System diagnosticsInstalled model listPublic researchWorkspace file search | SYSTEM & GUARDIAN |
| index.html | 387 | input | qTaskQuery |  |  |  | Optional query |  | MISSIONS |
| index.html | 387 | button |  |  |  |  |  | QUEUE TASK | MISSIONS |
| index.html | 387 | button |  |  |  |  |  | REFRESH TASKS | MISSIONS |
| index.html | 387 | button |  |  |  |  |  | ENABLE AUTO READ-ONLY | COMMAND CORE |
| index.html | 387 | button |  |  |  |  |  | STOP AUTO WORKER | COMMAND CORE |
| index.html | 387 | button |  |  |  |  |  | WORKFLOW BLUEPRINTS ↗ | MISSIONS |
| index.html | 388 | textarea | qInterpText |  |  |  | Text to translate | Hello, how can I help you? | COMMAND CORE |
| index.html | 388 | select | qInterpLanguage |  |  |  |  | HindiTeluguSpanishFrenchEnglishJapanese | MISSIONS |
| index.html | 388 | button |  |  |  |  |  | TRANSLATE | AI BRAIN |
| index.html | 388 | button |  |  |  |  |  | SPEAK RESULT | COMMAND CORE |
| index.html | 389 | textarea | qMeeting |  |  |  | Alex: We need the release on Friday. Sam: I will run tests. |  | COMMAND CORE |
| index.html | 389 | button |  |  |  |  |  | EXTRACT ACTION ITEMS | COMMAND CORE |
| index.html | 389 | input | qMeetingWav |  |  | file |  |  | COMMAND CORE |
| index.html | 389 | button |  |  |  |  |  | CONFIRM & TRANSCRIBE WAV | COMMAND CORE |
| index.html | 390 | input | qBenchPrompt |  |  |  |  |  | AI BRAIN |
| index.html | 390 | button |  |  |  |  |  | BENCHMARK LOCAL RESPONSE | ANALYTICS |
| index.html | 393 | section | view-quantum-guard | quantum-guard |  |  |  |  | SYSTEM & GUARDIAN |
| index.html | 396 | button |  |  |  |  |  | REFRESH PERMISSIONS | SYSTEM & GUARDIAN |
| index.html | 397 | textarea | qRedactText |  |  |  | Paste text containing a sample key/email to redact |  | COMMAND CORE |
| index.html | 397 | button |  |  |  |  |  | REDACT LOCALLY | COMMAND CORE |
| index.html | 398 | input | qBackupPass |  |  | password | Strong backup passphrase (12+ chars) |  | SYSTEM & GUARDIAN |
| index.html | 398 | input | qBackupPath |  |  |  | Backup path (.jv7) for restore |  | SYSTEM & GUARDIAN |
| index.html | 398 | button |  |  |  |  |  | BACKUP CONTENTS | SYSTEM & GUARDIAN |
| index.html | 398 | button |  |  |  |  |  | CREATE ENCRYPTED BACKUP | SYSTEM & GUARDIAN |
| index.html | 398 | button |  |  |  |  |  | INSPECT RESTORE | SYSTEM & GUARDIAN |
| index.html | 398 | button |  |  |  |  |  | CONFIRM RESTORE | SYSTEM & GUARDIAN |
| index.html | 399 | button |  |  |  |  |  | SCAN EXTENSIONS | COMMAND CORE |
| index.html | 400 | button |  |  |  |  |  | CHECK SYSTEM | COMMAND CORE |
| index.html | 401 | button |  |  |  |  |  | REFRESH TIMELINE | ANALYTICS |
| index.html | 407 | section | view-cosmos | cosmos |  |  |  |  | COMMAND CORE |
| index.html | 411 | button |  |  |  |  |  | RUN CORE DIAGNOSTICS | SYSTEM & GUARDIAN |
| index.html | 411 | button |  |  |  |  |  | OPEN COSMOS WORKSHOP ↗ | COMMAND CORE |
| index.html | 414 | button |  |  |  |  |  | RECENTER NETWORK | COMMAND CORE |
| index.html | 415 | button |  |  |  |  |  | SPEAK GREETING | COMMAND CORE |
| index.html | 415 | button |  |  |  |  |  | STOP VOICE | COMMAND CORE |
| index.html | 416 | input | cxWorkspaceName |  |  |  | Capsule name |  | WORKSPACE & KNOWLEDGE |
| index.html | 416 | input | cxWorkspaceFolder |  |  |  | Approved Documents/Desktop/project folder |  | WORKSPACE & KNOWLEDGE |
| index.html | 416 | textarea | cxWorkspaceNote |  |  |  | Optional project notes |  | WORKSPACE & KNOWLEDGE |
| index.html | 416 | button |  |  |  |  |  | SAVE CAPSULE | COMMAND CORE |
| index.html | 416 | button |  |  |  |  |  | LIST CAPSULES | COMMAND CORE |
| index.html | 416 | button |  |  |  |  |  | SAVE WINDOW | COMMAND CORE |
| index.html | 417 | button |  |  |  |  |  | FLOATING HUD | COMMAND CORE |
| index.html | 417 | button |  |  |  |  |  | SCREEN ANNOTATOR | COMMAND CORE |
| index.html | 417 | button |  |  |  |  |  | FOCUS MODE | COMMAND CORE |
| index.html | 417 | button |  |  |  |  |  | TOGGLE MOTION | COMMAND CORE |
| index.html | 421 | section | view-cosmos-workshop | cosmos-workshop |  |  |  |  | COMMAND CORE |
| index.html | 424 | textarea | cxAppTask |  |  |  | Describe the app you want to build | Create a responsive personal finance tracker with categories, reports, and local storage. | ANALYTICS |
| index.html | 424 | button |  |  |  |  |  | GENERATE BUILD PLAN | MISSIONS |
| index.html | 424 | button |  |  |  |  |  | CREATE STARTER IN PROJECT FORGE ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 424 | button |  |  |  |  |  | STATIC PROJECT TESTS | WORKSPACE & KNOWLEDGE |
| index.html | 424 | input | cxTestFolder |  |  |  | Approved folder for Python/JSON static checks |  | COMMAND CORE |
| index.html | 425 | input | cxCodePath |  |  |  | Selected code file path (.py, .js, .html, etc.) |  | WORKSPACE & KNOWLEDGE |
| index.html | 425 | textarea | cxCodeInstruction |  |  |  | Describe the improvement | Improve error handling without changing the existing public API. | WORKSPACE & KNOWLEDGE |
| index.html | 425 | button |  |  |  |  |  | CHOOSE FILE | WORKSPACE & KNOWLEDGE |
| index.html | 425 | button |  |  |  |  |  | GENERATE PATCH | COMMAND CORE |
| index.html | 425 | button |  |  |  |  |  | APPROVE & APPLY | COMMAND CORE |
| index.html | 425 | input | cxRollbackReceipt |  |  |  | Rollback receipt (after applying) |  | COMMAND CORE |
| index.html | 425 | button |  |  |  |  |  | ROLL BACK | COMMAND CORE |
| index.html | 426 | input | cxDesignImage |  |  | file |  |  | COMMAND CORE |
| index.html | 426 | input | cxDesignModel |  |  |  | Vision model (optional; auto detect) |  | AI BRAIN |
| index.html | 426 | textarea | cxDesignPrompt |  |  |  | Accessibility, color and layout requests | Accessible responsive layout with no remote assets. | AI BRAIN |
| index.html | 426 | button |  |  |  |  |  | ANALYZE IMAGE | COMMAND CORE |
| index.html | 426 | button |  |  |  |  |  | APPROVE HTML EXPORT | COMMAND CORE |
| index.html | 427 | input | cxArtifactTitle |  |  |  | Artifact title |  | WORKSPACE & KNOWLEDGE |
| index.html | 427 | select | cxArtifactType |  |  |  |  | Word document (.docx)Excel workbook (.xlsx)PowerPoint (.pptx)Markdown report (.md)CSV table (.csv)Static HTML (.html) | ANALYTICS |
| index.html | 427 | textarea | cxArtifactBody |  |  |  | Content. For Excel, use comma-separated rows. For slides, separate sections with --- | Overview of my project\nFeatures and functionality\n---\nImplementation milestones\nTesting and deployment | MISSIONS |
| index.html | 427 | button |  |  |  |  |  | REVIEW EXPORT | COMMAND CORE |
| index.html | 427 | button |  |  |  |  |  | CREATE ARTIFACT | WORKSPACE & KNOWLEDGE |
| index.html | 428 | input | cxDecisionGoal |  |  |  |  |  | COMMAND CORE |
| index.html | 428 | textarea | cxDecisionOptions |  |  |  |  | [{"name":"Local deployment","scores":{"privacy":9,"cost":9,"reach":3}},{"name":"Cloud hosting","scores":{"privacy":5,"cost":6,"reach":9}}] | SYSTEM & GUARDIAN |
| index.html | 428 | button |  |  |  |  |  | COMPARE OPTIONS | COMMAND CORE |
| index.html | 429 | input | cxBranchName |  |  |  | New conversation title |  | COMMAND CORE |
| index.html | 429 | select | cxBranchParent |  |  |  |  | Start fresh | COMMAND CORE |
| index.html | 429 | button |  |  |  |  |  | CREATE BRANCH | COMMAND CORE |
| index.html | 429 | button |  |  |  |  |  | REFRESH | COMMAND CORE |
| index.html | 429 | select | cxBranchCurrent |  |  |  |  | Select a conversation | COMMAND CORE |
| index.html | 429 | textarea | cxBranchText |  |  |  | Add your own note or message |  | COMMAND CORE |
| index.html | 429 | button |  |  |  |  |  | SAVE NOTE | COMMAND CORE |
| index.html | 429 | button |  |  |  |  |  | OPEN THREAD | COMMAND CORE |
| index.html | 430 | textarea | cxContextFiles |  |  |  | One approved file path per line |  | WORKSPACE & KNOWLEDGE |
| index.html | 430 | button |  |  |  |  |  | CHOOSE DOCUMENT | WORKSPACE & KNOWLEDGE |
| index.html | 430 | button |  |  |  |  |  | READ CLIPBOARD | COMMAND CORE |
| index.html | 430 | button |  |  |  |  |  | PREVIEW CAPSULE | COMMAND CORE |
| index.html | 430 | textarea | cxContextClipboard |  |  |  | Pasted or explicitly read clipboard text |  | COMMAND CORE |
| index.html | 434 | section | view-cosmos-agents | cosmos-agents |  |  |  |  | AI BRAIN |
| index.html | 437 | textarea | cxDelegationTask |  |  |  |  | Review the architecture of a portfolio website and suggest a secure implementation plan. | MISSIONS |
| index.html | 437 | input | cxDelegationRoles |  |  |  | Roles separated by commas |  | COMMAND CORE |
| index.html | 437 | button |  |  |  |  |  | CONVENE AGENT TEAM | AI BRAIN |
| index.html | 438 | select | cxTool |  |  |  |  | System diagnosticsInstalled local modelsPrivacy permission stateWorkflow validation (no execution) | SYSTEM & GUARDIAN |
| index.html | 438 | button |  |  |  |  |  | REVIEW TOOL | COMMAND CORE |
| index.html | 438 | button |  |  |  |  |  | CONFIRM & RUN | COMMAND CORE |
| index.html | 439 | textarea | cxDebugSteps |  |  |  |  | [{"tool":"diagnostics"},{"tool":"privacy"}] | SYSTEM & GUARDIAN |
| index.html | 439 | button |  |  |  |  |  | TRACE READ-ONLY PLAN | MISSIONS |
| index.html | 440 | input | cxWatchFolder |  |  |  | Approved Documents/Desktop folder |  | COMMAND CORE |
| index.html | 440 | button |  |  |  |  |  | ADD WATCH | COMMAND CORE |
| index.html | 440 | button |  |  |  |  |  | REFRESH | COMMAND CORE |
| index.html | 440 | button |  |  |  |  |  | CHECK CHANGES | COMMAND CORE |
| index.html | 441 | button |  |  |  |  |  | REFRESH APPROVALS | COMMAND CORE |
| index.html | 441 | button |  |  |  |  |  | QUANTUM GUARD ↗ | SYSTEM & GUARDIAN |
| index.html | 442 | button |  |  |  |  |  | CHECK BRIDGE | COMMAND CORE |
| index.html | 442 | button |  |  |  |  |  | IMPORT REMOTE REQUESTS | COMMAND CORE |
| index.html | 442 | button |  |  |  |  |  | PHONE PAIRING ↗ | COMMUNICATIONS |
| index.html | 446 | section | view-cosmos-trust | cosmos-trust |  |  |  |  | COMMAND CORE |
| index.html | 449 | button |  |  |  |  |  | RUN HEALTH CHECK | SYSTEM & GUARDIAN |
| index.html | 449 | button |  |  |  |  |  | STATIC SOURCE TESTS | COMMAND CORE |
| index.html | 449 | button |  |  |  |  |  | ENCRYPTED BACKUP ↗ | SYSTEM & GUARDIAN |
| index.html | 450 | button |  |  |  |  |  | INSPECT PRIVACY STATE | SYSTEM & GUARDIAN |
| index.html | 451 | button |  |  |  |  |  | VIEW ACTION HISTORY | COMMAND CORE |
| index.html | 452 | button |  |  |  |  |  | PAIR PROGRAMMER ROLLBACK ↗ | COMMAND CORE |
| index.html | 452 | button |  |  |  |  |  | BACKUP & RESTORE ↗ | SYSTEM & GUARDIAN |
| index.html | 452 | button |  |  |  |  |  | FILE SNAPSHOTS ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 457 | section | view-prime | prime |  |  |  |  | COMMAND CORE |
| index.html | 468 | button |  |  |  |  |  | ENTER INTELLIGENCE ↗ | COMMAND CORE |
| index.html | 468 | button |  |  |  |  |  | ENGINEERING LAB ↗ | COMMAND CORE |
| index.html | 473 | button |  |  |  |  |  | AI MIND ↗ | COMMAND CORE |
| index.html | 473 | button |  |  |  |  |  | ENGINEERING ↗ | COMMAND CORE |
| index.html | 473 | button |  |  |  |  |  | GUARDIAN ↗ | SYSTEM & GUARDIAN |
| index.html | 474 | button |  |  |  |  |  | VOICE DEMO | COMMAND CORE |
| index.html | 474 | button |  |  |  |  |  | STOP VOICE | COMMAND CORE |
| index.html | 477 | button |  |  |  |  |  | TOGGLE FULLSCREEN | COMMAND CORE |
| index.html | 477 | button |  |  |  |  |  | MONITOR LAYOUT | COMMAND CORE |
| index.html | 477 | button |  |  |  |  |  | FLOATING HUD | COMMAND CORE |
| index.html | 477 | button |  |  |  |  |  | SAVE SESSION | COMMAND CORE |
| index.html | 478 | button |  |  |  |  |  | TOGGLE MOTION | COMMAND CORE |
| index.html | 478 | button |  |  |  |  |  | ENERGY SAVER | COMMAND CORE |
| index.html | 478 | button |  |  |  |  |  | LIVE SYSTEM STATUS | ANALYTICS |
| index.html | 482 | section | view-prime-brain | prime-brain |  |  |  |  | AI BRAIN |
| index.html | 485 | input | primeGoalTitle |  |  |  |  |  | COMMAND CORE |
| index.html | 485 | textarea | primeAcceptance |  |  |  |  | All agreed milestones pass verified checks and release package is reviewed. | MISSIONS |
| index.html | 485 | textarea | primeGoalSteps |  |  |  |  | [{"title":"Inspect requirements","depends":[]},{"title":"Implement the feature","depends":[1]},{"title":"Run approved checks","depends":[2]}] | COMMAND CORE |
| index.html | 485 | button |  |  |  |  |  | CREATE MISSION ↗ | MISSIONS |
| index.html | 485 | button |  |  |  |  |  | MISSION STATUS | MISSIONS |
| index.html | 485 | button |  |  |  |  |  | LOCAL AI PLAN DRAFT | MISSIONS |
| index.html | 486 | input | primeVerifyGoal |  |  |  | Select a mission above |  | COMMAND CORE |
| index.html | 486 | input | primeVerifyMilestone |  |  |  | Select a milestone above |  | MISSIONS |
| index.html | 486 | select | primeVerifyKind |  |  |  |  | Recorded passing testFile SHA-256 | WORKSPACE & KNOWLEDGE |
| index.html | 486 | input | primeVerifyValue |  |  |  |  |  | COMMAND CORE |
| index.html | 486 | input | primeVerifyHash |  |  |  |  |  | COMMAND CORE |
| index.html | 486 | button |  |  |  |  |  | VERIFY EVIDENCE | COMMAND CORE |
| index.html | 487 | textarea | primeGraph |  |  |  |  | [{"id":"design","name":"Design architecture","minutes":45,"depends":[]},{"id":"build","name":"Implement","minutes":120,"depends":["design"]},{"id":"tests","name | COMMAND CORE |
| index.html | 487 | button |  |  |  |  |  | ORDER AND ESTIMATE | COMMAND CORE |
| index.html | 488 | textarea | primeDebatePrompt |  |  |  |  | Which architecture is best for an offline-first AI assistant and why? | AI BRAIN |
| index.html | 488 | input | primeDebateModels |  |  |  | qwen2.5:7b, llama3.2:3b |  | AI BRAIN |
| index.html | 488 | button |  |  |  |  |  | COMPARE LOCAL MODELS | AI BRAIN |
| index.html | 489 | button |  |  |  |  |  | REVIEW MEMORY | AI BRAIN |
| index.html | 489 | button |  |  |  |  |  | OPEN MEMORY VAULT ↗ | SYSTEM & GUARDIAN |
| index.html | 493 | section | view-prime-engineering | prime-engineering |  |  |  |  | COMMAND CORE |
| index.html | 496 | input | primeProjectFolder |  |  |  | C:\Users\You\Documents\my-project |  | WORKSPACE & KNOWLEDGE |
| index.html | 496 | button |  |  |  |  |  | PROJECT PULSE | WORKSPACE & KNOWLEDGE |
| index.html | 496 | button |  |  |  |  |  | STATIC TEST LAB | COMMAND CORE |
| index.html | 496 | button |  |  |  |  |  | DEPENDENCY DOCTOR | COMMAND CORE |
| index.html | 496 | button |  |  |  |  |  | GIT RECOVERY PREVIEW | WORKSPACE & KNOWLEDGE |
| index.html | 497 | textarea | primeWorkflowSteps |  |  |  |  | [{"kind":"notice","message":"Start review"},{"kind":"condition","field":"online","is":true},{"kind":"repeat","count":2},{"kind":"diagnostic"}] | COMMUNICATIONS |
| index.html | 497 | button |  |  |  |  |  | VALIDATE WORKFLOW | MISSIONS |
| index.html | 498 | input | primeImgOne |  |  |  | C:\...\baseline.png |  | COMMAND CORE |
| index.html | 498 | input | primeImgTwo |  |  |  | C:\...\current.png |  | COMMAND CORE |
| index.html | 498 | button |  |  |  |  |  | COMPARE SCREENSHOTS | COMMAND CORE |
| index.html | 499 | input | primeApiName |  |  |  |  |  | COMMAND CORE |
| index.html | 499 | input | primeApiUrl |  |  |  | https://example.com/docs |  | COMMAND CORE |
| index.html | 499 | button |  |  |  |  |  | VALIDATE HOST | COMMAND CORE |
| index.html | 499 | button |  |  |  |  |  | SAVE TRUSTED HOST | COMMAND CORE |
| index.html | 500 | select | primeCodeLanguage |  |  |  |  | PythonJavaScript | WORKSPACE & KNOWLEDGE |
| index.html | 500 | textarea | primeCodeInput |  |  |  |  | print('Isolation required') | WORKSPACE & KNOWLEDGE |
| index.html | 500 | button |  |  |  |  |  | CHECK ISOLATION | COMMAND CORE |
| index.html | 500 | button |  |  |  |  |  | QUANTUM SANDBOX ↗ | COMMAND CORE |
| index.html | 501 | input | primeReleaseName |  |  |  |  |  | COMMAND CORE |
| index.html | 501 | button |  |  |  |  |  | REVIEW RELEASE | COMMAND CORE |
| index.html | 501 | button |  |  |  |  |  | CREATE ZIP AFTER APPROVAL | COMMAND CORE |
| index.html | 502 | input | primeEvidenceFile |  |  |  |  |  | WORKSPACE & KNOWLEDGE |
| index.html | 502 | input | primeEvidenceHash |  |  |  |  |  | COMMAND CORE |
| index.html | 502 | button |  |  |  |  |  | INSPECT EVIDENCE | COMMAND CORE |
| index.html | 506 | section | view-prime-guardian | prime-guardian |  |  |  |  | SYSTEM & GUARDIAN |
| index.html | 509 | select | primePolicyTool |  |  |  |  | filesmodelsdiagnosticsautomationreleasecredentialsnetworkscreen | SYSTEM & GUARDIAN |
| index.html | 509 | select | primePolicyMode |  |  |  |  | Require confirmationBlockAllow | SYSTEM & GUARDIAN |
| index.html | 509 | button |  |  |  |  |  | VIEW RULES | COMMAND CORE |
| index.html | 509 | button |  |  |  |  |  | UPDATE POLICY | SYSTEM & GUARDIAN |
| index.html | 509 | button |  |  |  |  |  | QUANTUM GUARD ↗ | SYSTEM & GUARDIAN |
| index.html | 510 | select | primeBudgetKind |  |  |  |  | Model callsTool callsTest seconds | AI BRAIN |
| index.html | 510 | input | primeBudgetLimit |  |  | number |  |  | COMMAND CORE |
| index.html | 510 | button |  |  |  |  |  | VIEW BUDGETS | COMMAND CORE |
| index.html | 510 | button |  |  |  |  |  | APPLY LIMIT | COMMAND CORE |
| index.html | 510 | button |  |  |  |  |  | RESET COUNT | COMMAND CORE |
| index.html | 510 | button |  |  |  |  |  | SYSTEM RESOURCES | COMMAND CORE |
| index.html | 511 | select | primeIncidentKind |  |  |  |  | CrashSlow responsePermission issueIntegration failureTest regression | SYSTEM & GUARDIAN |
| index.html | 511 | textarea | primeIncidentText |  |  |  | Short local incident summary |  | COMMAND CORE |
| index.html | 511 | button |  |  |  |  |  | RECORD INCIDENT | COMMAND CORE |
| index.html | 511 | button |  |  |  |  |  | VIEW INCIDENTS | COMMAND CORE |
| index.html | 512 | input | primeSecretName |  |  |  | my_api_key |  | COMMAND CORE |
| index.html | 512 | input | primeSecretValue |  |  | password | Never stored in JARVIS databases |  | COMMAND CORE |
| index.html | 512 | button |  |  |  |  |  | KEYCHAIN STATUS | COMMAND CORE |
| index.html | 512 | button |  |  |  |  |  | SAVE SECRET | COMMAND CORE |
| index.html | 512 | button |  |  |  |  |  | DELETE SECRET | COMMAND CORE |
| index.html | 513 | button |  |  |  |  |  | QUALITY REPORT | ANALYTICS |
| index.html | 513 | button |  |  |  |  |  | FULL STATUS | COMMAND CORE |
| index.html | 514 | button |  |  |  |  |  | REVIEW SAFE TIMELINE | ANALYTICS |
| index.html | 515 | button |  |  |  |  |  | COSMOS TRUST CENTER ↗ | COMMAND CORE |
| index.html | 515 | button |  |  |  |  |  | ENCRYPTED BACKUPS ↗ | SYSTEM & GUARDIAN |
| index.html | 515 | button |  |  |  |  |  | AEGIS PRIVACY CONTROLS ↗ | SYSTEM & GUARDIAN |
| index.html | 519 | section | view-titan | titan |  |  |  |  | COMMAND CORE |
| index.html | 529 | button |  |  |  |  |  | ENTER TITAN MIND ↗ | COMMAND CORE |
| index.html | 529 | button |  |  |  |  |  | ENGINEERING CONSOLE ↗ | COMMAND CORE |
| index.html | 534 | button |  |  |  |  |  | INTELLIGENCE | COMMAND CORE |
| index.html | 534 | button |  |  |  |  |  | DEVELOPER | COMMAND CORE |
| index.html | 534 | button |  |  |  |  |  | DEVICE LINK | VISION & DEVICES |
| index.html | 534 | button |  |  |  |  |  | SECURITY | SYSTEM & GUARDIAN |
| index.html | 535 | button |  |  |  |  |  | VOICE TEST | COMMAND CORE |
| index.html | 535 | button |  |  |  |  |  | STOP VOICE | COMMAND CORE |
| index.html | 535 | button |  |  |  |  |  | REPLAY STARTUP | COMMAND CORE |
| index.html | 538 | button |  |  |  |  |  | CODE | WORKSPACE & KNOWLEDGE |
| index.html | 538 | button |  |  |  |  |  | RESEARCH | WORKSPACE & KNOWLEDGE |
| index.html | 538 | button |  |  |  |  |  | DEVICES | VISION & DEVICES |
| index.html | 538 | button |  |  |  |  |  | FOCUS | COMMAND CORE |
| index.html | 539 | button |  |  |  |  |  | CHECK TITAN ENGINE | COMMAND CORE |
| index.html | 539 | button |  |  |  |  |  | TOGGLE MOTION | COMMAND CORE |
| index.html | 539 | button |  |  |  |  |  | TOGGLE STARTUP AUDIO | COMMAND CORE |
| index.html | 543 | section | view-titan-mind | titan-mind |  |  |  |  | COMMAND CORE |
| index.html | 546 | input | titanSkillName |  |  |  |  |  | COMMAND CORE |
| index.html | 546 | textarea | titanExamples |  |  |  |  | ["Summarize my priorities", "Plan my daily focus"] | MISSIONS |
| index.html | 546 | textarea | titanSteps |  |  |  |  | [{"type":"notify","message":"Check my priorities"},{"type":"ask_approval","message":"Review next action"}] | COMMUNICATIONS |
| index.html | 546 | button |  |  |  |  |  | SAVE REVIEWED SKILL | COMMAND CORE |
| index.html | 546 | button |  |  |  |  |  | SHOW SKILLS | COMMAND CORE |
| index.html | 547 | input | titanProfileName |  |  |  | Development |  | WORKSPACE & KNOWLEDGE |
| index.html | 547 | input | titanProfilePassword |  |  | password |  |  | WORKSPACE & KNOWLEDGE |
| index.html | 547 | input | titanProfileId |  |  |  |  |  | WORKSPACE & KNOWLEDGE |
| index.html | 547 | button |  |  |  |  |  | CREATE PROFILE | WORKSPACE & KNOWLEDGE |
| index.html | 547 | button |  |  |  |  |  | SWITCH PROFILE | WORKSPACE & KNOWLEDGE |
| index.html | 547 | button |  |  |  |  |  | LIST PROFILES | WORKSPACE & KNOWLEDGE |
| index.html | 548 | input | titanModel |  |  |  |  |  | AI BRAIN |
| index.html | 548 | textarea | titanPrompt |  |  |  |  | Explain why automated tests matter. | AI BRAIN |
| index.html | 548 | textarea | titanOutput |  |  |  | Paste actual result, not simulated output |  | COMMAND CORE |
| index.html | 548 | button |  |  |  |  |  | SAVE EXPERIMENT | COMMAND CORE |
| index.html | 548 | button |  |  |  |  |  | SAVE HASH MANIFEST | COMMAND CORE |
| index.html | 548 | button |  |  |  |  |  | HISTORY | COMMAND CORE |
| index.html | 549 | textarea | titanContext |  |  |  | Paste long notes, decisions, or a draft answer... |  | COMMAND CORE |
| index.html | 549 | button |  |  |  |  |  | COMPRESS CONTEXT | COMMAND CORE |
| index.html | 549 | button |  |  |  |  |  | REVIEW UNCERTAINTY | COMMAND CORE |
| index.html | 553 | section | view-titan-engineering | titan-engineering |  |  |  |  | COMMAND CORE |
| index.html | 557 | button |  |  |  |  |  | OPEN EXISTING DEVELOPER LAB ↗ | COMMAND CORE |
| index.html | 558 | input | titanApiUrl |  |  |  |  |  | COMMAND CORE |
| index.html | 558 | button |  |  |  |  |  | REVIEW ENDPOINT | COMMAND CORE |
| index.html | 558 | button |  |  |  |  |  | READ PUBLIC JSON/TEXT | COMMAND CORE |
| index.html | 559 | select | titanGithubLang |  |  |  |  | Python + pytestNode + npm | WORKSPACE & KNOWLEDGE |
| index.html | 559 | button |  |  |  |  |  | GENERATE REVIEWABLE YAML | COMMAND CORE |
| index.html | 560 | input | titanTable |  |  |  |  |  | COMMAND CORE |
| index.html | 560 | textarea | titanColumns |  |  |  |  | [{"name":"id","type":"INTEGER","primary":true},{"name":"title","type":"TEXT","required":true},{"name":"done","type":"BOOLEAN"}] | COMMAND CORE |
| index.html | 560 | button |  |  |  |  |  | PREVIEW SQL | WORKSPACE & KNOWLEDGE |
| index.html | 560 | button |  |  |  |  |  | SAVE SCHEMA | COMMAND CORE |
| index.html | 561 | button |  |  |  |  |  | SHOW LOCAL PROCESSES | COMMAND CORE |
| index.html | 562 | input | titanWidgetName |  |  |  |  |  | COMMAND CORE |
| index.html | 562 | select | titanWidgetKind |  |  |  |  | stattextprogresslinktimer | COMMAND CORE |
| index.html | 562 | textarea | titanWidgetConfig |  |  |  |  | {"label":"Local AI","value":"Ready"} | COMMAND CORE |
| index.html | 562 | button |  |  |  |  |  | CREATE WIDGET | COMMAND CORE |
| index.html | 562 | button |  |  |  |  |  | REFRESH | COMMAND CORE |
| index.html | 566 | section | view-titan-devices | titan-devices |  |  |  |  | VISION & DEVICES |
| index.html | 569 | input | titanSerialPort |  |  |  | COM3 |  | VISION & DEVICES |
| index.html | 569 | select | titanSerialCommand |  |  |  |  | PINGSTATUSSTOPLED_ONLED_OFF | VISION & DEVICES |
| index.html | 569 | button |  |  |  |  |  | PREVIEW SERIAL | VISION & DEVICES |
| index.html | 569 | button |  |  |  |  |  | ENABLE BRIDGE | COMMAND CORE |
| index.html | 569 | button |  |  |  |  |  | SEND APPROVED COMMAND | COMMAND CORE |
| index.html | 570 | input | titanNoticeTitle |  |  |  |  |  | COMMAND CORE |
| index.html | 570 | textarea | titanNoticeText |  |  |  |  | Development tests completed. | COMMAND CORE |
| index.html | 570 | button |  |  |  |  |  | QUEUE NOTIFICATION | COMMUNICATIONS |
| index.html | 570 | button |  |  |  |  |  | SHOW FEED | COMMAND CORE |
| index.html | 571 | select | titanMqttTopic |  |  |  |  | jarvis/light/setjarvis/light/brightnessjarvis/room/status | VISION & DEVICES |
| index.html | 571 | input | titanMqttPayload |  |  |  | ON / OFF / 0–100 / GET |  | VISION & DEVICES |
| index.html | 571 | button |  |  |  |  |  | PREVIEW MQTT | VISION & DEVICES |
| index.html | 571 | button |  |  |  |  |  | ENABLE BRIDGE | COMMAND CORE |
| index.html | 571 | button |  |  |  |  |  | SEND APPROVED MESSAGE | COMMUNICATIONS |
| index.html | 575 | section | view-titan-guardian | titan-guardian |  |  |  |  | SYSTEM & GUARDIAN |
| index.html | 578 | textarea | titanInjectionText |  |  |  | Paste a suspicious webpage or document excerpt... |  | COMMAND CORE |
| index.html | 578 | button |  |  |  |  |  | SCAN TEXT | COMMAND CORE |
| index.html | 579 | input | titanPublicKey |  |  |  |  |  | COMMAND CORE |
| index.html | 579 | input | titanKeyId |  |  |  |  |  | COMMAND CORE |
| index.html | 579 | input | titanSignature |  |  |  |  |  | COMMAND CORE |
| index.html | 579 | textarea | titanSignedPayload |  |  |  |  | {"name":"Read notifications","permissions":["notify"]} | COMMUNICATIONS |
| index.html | 579 | button |  |  |  |  |  | TRUST PUBLIC KEY | COMMAND CORE |
| index.html | 579 | button |  |  |  |  |  | VERIFY SIGNATURE | COMMAND CORE |
| index.html | 580 | button |  |  |  |  |  | LOAD NETWORK EVENTS | ANALYTICS |
| index.html | 581 | button |  |  |  |  |  | ENABLE AIRGAP | SYSTEM & GUARDIAN |
| index.html | 581 | button |  |  |  |  |  | DISABLE AIRGAP | SYSTEM & GUARDIAN |
| index.html | 581 | button |  |  |  |  |  | ENTER SAFE MODE | SYSTEM & GUARDIAN |
| index.html | 581 | button |  |  |  |  |  | EXIT SAFE MODE | SYSTEM & GUARDIAN |
| index.html | 582 | input | titanRetentionDays |  |  | number |  |  | COMMAND CORE |
| index.html | 582 | button |  |  |  |  |  | SAVE POLICY | SYSTEM & GUARDIAN |
| index.html | 582 | button |  |  |  |  |  | DELETE EXPIRED RECORDS | COMMAND CORE |
| index.html | 583 | button |  |  |  |  |  | SHOW ACTIVITY | COMMAND CORE |
| index.html | 588 | section | view-apex | apex |  |  |  |  | COMMAND CORE |
| index.html | 589 | button |  |  |  |  |  | RUN REALITY CHECK | COMMAND CORE |
| index.html | 589 | button |  |  |  |  |  | ENTER MISSION AUTOPILOT ↗ | MISSIONS |
| index.html | 591 | button |  |  |  |  |  | ⌘ CODING | COMMAND CORE |
| index.html | 591 | button |  |  |  |  |  | ◇ RESEARCH | WORKSPACE & KNOWLEDGE |
| index.html | 591 | button |  |  |  |  |  | ♫ MEETING | COMMAND CORE |
| index.html | 591 | button |  |  |  |  |  | ◈ MONITOR | COMMAND CORE |
| index.html | 593 | button |  |  |  |  |  | VIEW FULL DIAGNOSTICS ↗ | SYSTEM & GUARDIAN |
| index.html | 594 | button |  |  |  |  |  | SPEAK GREETING | COMMAND CORE |
| index.html | 594 | button |  |  |  |  |  | STOP SPEECH | COMMAND CORE |
| index.html | 597 | section | view-apex-missions | apex-missions |  |  |  |  | MISSIONS |
| index.html | 598 | button |  |  |  |  |  | LEGACY GOAL TRACKER ↗ | COMMAND CORE |
| index.html | 600 | textarea | apexGoal |  |  |  |  | Review my project, identify likely syntax errors, and propose changes for approval. | WORKSPACE & KNOWLEDGE |
| index.html | 600 | textarea | apexCriteria |  |  |  |  | Identify supporting files, present a proposed plan, and verify results before calling the mission complete. | MISSIONS |
| index.html | 600 | button |  |  |  |  |  | PREVIEW MISSION | MISSIONS |
| index.html | 600 | button |  |  |  |  |  | SAVE APPROVED PLAN | MISSIONS |
| index.html | 600 | button |  |  |  |  |  | VIEW SAVED MISSIONS | MISSIONS |
| index.html | 601 | textarea | apexDependencies |  |  |  |  | [{"id":"research","depends":[]},{"id":"design","depends":["research"]},{"id":"review","depends":["design"]}] | WORKSPACE & KNOWLEDGE |
| index.html | 601 | button |  |  |  |  |  | CHECK ORDER / CYCLES | COMMAND CORE |
| index.html | 602 | textarea | apexWorkflowText |  |  |  |  | open notepad then wait 2 seconds then notify Done reviewing | MISSIONS |
| index.html | 602 | button |  |  |  |  |  | COMPILE FOR REVIEW | COMMAND CORE |
| index.html | 602 | button |  |  |  |  |  | STRUCTURE VOICE TASK | MISSIONS |
| index.html | 603 | input | apexExpected |  |  |  |  |  | COMMAND CORE |
| index.html | 603 | input | apexObserved |  |  |  |  |  | COMMAND CORE |
| index.html | 603 | textarea | apexError |  |  |  | Paste the test failure details |  | COMMAND CORE |
| index.html | 603 | button |  |  |  |  |  | PROPOSE SAFE NEXT STEPS | COMMAND CORE |
| index.html | 604 | input | apexFolder |  |  |  | C:\Users\you\Documents\MyProject |  | COMMAND CORE |
| index.html | 604 | input | apexQuestion |  |  |  |  |  | COMMAND CORE |
| index.html | 604 | button |  |  |  |  |  | READ SELECTED PROJECT CONTEXT | WORKSPACE & KNOWLEDGE |
| index.html | 604 | button |  |  |  |  |  | FIND SOURCE EVIDENCE | COMMAND CORE |
| index.html | 607 | section | view-apex-engineering | apex-engineering |  |  |  |  | COMMAND CORE |
| index.html | 608 | button |  |  |  |  |  | COSMOS PAIR PROGRAMMER ↗ | COMMAND CORE |
| index.html | 610 | input | apexEngineeringFolder |  |  |  | C:\Users\you\Documents\Project |  | COMMAND CORE |
| index.html | 610 | button |  |  |  |  |  | BUILD IMPORT GRAPH | COMMAND CORE |
| index.html | 610 | button |  |  |  |  |  | CHECK FOR SYNTAX ISSUES | COMMAND CORE |
| index.html | 611 | input | apexChangedFile |  |  |  |  |  | WORKSPACE & KNOWLEDGE |
| index.html | 611 | button |  |  |  |  |  | FIND AFFECTED MODULES | COMMAND CORE |
| index.html | 611 | button |  |  |  |  |  | OPEN DEPENDENCY DOCTOR ↗ | COMMAND CORE |
| index.html | 612 | input | apexMigrationTarget |  |  |  |  |  | COMMAND CORE |
| index.html | 612 | button |  |  |  |  |  | REVIEW CURRENT MANIFESTS | COMMAND CORE |
| index.html | 613 | button |  |  |  |  |  | RUN PROJECT PREFLIGHT | WORKSPACE & KNOWLEDGE |
| index.html | 613 | button |  |  |  |  |  | CREATE SIGNED-HASH RELEASE ↗ | COMMAND CORE |
| index.html | 614 | input | apexPatchPath |  |  |  | C:\...\main.py |  | COMMAND CORE |
| index.html | 614 | textarea | apexReplacement |  |  |  | Paste the proposed full file content here... |  | COMMAND CORE |
| index.html | 614 | button |  |  |  |  |  | GENERATE UNIFIED DIFF | COMMAND CORE |
| index.html | 615 | input | apexMeetingFile |  |  |  | C:\...\meeting.srt |  | WORKSPACE & KNOWLEDGE |
| index.html | 615 | input | apexMeetingQuery |  |  |  |  |  | COMMAND CORE |
| index.html | 615 | button |  |  |  |  |  | FIND TIMESTAMPS AND EXCERPTS | COMMAND CORE |
| index.html | 616 | button |  |  |  |  |  | REGISTER APPROVED FOLDER | COMMAND CORE |
| index.html | 616 | button |  |  |  |  |  | OPEN FILE WATCHER ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 619 | section | view-apex-vision | apex-vision |  |  |  |  | VISION & DEVICES |
| index.html | 620 | button |  |  |  |  |  | OPEN CAMERA VISION STUDIO ↗ | VISION & DEVICES |
| index.html | 622 | input | apexImageA |  |  |  | C:\...\before.png |  | COMMAND CORE |
| index.html | 622 | input | apexImageB |  |  |  | C:\...\after.png |  | COMMAND CORE |
| index.html | 622 | button |  |  |  |  |  | ANALYZE PIXEL CHANGES | COMMAND CORE |
| index.html | 622 | button |  |  |  |  |  | SUGGEST UI INSPECTION STEPS | COMMAND CORE |
| index.html | 623 | input | apexObjectPath |  |  |  | C:\...\photo.png |  | COMMAND CORE |
| index.html | 623 | input | apexObjectModel |  |  |  |  |  | AI BRAIN |
| index.html | 623 | input | apexObjectPrompt |  |  |  |  |  | AI BRAIN |
| index.html | 623 | button |  |  |  |  |  | ANALYZE IMAGE LOCALLY | COMMAND CORE |
| index.html | 623 | button |  |  |  |  |  | OPEN CAMERA VISION STUDIO | VISION & DEVICES |
| index.html | 624 | button |  |  |  |  |  | OPEN REVIEWABLE PATCH EDITOR ↗ | COMMAND CORE |
| index.html | 627 | section | view-apex-guardian | apex-guardian |  |  |  |  | SYSTEM & GUARDIAN |
| index.html | 628 | button |  |  |  |  |  | REFRESH ALL CAPABILITIES | COMMAND CORE |
| index.html | 630 | button |  |  |  |  |  | CHECK LOCAL DEPENDENCIES | COMMAND CORE |
| index.html | 631 | button |  |  |  |  |  | SHOW PHONE STATUS | COMMUNICATIONS |
| index.html | 631 | button |  |  |  |  |  | REVOKE ALL PAIRINGS | COMMAND CORE |
| index.html | 632 | input | apexModelPath |  |  |  | C:\...\jarvis\models\...\file |  | AI BRAIN |
| index.html | 632 | input | apexExpectedHash |  |  |  | 64 hexadecimal characters |  | COMMAND CORE |
| index.html | 632 | button |  |  |  |  |  | VERIFY FILE HASH | WORKSPACE & KNOWLEDGE |
| index.html | 633 | textarea | apexSettingsOld |  |  |  |  | {"theme":"dark","voice":true} | SYSTEM & GUARDIAN |
| index.html | 633 | textarea | apexSettingsNew |  |  |  |  | {"theme":"dark","voice":true,"language":"English"} | SYSTEM & GUARDIAN |
| index.html | 633 | button |  |  |  |  |  | CHECK MIGRATION RISKS | COMMAND CORE |
| index.html | 634 | textarea | apexLogs |  |  |  | Paste application errors and stack traces (remove secrets first)... |  | COMMAND CORE |
| index.html | 634 | button |  |  |  |  |  | ANALYZE LOCAL LOG TEXT | COMMAND CORE |
| index.html | 634 | button |  |  |  |  |  | ENTER TITAN SAFE MODE ↗ | SYSTEM & GUARDIAN |
| index.html | 635 | button |  |  |  |  |  | TOGGLE CINEMATIC MOTION | COMMAND CORE |
| index.html | 635 | button |  |  |  |  |  | ACCESSIBILITY SETTINGS ↗ | SYSTEM & GUARDIAN |
| index.html | 640 | section | view-eclipse | eclipse |  |  |  |  | COMMAND CORE |
| index.html | 641 | button |  |  |  |  |  | MISSION INTELLIGENCE ↗ | MISSIONS |
| index.html | 641 | button |  |  |  |  |  | SYSTEM INTEGRITY ↗ | COMMAND CORE |
| index.html | 646 | button | ecMotionToggle |  |  |  |  | REDUCE MOTION | COMMAND CORE |
| index.html | 648 | canvas | ecConstellation |  |  |  | Interactive constellation map: click a labeled node to open a JARVIS screen |  | COMMAND CORE |
| index.html | 649 | button |  |  |  |  |  | SPEAK GREETING | COMMAND CORE |
| index.html | 649 | button |  |  |  |  |  | STOP VOICE | COMMAND CORE |
| index.html | 652 | button |  |  |  |  |  | REFRESH ECLIPSE STATUS | COMMAND CORE |
| index.html | 653 | input | ecExplainGoal |  |  |  |  |  | COMMAND CORE |
| index.html | 653 | textarea | ecExplainEvidence |  |  |  |  | [{"source":"Manual review","support":"Observed service diagnostics"}] | SYSTEM & GUARDIAN |
| index.html | 653 | button |  |  |  |  |  | SUMMARIZE REPORTED EVIDENCE | ANALYTICS |
| index.html | 657 | section | view-eclipse-missions | eclipse-missions |  |  |  |  | MISSIONS |
| index.html | 660 | input | ecMissionTitle |  |  |  |  |  | MISSIONS |
| index.html | 660 | textarea | ecMissionTasks |  |  |  |  | [{"title":"Inspect project","depends":[]},{"title":"Review proposed fixes","depends":[1]},{"title":"Verify isolated tests","depends":[2]}] | MISSIONS |
| index.html | 660 | button |  |  |  |  |  | SAVE APPROVED PLAN | MISSIONS |
| index.html | 660 | button |  |  |  |  |  | SHOW SAVED MISSIONS | MISSIONS |
| index.html | 660 | input | ecMissionId |  |  |  | Mission ID from above |  | MISSIONS |
| index.html | 660 | input | ecMissionStep |  |  | number |  |  | MISSIONS |
| index.html | 660 | select | ecMissionState |  |  |  |  | in_progressreviewcompletedpausedfailed | MISSIONS |
| index.html | 660 | input | ecMissionNote |  |  |  | What was actually verified? |  | MISSIONS |
| index.html | 660 | button |  |  |  |  |  | RECORD CHECKPOINT | COMMAND CORE |
| index.html | 660 | button |  |  |  |  |  | REVIEW HISTORY | COMMAND CORE |
| index.html | 661 | input | ecCollabProject |  |  |  |  |  | WORKSPACE & KNOWLEDGE |
| index.html | 661 | select | ecCollabRole |  |  |  |  | plannerresearchercoderreviewertester | MISSIONS |
| index.html | 661 | textarea | ecCollabTask |  |  |  |  | Check acceptance criteria and report what remains unverified. | ANALYTICS |
| index.html | 661 | button |  |  |  |  |  | SAVE REVIEW ASSIGNMENT | COMMAND CORE |
| index.html | 661 | button |  |  |  |  |  | SHOW BOARD | COMMAND CORE |
| index.html | 662 | input | ecAliasPhrase |  |  |  |  |  | COMMAND CORE |
| index.html | 662 | select | ecAliasTarget |  |  |  |  | ECLIPSE MissionsECLIPSE CoreAI ChatDashboardEngineering OracleGuardian | SYSTEM & GUARDIAN |
| index.html | 662 | button |  |  |  |  |  | SAVE NAVIGATION ALIAS | COMMAND CORE |
| index.html | 662 | button |  |  |  |  |  | VIEW ALL | COMMAND CORE |
| index.html | 663 | select | ecMemoryPartition |  |  |  |  | personalcodingstudyworkresearch | WORKSPACE & KNOWLEDGE |
| index.html | 663 | textarea | ecMemoryText |  |  |  | Store an approved note locally... |  | AI BRAIN |
| index.html | 663 | button |  |  |  |  |  | STORE NOTE | COMMAND CORE |
| index.html | 663 | button |  |  |  |  |  | READ COMPARTMENT | COMMAND CORE |
| index.html | 664 | button |  |  |  |  |  | REVIEW TASK ANALYTICS | ANALYTICS |
| index.html | 665 | input | ecDevFolder |  |  |  | C:\Users\You\Projects\myapp |  | COMMAND CORE |
| index.html | 665 | input | ecDevGoal |  |  |  |  |  | COMMAND CORE |
| index.html | 665 | button |  |  |  |  |  | GENERATE LINKED TOOL PLAN | MISSIONS |
| index.html | 669 | section | view-eclipse-desktop | eclipse-desktop |  |  |  |  | COMMAND CORE |
| index.html | 672 | button |  |  |  |  |  | DISCOVER START MENU | COMMAND CORE |
| index.html | 672 | button |  |  |  |  |  | INSPECT VISIBLE WINDOWS | COMMAND CORE |
| index.html | 672 | input | ecAppName |  |  |  | Notepad |  | COMMAND CORE |
| index.html | 672 | button |  |  |  |  |  | LAUNCH DISCOVERED APP | COMMAND CORE |
| index.html | 673 | button |  |  |  |  |  | TOGGLE TRAY CLOSE BEHAVIOR | COMMAND CORE |
| index.html | 674 | button |  |  |  |  |  | READ SYSTEM SNAPSHOT | WORKSPACE & KNOWLEDGE |
| index.html | 675 | button |  |  |  |  |  | OPEN ECLIPSE ACTIVITY | COMMAND CORE |
| index.html | 679 | section | view-eclipse-theater | eclipse-theater |  |  |  |  | COMMAND CORE |
| index.html | 680 | button |  |  |  |  |  | LOAD RECORDED EVENTS | ANALYTICS |
| index.html | 680 | button | ecReplayPlay |  |  |  |  | PLAY TIMELINE | ANALYTICS |
| index.html | 680 | button | ecReplayPause |  |  |  |  | PAUSE | COMMAND CORE |
| index.html | 681 | input | ecReplaySlider |  |  | range | Replay timeline position |  | COMMAND CORE |
| index.html | 682 | button |  |  |  |  |  | RETURN TO FUSION REACTOR ↗ | COMMAND CORE |
| index.html | 685 | section | view-eclipse-guardian | eclipse-guardian |  |  |  |  | SYSTEM & GUARDIAN |
| index.html | 688 | button |  |  |  |  |  | RUN LOCAL TEST CASES | COMMAND CORE |
| index.html | 689 | input | ecPluginName |  |  |  |  |  | SYSTEM & GUARDIAN |
| index.html | 689 | input | ecPluginReason |  |  |  |  |  | SYSTEM & GUARDIAN |
| index.html | 689 | button |  |  |  |  |  | RECORD FAILURE | COMMAND CORE |
| index.html | 689 | button |  |  |  |  |  | LIST EXTENSIONS | COMMAND CORE |
| index.html | 689 | button |  |  |  |  |  | RELEASE AFTER REVIEW | COMMAND CORE |
| index.html | 690 | input | ecUpdatePath |  |  |  | C:\Downloads\jarvis-update.zip |  | SYSTEM & GUARDIAN |
| index.html | 690 | textarea | ecUpdateSignature |  |  |  |  |  | SYSTEM & GUARDIAN |
| index.html | 690 | textarea | ecUpdatePublicKey |  |  |  |  |  | SYSTEM & GUARDIAN |
| index.html | 690 | button |  |  |  |  |  | VERIFY & STAGE UPDATE | SYSTEM & GUARDIAN |
| index.html | 691 | textarea | ecLogs |  |  |  | Paste diagnostic logs... secrets are redacted by the backend |  | COMMAND CORE |
| index.html | 691 | button |  |  |  |  |  | ANALYZE ERROR SIGNATURES | COMMAND CORE |
| index.html | 691 | button |  |  |  |  |  | EXPORT SANITIZED SUPPORT ZIP | COMMAND CORE |
| index.html | 692 | select | ecPermissionCapability |  |  |  |  | filescameramicrophonescreenautomationnetworkagentextensionsupdates | COMMUNICATIONS |
| index.html | 692 | select | ecPermissionDecision |  |  |  |  | approveddeniedrevoked | SYSTEM & GUARDIAN |
| index.html | 692 | input | ecPermissionScope |  |  |  | One-time camera preview |  | SYSTEM & GUARDIAN |
| index.html | 692 | button |  |  |  |  |  | RECORD PERMISSION INTENT | SYSTEM & GUARDIAN |
| index.html | 692 | button |  |  |  |  |  | REVIEW RECEIPTS | COMMAND CORE |
| index.html | 693 | input | ecWheelFolder |  |  |  | C:\Users\You\Downloads\wheels |  | COMMAND CORE |
| index.html | 693 | button |  |  |  |  |  | CREATE OFFLINE WHEEL PACK | COMMAND CORE |
| index.html | 694 | button |  |  |  |  |  | RUN NONINVASIVE HEALTH CHECKS | SYSTEM & GUARDIAN |
| index.html | 694 | button |  |  |  |  |  | OPEN EXISTING REALITY GUARDIAN ↗ | SYSTEM & GUARDIAN |
| index.html | 698 | div | view-settings | settings |  |  |  |  | SYSTEM & GUARDIAN |
| index.html | 698 | button |  |  |  |  | Electric cyan |  | COMMAND CORE |
| index.html | 698 | button |  |  |  |  | Deep violet |  | COMMAND CORE |
| index.html | 698 | button |  |  |  |  | Emerald |  | COMMAND CORE |
| index.html | 698 | button |  |  |  |  | Amber |  | COMMAND CORE |
| index.html | 698 | button |  |  |  |  | Crimson |  | COMMAND CORE |
| index.html | 698 | button |  |  |  |  | Ice white |  | COMMAND CORE |
| index.html | 698 | button | motionToggle |  |  |  | Toggle animation |  | COMMAND CORE |
| index.html | 698 | button | voiceToggle |  |  |  | Toggle spoken replies |  | COMMAND CORE |
| index.html | 698 | button | stopSpeech |  |  |  |  | ■ STOP CURRENT SPEECH | COMMAND CORE |
| index.html | 698 | input | nx-glow |  |  | range |  |  | COMMAND CORE |
| index.html | 698 | input | nx-zoom |  |  | range |  |  | COMMAND CORE |
| index.html | 698 | button | checkNow |  |  |  |  | RECHECK CONNECTION | COMMAND CORE |
| index.html | 699 | section | view-horizon | horizon |  |  |  |  | COMMAND CORE |
| index.html | 700 | button |  |  |  | button |  | DAILY BRIEFING | COMMAND CORE |
| index.html | 700 | button |  |  |  | button |  | SYSTEM CHECK | COMMAND CORE |
| index.html | 701 | button |  |  |  | button |  | SPEAK STATUS | COMMAND CORE |
| index.html | 701 | button |  |  |  | button |  | TOGGLE MOTION | COMMAND CORE |
| index.html | 701 | button |  |  |  | button |  | FOCUS COCKPIT | COMMAND CORE |
| index.html | 701 | button |  |  |  | button |  | BUILD BRIEFING | COMMAND CORE |
| index.html | 701 | input | hzNotifTitle |  |  | text |  |  | COMMAND CORE |
| index.html | 701 | input | hzNotifBody |  |  | text |  |  | COMMAND CORE |
| index.html | 701 | select | hzNotifUrgency |  |  |  |  | LowNormalCritical | COMMAND CORE |
| index.html | 701 | input | hzAckId |  |  | text | Copy ID from the inbox below |  | COMMAND CORE |
| index.html | 701 | button |  |  |  | button |  | ADD WITH APPROVAL | COMMAND CORE |
| index.html | 701 | button |  |  |  | button |  | VIEW INBOX | COMMAND CORE |
| index.html | 701 | button |  |  |  | button |  | ACKNOWLEDGE | WORKSPACE & KNOWLEDGE |
| index.html | 701 | button |  |  |  | button |  | RECORD LAYOUT | COMMAND CORE |
| index.html | 701 | button |  |  |  | button |  | RESET LAYOUT | COMMAND CORE |
| index.html | 701 | button |  |  |  | button |  | ◈ CONTENT STUDIO | COMMAND CORE |
| index.html | 701 | button |  |  |  | button |  | ⌘ DEVICE LINK | VISION & DEVICES |
| index.html | 701 | button |  |  |  | button |  | ◷ MEMORY TIME MACHINE | AI BRAIN |
| index.html | 701 | button |  |  |  | button |  | ✧ QUALITY LAB | COMMAND CORE |
| index.html | 702 | section | view-horizon-studio | horizon-studio |  |  |  |  | COMMAND CORE |
| index.html | 703 | button |  |  |  | button |  | DAILY BRIEFING | COMMAND CORE |
| index.html | 703 | button |  |  |  | button |  | SYSTEM CHECK | COMMAND CORE |
| index.html | 704 | input | hzMediaPath |  |  | text | C:\Users\...\Videos\demo.mp4 |  | COMMAND CORE |
| index.html | 704 | input | hzClipStart |  |  | number |  |  | COMMAND CORE |
| index.html | 704 | input | hzClipDuration |  |  | number |  |  | COMMAND CORE |
| index.html | 704 | button |  |  |  | button |  | ANALYZE | COMMAND CORE |
| index.html | 704 | button |  |  |  | button |  | EXPORT CLIP | COMMAND CORE |
| index.html | 704 | button |  |  |  | button |  | OFFLINE CAPTIONS | COMMAND CORE |
| index.html | 704 | input | hzDocLeft |  |  | text |  |  | COMMAND CORE |
| index.html | 704 | input | hzDocRight |  |  | text |  |  | COMMAND CORE |
| index.html | 704 | button |  |  |  | button |  | COMPARE VERSIONS | COMMAND CORE |
| index.html | 704 | input | hzEventTitle |  |  | text |  |  | ANALYTICS |
| index.html | 704 | input | hzEventStart |  |  | text |  |  | ANALYTICS |
| index.html | 704 | input | hzEventMinutes |  |  | number |  |  | ANALYTICS |
| index.html | 704 | input | hzEmailRecipient |  |  | text |  |  | COMMUNICATIONS |
| index.html | 704 | button |  |  |  | button |  | EXPORT .ICS | COMMAND CORE |
| index.html | 704 | button |  |  |  | button |  | DRAFT EMAIL | COMMUNICATIONS |
| index.html | 704 | input | hzContentTopic |  |  | text |  |  | COMMAND CORE |
| index.html | 704 | select | hzContentFormat |  |  |  |  | Social PostShort Video ScriptPresentation OutlineThumbnail Brief | COMMAND CORE |
| index.html | 704 | button |  |  |  | button |  | CREATE DRAFT | COMMAND CORE |
| index.html | 704 | input | hzLessonTopic |  |  | text |  |  | COMMAND CORE |
| index.html | 704 | input | hzLessonMinutes |  |  | number |  |  | COMMAND CORE |
| index.html | 704 | input | hzLessonScore |  |  | number |  |  | COMMAND CORE |
| index.html | 704 | select | hzLessonLanguage |  |  |  |  | PythonJavaJavaScript | COMMAND CORE |
| index.html | 704 | button |  |  |  | button |  | SAVE SESSION | COMMAND CORE |
| index.html | 704 | button |  |  |  | button |  | PROGRESS | COMMAND CORE |
| index.html | 704 | button |  |  |  | button |  | NEW EXERCISE | COMMAND CORE |
| index.html | 704 | input | hzWebsite |  |  | text |  |  | COMMAND CORE |
| index.html | 704 | button |  |  |  | button |  | CHECK WITH APPROVAL | COMMAND CORE |
| index.html | 704 | button |  |  |  | button |  | HISTORY | COMMAND CORE |
| index.html | 705 | section | view-horizon-devices | horizon-devices |  |  |  |  | VISION & DEVICES |
| index.html | 706 | button |  |  |  | button |  | DAILY BRIEFING | COMMAND CORE |
| index.html | 706 | button |  |  |  | button |  | SYSTEM CHECK | COMMAND CORE |
| index.html | 707 | button |  |  |  | button |  | ENABLE CAMERA | VISION & DEVICES |
| index.html | 707 | button |  |  |  | button |  | STOP CAMERA | VISION & DEVICES |
| index.html | 707 | button |  |  |  | button |  | ENABLE GAMEPAD | VISION & DEVICES |
| index.html | 707 | button |  |  |  | button |  | STOP CONTROLLER | COMMAND CORE |
| index.html | 707 | textarea | hzTransferFiles |  |  |  |  |  | WORKSPACE & KNOWLEDGE |
| index.html | 707 | input | hzTransferPass |  |  | password |  |  | COMMAND CORE |
| index.html | 707 | input | hzDecryptPath |  |  | text |  |  | COMMAND CORE |
| index.html | 707 | button |  |  |  | button |  | ENCRYPT PACKAGE | COMMAND CORE |
| index.html | 707 | button |  |  |  | button |  | DECRYPT TO STAGING | COMMAND CORE |
| index.html | 707 | input | hzStorageFolder |  |  | text |  |  | AI BRAIN |
| index.html | 707 | input | hzStorageMin |  |  | number |  |  | AI BRAIN |
| index.html | 707 | button |  |  |  | button |  | SCAN FILES | WORKSPACE & KNOWLEDGE |
| index.html | 707 | button |  |  |  | button |  | REFRESH SOCKET SNAPSHOT | WORKSPACE & KNOWLEDGE |
| index.html | 708 | section | view-horizon-archive | horizon-archive |  |  |  |  | COMMAND CORE |
| index.html | 709 | button |  |  |  | button |  | DAILY BRIEFING | COMMAND CORE |
| index.html | 709 | button |  |  |  | button |  | SYSTEM CHECK | COMMAND CORE |
| index.html | 710 | button |  |  |  | button |  | LOAD TIMELINE | ANALYTICS |
| index.html | 710 | button |  |  |  | button |  | SAMPLE NOW | COMMAND CORE |
| index.html | 710 | button |  |  |  | button |  | HISTORY | COMMAND CORE |
| index.html | 710 | input | hzAvatarHue |  |  | range |  |  | COMMAND CORE |
| index.html | 710 | select | hzAvatarStyle |  |  |  |  | SentinelOrbitalCyber Mask | COMMAND CORE |
| index.html | 710 | button |  |  |  | button |  | SAVE APPEARANCE | COMMAND CORE |
| index.html | 710 | button |  |  |  | button |  | VOICE PREVIEW | COMMAND CORE |
| index.html | 710 | button |  |  |  | button |  | SAVE SNAPSHOT | WORKSPACE & KNOWLEDGE |
| index.html | 711 | section | view-horizon-lab | horizon-lab |  |  |  |  | COMMAND CORE |
| index.html | 712 | button |  |  |  | button |  | DAILY BRIEFING | COMMAND CORE |
| index.html | 712 | button |  |  |  | button |  | SYSTEM CHECK | COMMAND CORE |
| index.html | 713 | input | hzEvalModel |  |  | text |  |  | AI BRAIN |
| index.html | 713 | textarea | hzEvalPrompt |  |  |  |  | What is 2+2? | AI BRAIN |
| index.html | 713 | input | hzEvalExpected |  |  | text |  |  | COMMAND CORE |
| index.html | 713 | button |  |  |  | button |  | DISCOVER MODELS | AI BRAIN |
| index.html | 713 | button |  |  |  | button |  | RUN BENCHMARK | ANALYTICS |
| index.html | 713 | button |  |  |  | button |  | HISTORY | COMMAND CORE |
| index.html | 713 | button |  |  |  | button |  | RUN SAFE DRILL | COMMAND CORE |
| index.html | 713 | input | hzSkillPath |  |  | text |  |  | COMMAND CORE |
| index.html | 713 | button |  |  |  | button |  | INSPECT SKILL | COMMAND CORE |
| index.html | 713 | input | hzAuditPath |  |  | text |  |  | ANALYTICS |
| index.html | 713 | button |  |  |  | button |  | INSPECT HTML | COMMAND CORE |
| index.html | 713 | button |  |  |  | button |  | CHECK DEPENDENCIES | COMMAND CORE |
| index.html | 713 | button |  |  |  | button |  | VIEW BUILD INSTRUCTIONS | COMMAND CORE |
| index.html | 715 | section | view-nebula | nebula |  |  |  |  | COMMAND CORE |
| index.html | 716 | button |  |  |  |  |  | LIVE CORE STATUS | COMMAND CORE |
| index.html | 716 | button |  |  |  |  |  | PRODUCTION READINESS | SYSTEM & GUARDIAN |
| index.html | 718 | button |  |  |  |  |  | TOGGLE ANIMATION | COMMAND CORE |
| index.html | 718 | button |  |  |  |  |  | CHECK LIVE HEALTH | SYSTEM & GUARDIAN |
| index.html | 718 | button |  |  |  |  |  | MISSION UNIVERSE | MISSIONS |
| index.html | 719 | button |  |  |  |  |  | SPEAK STATUS | COMMAND CORE |
| index.html | 719 | button |  |  |  |  |  | CHANGE AVATAR STYLE | COMMAND CORE |
| index.html | 720 | button |  |  |  |  |  | REFRESH MISSIONS | MISSIONS |
| index.html | 720 | button |  |  |  |  |  | OPEN TASK EXECUTOR | MISSIONS |
| index.html | 721 | button |  |  |  |  |  | ◈ MISSION ENGINE | MISSIONS |
| index.html | 721 | button |  |  |  |  |  | ⌘ DESKTOP AND BROWSER | COMMAND CORE |
| index.html | 721 | button |  |  |  |  |  | ⬡ CONNECTED WORLD | COMMAND CORE |
| index.html | 721 | button |  |  |  |  |  | ⬖ TRUST AND READINESS | SYSTEM & GUARDIAN |
| index.html | 721 | button |  |  |  |  |  | ✧ CREATIVE STUDIO | COMMAND CORE |
| index.html | 721 | button |  |  |  |  |  | ⚒ CODE WORKSHOP | WORKSPACE & KNOWLEDGE |
| index.html | 724 | section | view-nebula-missions | nebula-missions |  |  |  |  | MISSIONS |
| index.html | 725 | button |  |  |  |  |  | REFRESH | COMMAND CORE |
| index.html | 727 | input | nbMissionName |  |  |  |  |  | MISSIONS |
| index.html | 727 | textarea | nbMissionSteps |  |  |  |  | [{"kind":"system_check"},{"kind":"network_summary"},{"kind":"notification_list"}] | COMMUNICATIONS |
| index.html | 727 | button |  |  |  |  |  | PREVIEW SAFE PLAN | MISSIONS |
| index.html | 727 | button |  |  |  |  |  | CREATE AFTER REVIEW | COMMAND CORE |
| index.html | 728 | input | nbMissionId |  |  |  | Paste mission ID |  | MISSIONS |
| index.html | 728 | input | nbMissionIndex |  |  | number |  |  | MISSIONS |
| index.html | 728 | button |  |  |  |  |  | RUN ONE APPROVED STEP | COMMAND CORE |
| index.html | 728 | button |  |  |  |  |  | SHOW VERIFICATION TRACE | COMMAND CORE |
| index.html | 729 | button |  |  |  |  |  | LIST SAVED MISSIONS | MISSIONS |
| index.html | 730 | button |  |  |  |  |  | PAIR PROGRAMMER | COMMAND CORE |
| index.html | 730 | button |  |  |  |  |  | ISOLATED TESTING | COMMAND CORE |
| index.html | 730 | button |  |  |  |  |  | PROJECT ANALYSIS | WORKSPACE & KNOWLEDGE |
| index.html | 730 | button |  |  |  |  |  | PERSISTENT CHECKPOINTS | COMMAND CORE |
| index.html | 733 | section | view-nebula-tools | nebula-tools |  |  |  |  | COMMAND CORE |
| index.html | 734 | button |  |  |  |  |  | SECURITY STATUS | SYSTEM & GUARDIAN |
| index.html | 736 | input | nbWebUrl |  |  | url | https://example.org/ |  | COMMAND CORE |
| index.html | 736 | button |  |  |  |  |  | INSPECT LIVE PAGE | COMMAND CORE |
| index.html | 737 | input | nbWebSelector |  |  |  |  |  | COMMAND CORE |
| index.html | 737 | input | nbWebText |  |  |  | Search text |  | COMMAND CORE |
| index.html | 737 | button |  |  |  |  |  | CHECK SELECTOR PLAN | MISSIONS |
| index.html | 737 | textarea | nbBrowserActions |  |  |  |  | [{"type":"fill","selector":"input[name=q]","text":"JARVIS"}] | COMMAND CORE |
| index.html | 737 | button |  |  |  |  |  | APPROVE PUBLIC-SITE INTERACTION | COMMAND CORE |
| index.html | 738 | button |  |  |  |  |  | DISCOVER WINDOWS | COMMAND CORE |
| index.html | 738 | input | nbWindowHandle |  |  | number | From discovered windows |  | COMMAND CORE |
| index.html | 738 | input | nbControlTitle |  |  |  | Visible button label |  | COMMAND CORE |
| index.html | 738 | button |  |  |  |  |  | CONFIRM AND INVOKE BUTTON | COMMAND CORE |
| index.html | 739 | input | nbAppName |  |  |  |  |  | COMMAND CORE |
| index.html | 739 | button |  |  |  |  |  | GENERATE STATIC TASK APP | MISSIONS |
| index.html | 739 | textarea | nbAiRequirements |  |  |  | Add a delete button to each task and show a total task count. |  | COMMAND CORE |
| index.html | 739 | button |  |  |  |  |  | LOCAL AI: PREVIEW SOURCE | COMMAND CORE |
| index.html | 739 | button |  |  |  |  |  | CREATE REVIEWED AI APP | COMMAND CORE |
| index.html | 740 | input | nbCodePath |  |  |  | C:\Users\...\Documents\project\app.py |  | WORKSPACE & KNOWLEDGE |
| index.html | 740 | button |  |  |  |  |  | INSPECT SYNTAX & RISKS | COMMAND CORE |
| index.html | 740 | button |  |  |  |  |  | PREVIEW AI CHANGE AND ROLLBACK | COMMAND CORE |
| index.html | 743 | section | view-nebula-connect | nebula-connect |  |  |  |  | COMMAND CORE |
| index.html | 744 | button |  |  |  |  |  | CHANNEL STATUS | COMMAND CORE |
| index.html | 746 | input | nbMediaPath |  |  |  | Full path to transcript |  | COMMAND CORE |
| index.html | 746 | input | nbMediaQuery |  |  |  | Project deadline |  | COMMAND CORE |
| index.html | 746 | button |  |  |  |  |  | INDEX WITH CONSENT | COMMAND CORE |
| index.html | 746 | button |  |  |  |  |  | SEARCH TIMESTAMPS | WORKSPACE & KNOWLEDGE |
| index.html | 746 | button |  |  |  |  |  | CAPTIONS AND CLIPS | COMMAND CORE |
| index.html | 747 | input | nbDocPath |  |  |  | Full path |  | COMMAND CORE |
| index.html | 747 | input | nbDocFind |  |  |  | Old heading |  | COMMAND CORE |
| index.html | 747 | input | nbDocReplacement |  |  |  | New heading |  | COMMAND CORE |
| index.html | 747 | button |  |  |  |  |  | PREVIEW MATCHES | COMMAND CORE |
| index.html | 747 | button |  |  |  |  |  | EXPORT APPROVED COPY | COMMAND CORE |
| index.html | 748 | button |  |  |  |  |  | LOCAL CHANNEL STATUS | COMMAND CORE |
| index.html | 748 | button |  |  |  |  |  | EMAIL AND CALENDAR DRAFTS | COMMUNICATIONS |
| index.html | 748 | button |  |  |  |  |  | EXISTING PHONE BRIDGE | COMMUNICATIONS |
| index.html | 749 | input | nbSceneName |  |  |  |  |  | COMMAND CORE |
| index.html | 749 | input | nbSceneTopic |  |  |  |  |  | COMMAND CORE |
| index.html | 749 | input | nbScenePayload |  |  |  |  |  | COMMAND CORE |
| index.html | 749 | button |  |  |  |  |  | PREVIEW MQTT | VISION & DEVICES |
| index.html | 749 | button |  |  |  |  |  | CONFIRM AND PUBLISH | COMMAND CORE |
| index.html | 750 | button |  |  |  |  |  | ENCRYPTED FILE TRANSFER | WORKSPACE & KNOWLEDGE |
| index.html | 750 | button |  |  |  |  |  | PHONE SAFETY STATUS | COMMUNICATIONS |
| index.html | 750 | button |  |  |  |  |  | VOICE AUTH STATUS | SYSTEM & GUARDIAN |
| index.html | 750 | button |  |  |  |  |  | DEVICE FOUNDATIONS | VISION & DEVICES |
| index.html | 753 | section | view-nebula-guard | nebula-guard |  |  |  |  | SYSTEM & GUARDIAN |
| index.html | 754 | button |  |  |  |  |  | REFRESH HEALTH | SYSTEM & GUARDIAN |
| index.html | 756 | button |  |  |  |  |  | RUN REALITY CHECKS | COMMAND CORE |
| index.html | 756 | button |  |  |  |  |  | INTEGRATION TEST PLAN | MISSIONS |
| index.html | 757 | button |  |  |  |  |  | CURATED INTEGRATIONS | COMMAND CORE |
| index.html | 757 | button |  |  |  |  |  | EXISTING PROMPT FILTER | AI BRAIN |
| index.html | 757 | textarea | nbPluginManifest |  |  |  |  | {"name":"My Local Widget","permissions":["local_files"]} | SYSTEM & GUARDIAN |
| index.html | 757 | button |  |  |  |  |  | CHECK PERMISSIONS | SYSTEM & GUARDIAN |
| index.html | 758 | button |  |  |  |  |  | SHOW INSTALLER RECIPE | COMMAND CORE |
| index.html | 758 | button |  |  |  |  |  | HARDWARE TEST CHECKLIST | MISSIONS |
| index.html | 759 | button |  |  |  |  |  | VIEW AUDIT ACTIVITY | ANALYTICS |
| index.html | 759 | button |  |  |  |  |  | REVIEW PERMISSION RECEIPTS | SYSTEM & GUARDIAN |
| index.html | 759 | button |  |  |  |  |  | RECOVERY AND AIRGAP | SYSTEM & GUARDIAN |
| index.html | 763 | section | view-infinity-core | infinity-core |  |  |  |  | COMMAND CORE |
| index.html | 764 | button |  |  |  |  |  | REFRESH LIVE SYSTEM | COMMAND CORE |
| index.html | 766 | button |  |  |  |  |  | TOGGLE REACTOR EFFECTS | COMMAND CORE |
| index.html | 766 | button |  |  |  |  |  | VOICE TEST | COMMAND CORE |
| index.html | 766 | button |  |  |  |  |  | MISSION DATABASE | MISSIONS |
| index.html | 766 | button |  |  |  |  |  | TRUST ENGINE | COMMAND CORE |
| index.html | 767 | button |  |  |  |  |  | CHANGE APPEARANCE | COMMAND CORE |
| index.html | 767 | button |  |  |  |  |  | SPEAK | COMMAND CORE |
| index.html | 769 | button |  |  |  |  |  | READ LIVE METRICS | ANALYTICS |
| index.html | 769 | button |  |  |  |  |  | REALITY CHECK | COMMAND CORE |
| index.html | 770 | button |  |  |  |  |  | PHONE STATUS | COMMUNICATIONS |
| index.html | 770 | button |  |  |  |  |  | TRANSFER CENTER | COMMAND CORE |
| index.html | 771 | button |  |  |  |  |  | ◈ MISSION INTELLIGENCE | MISSIONS |
| index.html | 771 | button |  |  |  |  |  | ⌘ WORKSPACE & AUTOMATION | WORKSPACE & KNOWLEDGE |
| index.html | 771 | button |  |  |  |  |  | ✧ CONNECTED PHYSICAL WORLD | COMMAND CORE |
| index.html | 771 | button |  |  |  |  |  | ⬡ TRUST & RECOVERY | COMMAND CORE |
| index.html | 771 | button |  |  |  |  |  | ↳ PREVIOUS NEBULA MODULES | COMMAND CORE |
| index.html | 774 | section | view-infinity-missions | infinity-missions |  |  |  |  | MISSIONS |
| index.html | 775 | button |  |  |  |  |  | LOAD GOALS | COMMAND CORE |
| index.html | 777 | input | icGoalTitle |  |  |  |  |  | COMMAND CORE |
| index.html | 777 | textarea | icGoalCriteria |  |  |  |  | A working index.html exists The README describes how to run it Project files have been reviewed | WORKSPACE & KNOWLEDGE |
| index.html | 779 | button |  |  |  |  |  | CREATE WITH APPROVAL | COMMAND CORE |
| index.html | 779 | button |  |  |  |  |  | LIST SAVED GOALS | COMMAND CORE |
| index.html | 779 | select | icStage |  |  |  |  | requirementsimplementationtestingdocumentationrelease | WORKSPACE & KNOWLEDGE |
| index.html | 779 | select | icStageState |  |  |  |  | in_progresscompleteblockedpending | COMMAND CORE |
| index.html | 779 | button |  |  |  |  |  | REVIEW AND UPDATE STAGE | SYSTEM & GUARDIAN |
| index.html | 780 | input | icGoalId |  |  |  | ID from created goal |  | COMMAND CORE |
| index.html | 780 | input | icCheckCriterion |  |  |  | A working index.html exists |  | COMMAND CORE |
| index.html | 780 | select | icCheckKind |  |  |  |  | File exists + SHA-256File matches expected hashFile contains textUser-attested test result | WORKSPACE & KNOWLEDGE |
| index.html | 780 | input | icCheckPath |  |  |  | C:\Users\...\Documents\project\index.html |  | COMMAND CORE |
| index.html | 780 | input | icCheckExpected |  |  |  |  |  | COMMAND CORE |
| index.html | 780 | button |  |  |  |  |  | VERIFY AND RECORD | COMMAND CORE |
| index.html | 780 | button |  |  |  |  |  | VIEW CHECKS | COMMAND CORE |
| index.html | 781 | textarea | icCouncilPrompt |  |  |  | Compare two implementation approaches |  | AI BRAIN |
| index.html | 781 | input | icCouncilModels |  |  |  | qwen2.5:7b, llama3.2:3b |  | AI BRAIN |
| index.html | 781 | button |  |  |  |  |  | ASK MODEL COUNCIL | AI BRAIN |
| index.html | 781 | button |  |  |  |  |  | MODEL DISCOVERY | AI BRAIN |
| index.html | 782 | textarea | icResearchQuestion |  |  |  |  | What is the latest research on local speech recognition quality? | WORKSPACE & KNOWLEDGE |
| index.html | 782 | button |  |  |  |  |  | RESEARCH WITH SOURCES | WORKSPACE & KNOWLEDGE |
| index.html | 783 | textarea | icVoiceText |  |  |  |  | Open calculator then wait 2 seconds then notify review complete | COMMAND CORE |
| index.html | 783 | button |  |  |  |  |  | PREVIEW WORKFLOW | MISSIONS |
| index.html | 783 | button |  |  |  |  |  | FIND SAVED MACRO | COMMAND CORE |
| index.html | 783 | input | icMacroPhrase |  |  |  |  |  | COMMAND CORE |
| index.html | 783 | textarea | icMacroSteps |  |  |  |  | [{"action":"status"},{"action":"open_screen","view":"productivity"}] | COMMAND CORE |
| index.html | 783 | button |  |  |  |  |  | SAVE REVIEWED MACRO | COMMAND CORE |
| index.html | 783 | button |  |  |  |  |  | LIST MACROS | COMMAND CORE |
| index.html | 784 | input | icSkillName |  |  |  |  |  | COMMAND CORE |
| index.html | 784 | textarea | icSkillExamples |  |  |  |  | [{"phrase":"explain this Java code","label":"coding"},{"phrase":"help me solve a programming problem","label":"coding"}] | WORKSPACE & KNOWLEDGE |
| index.html | 784 | button |  |  |  |  |  | SAVE EXAMPLES | COMMAND CORE |
| index.html | 784 | button |  |  |  |  |  | TEST INTENT | COMMAND CORE |
| index.html | 785 | button |  |  |  |  |  | LOAD ACTION RESULTS | COMMAND CORE |
| index.html | 785 | button |  |  |  |  |  | OLDER MISSION REPLAY | MISSIONS |
| index.html | 788 | section | view-infinity-workspace | infinity-workspace |  |  |  |  | WORKSPACE & KNOWLEDGE |
| index.html | 789 | button |  |  |  |  |  | OPEN APPROVED PC TOOLS | COMMAND CORE |
| index.html | 791 | input | icFolder |  |  |  | C:\Users\...\Documents\YourProject |  | COMMAND CORE |
| index.html | 791 | input | icSearch |  |  |  |  |  | WORKSPACE & KNOWLEDGE |
| index.html | 791 | button |  |  |  |  |  | SEMANTIC FILE SEARCH | WORKSPACE & KNOWLEDGE |
| index.html | 791 | button |  |  |  |  |  | CONTEXTUAL SUGGESTIONS | COMMAND CORE |
| index.html | 791 | button |  |  |  |  |  | PROJECT PROGRESS | WORKSPACE & KNOWLEDGE |
| index.html | 792 | input | icBrowserUrl |  |  |  |  |  | COMMAND CORE |
| index.html | 792 | textarea | icBrowserActions |  |  |  |  | [{"type":"click","selector":"button.learn-more"}] | COMMAND CORE |
| index.html | 792 | button |  |  |  |  |  | REVIEW ACTION PLAN | MISSIONS |
| index.html | 792 | button |  |  |  |  |  | OPEN RESTRICTED BROWSER EXECUTOR | COMMAND CORE |
| index.html | 793 | button |  |  |  |  |  | CHECK CURRENT CLIPBOARD | COMMAND CORE |
| index.html | 793 | button |  |  |  |  |  | VIEW SAVED SAFE ENTRIES | COMMAND CORE |
| index.html | 793 | button |  |  |  |  |  | CLEAR SESSION HISTORY | COMMAND CORE |
| index.html | 794 | input | icTimerLabel |  |  |  |  |  | COMMAND CORE |
| index.html | 794 | input | icTimerDue |  |  |  | 2026-11-20T10:00:00+05:30 |  | COMMAND CORE |
| index.html | 794 | input | icTimerId |  |  |  | From due reminders |  | COMMAND CORE |
| index.html | 794 | button |  |  |  |  |  | SAVE REMINDER | MISSIONS |
| index.html | 794 | button |  |  |  |  |  | CHECK DUE | COMMAND CORE |
| index.html | 794 | button |  |  |  |  |  | ACKNOWLEDGE | WORKSPACE & KNOWLEDGE |
| index.html | 795 | select | icWinAction |  |  |  |  | Arrange JARVIS windowsSet volume (review)Select audio output (review)Display info (review) | COMMAND CORE |
| index.html | 795 | button |  |  |  |  |  | SHOW ACTION BOUNDARIES | COMMAND CORE |
| index.html | 795 | button |  |  |  |  |  | EXISTING WIN UIA TOOLS | COMMAND CORE |
| index.html | 795 | button |  |  |  |  |  | APPLICATION DISCOVERY | COMMAND CORE |
| index.html | 796 | textarea | icFaultText |  |  |  | Paste a log without passwords or tokens |  | COMMAND CORE |
| index.html | 796 | button |  |  |  |  |  | ANALYZE LOG | COMMAND CORE |
| index.html | 796 | button |  |  |  |  |  | INCIDENT CENTER | COMMAND CORE |
| index.html | 799 | section | view-infinity-devices | infinity-devices |  |  |  |  | VISION & DEVICES |
| index.html | 800 | button |  |  |  |  |  | DEVICE STATUS | VISION & DEVICES |
| index.html | 802 | input | icEntity |  |  |  |  |  | COMMAND CORE |
| index.html | 802 | select | icHomeAction |  |  |  |  | Turn onTurn off | COMMAND CORE |
| index.html | 802 | button |  |  |  |  |  | PREVIEW DEVICE ACTION | VISION & DEVICES |
| index.html | 802 | button |  |  |  |  |  | CONFIRM AND SEND | COMMAND CORE |
| index.html | 803 | textarea | icRobotProgram |  |  |  |  | [{"mode":"digital","pin":13,"value":1},{"mode":"wait","ms":500},{"mode":"pwm","pin":9,"value":128},{"mode":"digital","pin":13,"value":0}] | WORKSPACE & KNOWLEDGE |
| index.html | 803 | button |  |  |  |  |  | RUN SAFE SIMULATION | COMMAND CORE |
| index.html | 803 | button |  |  |  |  |  | HARDWARE FOUNDATIONS | COMMAND CORE |
| index.html | 804 | button |  |  |  |  |  | DISPLAY PAIRING STATUS | COMMAND CORE |
| index.html | 804 | button |  |  |  |  |  | PHONE COMPANION CAPABILITIES | COMMUNICATIONS |
| index.html | 804 | button |  |  |  |  |  | PAIR PHONE | COMMUNICATIONS |
| index.html | 805 | button |  |  |  |  |  | NEURAL UNIVERSE | COMMAND CORE |
| index.html | 805 | button |  |  |  |  |  | 3D WORKSPACE | WORKSPACE & KNOWLEDGE |
| index.html | 805 | button |  |  |  |  |  | DESKTOP OVERLAY | COMMAND CORE |
| index.html | 808 | section | view-infinity-guardian | infinity-guardian |  |  |  |  | SYSTEM & GUARDIAN |
| index.html | 809 | button |  |  |  |  |  | RUN REALITY CHECK | COMMAND CORE |
| index.html | 811 | textarea | icPermissionsPlan |  |  |  |  | [{"action":"read_file"},{"action":"write_file"},{"action":"browser"}] | SYSTEM & GUARDIAN |
| index.html | 811 | button |  |  |  |  |  | PREVIEW PERMISSIONS | SYSTEM & GUARDIAN |
| index.html | 811 | textarea | icThreatText |  |  |  | Paste suspicious instructions for inspection |  | COMMAND CORE |
| index.html | 811 | button |  |  |  |  |  | SCAN PROMPT INJECTION SIGNALS | AI BRAIN |
| index.html | 812 | select | icMemoryCompartment |  |  |  |  | personalcodingstudyworkresearch | WORKSPACE & KNOWLEDGE |
| index.html | 812 | input | icMemoryPassphrase |  |  | password |  |  | AI BRAIN |
| index.html | 812 | input | icMemoryPath |  |  |  | Path from successful export |  | AI BRAIN |
| index.html | 812 | button |  |  |  |  |  | APPROVE ENCRYPTED EXPORT | COMMAND CORE |
| index.html | 812 | button |  |  |  |  |  | VERIFY PACKAGE / NO IMPORT | COMMAND CORE |
| index.html | 813 | button |  |  |  |  |  | DEPENDENCY CHECK | COMMAND CORE |
| index.html | 813 | button |  |  |  |  |  | LIVE FEATURE HEALTH | SYSTEM & GUARDIAN |
| index.html | 813 | button |  |  |  |  |  | RESOURCE GOVERNOR | COMMAND CORE |
| index.html | 814 | input | icRecoveryPath |  |  |  | Path of backup file |  | COMMAND CORE |
| index.html | 814 | input | icRecoveryHash |  |  |  | 64 lowercase hex characters |  | COMMAND CORE |
| index.html | 814 | button |  |  |  |  |  | VERIFY FILE SHA-256 | WORKSPACE & KNOWLEDGE |
| index.html | 814 | button |  |  |  |  |  | OLDER ENCRYPTED RECOVERY | COMMAND CORE |
| index.html | 815 | button |  |  |  |  |  | PRIVACY EVENTS | SYSTEM & GUARDIAN |
| index.html | 815 | button |  |  |  |  |  | ACTION OUTCOMES | COMMAND CORE |
| index.html | 815 | button |  |  |  |  |  | PERMISSION RECEIPTS | SYSTEM & GUARDIAN |
| index.html | 815 | button |  |  |  |  |  | EXISTING INTEGRATION TESTS | COMMAND CORE |
| index.html | 818 | section | view-showcase | showcase |  |  |  |  | COMMAND CORE |
| index.html | 822 | button |  |  |  | button |  | OPEN COMMAND CENTER | COMMAND CORE |
| index.html | 822 | button | scHealthBtn |  |  | button |  | CHECK LOCAL READINESS | SYSTEM & GUARDIAN |
| index.html | 822 | button | scPresentation |  |  | button |  | PRESENTATION MODE | COMMAND CORE |
| index.html | 822 | button | scDownloadCSV |  |  | button |  | EXPORT FILTERED CSV | WORKSPACE & KNOWLEDGE |
| index.html | 826 | button | scResetDemo |  |  | button |  | RESET | COMMAND CORE |
| index.html | 829 | input | scSearch |  |  | search | Search features |  | WORKSPACE & KNOWLEDGE |
| index.html | 829 | select | scVersion |  |  |  | Filter by version | All versions | COMMAND CORE |
| index.html | 829 | select | scStatus |  |  |  | Filter by documented status | All statusesLocal test coveredRequires setupLimited or partialVisual interfaceDocumented — verifyNot ready | VISION & DEVICES |
| index.html | 830 | button | scMore |  |  | button |  | LOAD MORE FEATURES | COMMAND CORE |
| index.html | 831 | button | scOpenModule |  |  | button |  | OPEN RELEVANT JARVIS MODULE | COMMAND CORE |
| index.html | 835 | section | view-complete | complete |  |  |  |  | COMMAND CORE |
| index.html | 841 | button |  |  |  |  |  | ◉ CHECK ACTUAL READINESS | SYSTEM & GUARDIAN |
| index.html | 841 | button |  |  |  |  |  | EXPLORE FEATURE ATLAS ↗ | COMMAND CORE |
| index.html | 859 | button |  |  |  |  |  | RUN READ-ONLY HEALTH CHECK | SYSTEM & GUARDIAN |
| index.html | 859 | button |  |  |  |  |  | OPEN V16 COCKPIT | COMMAND CORE |
| index.html | 865 | input | completePassphrase |  |  | password | Enter local passphrase |  | COMMAND CORE |
| index.html | 866 | button |  |  |  |  |  | FIRST-TIME ENROLL | COMMAND CORE |
| index.html | 866 | button |  |  |  |  |  | UNLOCK 10 MIN | COMMAND CORE |
| index.html | 866 | button |  |  |  |  |  | LOCK NOW | COMMAND CORE |
| index.html | 873 | select | completeTheme |  |  |  |  | Cyan NebulaViolet QuantumAmber ReactorIce White | COMMAND CORE |
| index.html | 874 | select | completeLayout |  |  |  |  | Mission BridgeFocusOperations | MISSIONS |
| index.html | 875 | select | completeMotion |  |  |  |  | CinematicReduced motion | COMMAND CORE |
| index.html | 877 | button |  |  |  |  |  | SAVE SETTINGS | SYSTEM & GUARDIAN |
| index.html | 877 | button |  |  |  |  |  | OLDER SETTINGS ↗ | SYSTEM & GUARDIAN |
| index.html | 884 | select | completeStepKind |  |  |  |  | Write reviewed textCreate folderCopy workspace fileVerify file hashRead excerpt | WORKSPACE & KNOWLEDGE |
| index.html | 885 | input | completeStepPath |  |  |  | demo/notes.md |  | COMMAND CORE |
| index.html | 886 | input | completeStepSource |  |  |  | demo/source.md |  | COMMAND CORE |
| index.html | 888 | textarea | completeStepContent |  |  |  | # Example\nOnly approved text files will be changed. |  | COMMAND CORE |
| index.html | 889 | button |  |  |  |  |  | + ADD STEP | COMMAND CORE |
| index.html | 889 | button |  |  |  |  |  | PREVIEW + HASH | COMMAND CORE |
| index.html | 889 | button | completeExecute |  |  |  |  | APPROVE & EXECUTE | COMMAND CORE |
| index.html | 889 | button | completeRollback |  |  |  |  | VERIFY & ROLLBACK | COMMAND CORE |
| index.html | 896 | input | completeMemoryQuery |  |  |  | Search saved knowledge... |  | AI BRAIN |
| index.html | 896 | button |  |  |  |  |  | SEARCH | WORKSPACE & KNOWLEDGE |
| index.html | 902 | input | completeSyncPass |  |  | password | 14+ characters |  | COMMUNICATIONS |
| index.html | 903 | input | completeSyncPath |  |  |  | Absolute path inside data/exports or JARVIS_WORKSPACE |  | COMMUNICATIONS |
| index.html | 904 | button |  |  |  |  |  | ENCRYPT EXPORT | COMMAND CORE |
| index.html | 904 | button |  |  |  |  |  | REVIEW IMPORT | COMMAND CORE |
| index.html | 904 | button | completeSyncImport |  |  |  |  | APPROVE IMPORT | COMMUNICATIONS |
| index.html | 910 | input | completeUpdateManifest |  |  |  | updates/release.json |  | SYSTEM & GUARDIAN |
| index.html | 911 | input | completeUpdateArchive |  |  |  | updates/release.zip |  | SYSTEM & GUARDIAN |
| index.html | 912 | input | completeUpdateKey |  |  |  | updates/trusted.pub |  | SYSTEM & GUARDIAN |
| index.html | 913 | button |  |  |  |  |  | VERIFY SIGNATURE + HASH | COMMAND CORE |
| index.html | 919 | input | completeNoteTitle |  |  |  | Mission finished |  | COMMAND CORE |
| index.html | 920 | textarea | completeNoteMessage |  |  |  | Your message... |  | COMMUNICATIONS |
| index.html | 921 | button |  |  |  |  |  | SAVE NOTIFICATION | COMMUNICATIONS |
| index.html | 921 | button |  |  |  |  |  | VIEW INBOX | COMMAND CORE |
| index.html | 921 | button |  |  |  |  |  | ACTIVITY HISTORY | COMMAND CORE |
| index.html | 927 | button |  |  |  |  |  | ◇ AI CONVERSATION ↗ | COMMAND CORE |
| index.html | 927 | button |  |  |  |  |  | ⇄ DEVICES & VOICE ↗ | VISION & DEVICES |
| index.html | 928 | button |  |  |  |  |  | ✧ AGENT BLUEPRINTS ↗ | MISSIONS |
| index.html | 928 | button |  |  |  |  |  | ⌘ CODE & DOCUMENTS ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 929 | button |  |  |  |  |  | ◎ SCREEN AWARENESS ↗ | COMMAND CORE |
| index.html | 929 | button |  |  |  |  |  | ⬡ PRIVACY & RECOVERY ↗ | SYSTEM & GUARDIAN |
| index.html | 930 | button |  |  |  |  |  | ✦ MULTIMEDIA STUDIO ↗ | COMMAND CORE |
| index.html | 930 | button |  |  |  |  |  | ▦ FULL FEATURE ATLAS ↗ | COMMAND CORE |
| index.html | 938 | section | view-stable | stable |  |  |  |  | COMMAND CORE |
| index.html | 945 | button |  |  |  | button |  | ◉ RUN LIVE HEALTH CHECK | SYSTEM & GUARDIAN |
| index.html | 946 | button |  |  |  | button |  | ◇ INTEGRATION STATUS | COMMAND CORE |
| index.html | 947 | button |  |  |  | button |  | ✳ FULL FEATURE ATLAS | COMMAND CORE |
| index.html | 967 | input | stablePrompt |  |  |  | Command |  | AI BRAIN |
| index.html | 967 | button |  |  |  | button |  | ROUTE COMMAND | COMMAND CORE |
| index.html | 967 | button |  |  |  | button |  | OFFLINE HELP | COMMAND CORE |
| index.html | 978 | button |  |  |  | button |  | RECOVERY REPORT | ANALYTICS |
| index.html | 978 | button |  |  |  | button |  | ACTION RECEIPTS | COMMAND CORE |
| index.html | 978 | button |  |  |  | button |  | ENCRYPTED SYNC | COMMUNICATIONS |
| index.html | 984 | select | stableStepKind |  |  |  |  | Dependency healthResource snapshotLocal AI model probeWorkspace folder listingSHA-256 file integrityRead source/text excerpt | SYSTEM & GUARDIAN |
| index.html | 985 | input | stableStepPath |  |  |  | example: README.md (if needed) |  | COMMAND CORE |
| index.html | 985 | button |  |  |  | button |  | + ADD STEP | COMMAND CORE |
| index.html | 988 | button |  |  |  | button |  | PREVIEW & HASH PLAN | MISSIONS |
| index.html | 988 | button | stableExecute |  |  | button |  | REVIEWED — APPROVE & RUN | COMMAND CORE |
| index.html | 988 | button |  |  |  | button |  | HISTORY | COMMAND CORE |
| index.html | 995 | input | stableReduceMotion |  |  | checkbox |  |  | COMMAND CORE |
| index.html | 997 | button |  |  |  | button |  | REFRESH TELEMETRY | ANALYTICS |
| index.html | 1002 | button |  |  |  | button |  | ◇ AI Chat ↗ | AI BRAIN |
| index.html | 1003 | button |  |  |  | button |  | ▣ Memory Vault ↗ | SYSTEM & GUARDIAN |
| index.html | 1004 | button |  |  |  | button |  | ⌘ Code & Files ↗ | WORKSPACE & KNOWLEDGE |
| index.html | 1005 | button |  |  |  | button |  | ⚙ Workflows ↗ | MISSIONS |
| index.html | 1006 | button |  |  |  | button |  | ⇄ Encrypted Sync ↗ | COMMUNICATIONS |
| index.html | 1007 | button |  |  |  | button |  | ⬡ Security Center ↗ | SYSTEM & GUARDIAN |
| index.html | 1008 | button |  |  |  | button |  | ◉ Reliability ↗ | COMMAND CORE |
| index.html | 1009 | button |  |  |  | button |  | ✦ Preferences ↗ | SYSTEM & GUARDIAN |
| index.html | 1016 | section | view-completion | completion |  |  |  |  | COMMAND CORE |
| index.html | 1020 | button |  |  |  |  |  | CHECK INTEGRATION STATUS | COMMAND CORE |
| index.html | 1020 | button |  |  |  |  |  | CHECK ENCRYPTED RELAY | COMMUNICATIONS |
| index.html | 1024 | input | cpWav |  |  |  | C:\\ApprovedWorkspace\\meeting.wav |  | COMMAND CORE |
| index.html | 1025 | button |  |  |  |  |  | INSPECT WAV | COMMAND CORE |
| index.html | 1025 | button |  |  |  |  |  | SEPARATE SPEAKER TURNS | VISION & DEVICES |
| index.html | 1028 | input | cpVoiceA |  |  |  | C:\\ApprovedWorkspace\\reference.wav |  | COMMAND CORE |
| index.html | 1029 | input | cpVoiceB |  |  |  | C:\\ApprovedWorkspace\\sample.wav |  | COMMAND CORE |
| index.html | 1030 | button |  |  |  |  |  | COMPARE LOCALLY | COMMAND CORE |
| index.html | 1033 | button |  |  |  |  |  | LIVE RELAY STATUS | COMMUNICATIONS |
| index.html | 1033 | button |  |  |  |  |  | PAIRING INSTRUCTIONS | COMMAND CORE |
| index.html | 1037 | button |  |  |  |  |  | VIEW SATELLITE SETUP | VISION & DEVICES |
| index.html | 1041 | button |  |  |  |  |  | OPEN COMPLETE FEATURE ATLAS | COMMAND CORE |
| index.html | 1041 | button |  |  |  |  |  | OPEN GUARDIAN | SYSTEM & GUARDIAN |
| index.html | 1051 | input | cp3ExportPass |  |  | password | Unique encryption passphrase |  | COMMAND CORE |
| index.html | 1052 | input | cp3IncludeLegacy |  |  | checkbox |  |  | COMMAND CORE |
| index.html | 1053 | button |  |  |  |  |  | ENCRYPT LOCAL BUNDLE | COMMAND CORE |
| index.html | 1055 | input | cp3ImportPath |  |  |  | C:\JARVIS\data\exports\sync_....jvpack |  | COMMAND CORE |
| index.html | 1056 | input | cp3ImportPass |  |  | password |  |  | COMMAND CORE |
| index.html | 1057 | input | cp3ApplyPrefs |  |  | checkbox |  |  | COMMAND CORE |
| index.html | 1058 | button |  |  |  |  |  | PREVIEW CHANGES | COMMAND CORE |
| index.html | 1058 | button |  |  |  |  |  | IMPORT APPROVED | COMMAND CORE |
| index.html | 1060 | select | cp3PrefKey |  |  |  |  | ThemeVoice speedLanguageReduced motionVoice styleAccessibility mode | COMMAND CORE |
| index.html | 1061 | input | cp3PrefValue |  |  |  | e.g. cyan |  | COMMAND CORE |
| index.html | 1062 | button |  |  |  |  |  | SAVE PREFERENCE | SYSTEM & GUARDIAN |
| index.html | 1062 | button |  |  |  |  |  | VIEW | COMMAND CORE |
| index.html | 1064 | input | cp3AppFolder |  |  |  | C:\JARVIS_WORKSPACE\my-app |  | COMMAND CORE |
| index.html | 1065 | button |  |  |  |  |  | VERIFY & BUILD ZIP | COMMAND CORE |
| index.html | 1067 | button |  |  |  |  |  | SHOW SETUP | COMMAND CORE |
| index.html | 1069 | button |  |  |  |  |  | GENERATE CHALLENGE | COMMAND CORE |
| index.html | 1070 | input | cp3ChallengeRef |  |  |  | 16-bit PCM WAV inside workspace |  | COMMAND CORE |
| index.html | 1071 | input | cp3ChallengeWav |  |  |  | 16kHz mono WAV inside workspace |  | COMMAND CORE |
| index.html | 1072 | input | cp3ChallengeModel |  |  |  | Local model folder |  | AI BRAIN |
| index.html | 1073 | button |  |  |  |  |  | COMPARE — NOT AUTHENTICATION | SYSTEM & GUARDIAN |
| index.html | 1075 | button |  |  |  |  |  | SHOW HONEST STATUS | COMMAND CORE |
| index.html | 1081 | section | view-pro | pro |  |  |  |  | COMMAND CORE |
| index.html | 1085 | button |  |  |  |  |  | ◉ RUN READINESS CHECK | SYSTEM & GUARDIAN |
| index.html | 1085 | button |  |  |  |  |  | OPEN APPROVED MISSIONS ↗ | MISSIONS |
| index.html | 1085 | button |  |  |  |  |  | AI CONVERSATION ↗ | COMMAND CORE |
| index.html | 1092 | button |  |  |  |  |  | REFRESH STATUS | COMMAND CORE |
| index.html | 1092 | button |  |  |  |  |  | STABLE DIAGNOSTICS | SYSTEM & GUARDIAN |
| index.html | 1093 | button |  |  |  |  |  | REQUEST WINDOWS HELLO | COMMAND CORE |
| index.html | 1093 | button |  |  |  |  |  | PASSPHRASE & MISSIONS | MISSIONS |
| index.html | 1096 | input | proSession |  |  | password | Local session token; optional for read-only screens |  | COMMAND CORE |
| index.html | 1097 | button |  |  |  |  |  | VIEW TOGGLES | COMMAND CORE |
| index.html | 1097 | button |  |  |  |  |  | PERMISSION HISTORY | SYSTEM & GUARDIAN |
| index.html | 1099 | input | proSearchQuery |  |  |  | project notes or error text |  | WORKSPACE & KNOWLEDGE |
| index.html | 1099 | button |  |  |  |  |  | SEARCH NOW | WORKSPACE & KNOWLEDGE |
| index.html | 1099 | button |  |  |  |  |  | MEMORY VAULT | SYSTEM & GUARDIAN |
| index.html | 1100 | button |  |  |  |  |  | DETECT AUDIO DEVICES | VISION & DEVICES |
| index.html | 1100 | button |  |  |  |  |  | OPEN VOICE CHAT | AI BRAIN |
| index.html | 1101 | button |  |  |  |  |  | CHECK SYNC READINESS | COMMUNICATIONS |
| index.html | 1101 | button |  |  |  |  |  | ENCRYPTED BACKUPS ↗ | SYSTEM & GUARDIAN |
| index.html | 1102 | button |  |  |  |  |  | LIVE PERFORMANCE | ANALYTICS |
| index.html | 1102 | button |  |  |  |  |  | TEST RECORDS | COMMAND CORE |
| index.html | 1102 | button |  |  |  |  |  | RECOVERY CENTER ↗ | COMMAND CORE |
| index.html | 1103 | button |  |  |  |  |  | INSTALLATION STATUS | COMMAND CORE |
| index.html | 1103 | button |  |  |  |  |  | VERIFY SIGNED ZIP ↗ | COMMAND CORE |
| index.html | 1105 | button |  |  |  |  |  | ◇ Knowledge Lab | WORKSPACE & KNOWLEDGE |
| index.html | 1105 | button |  |  |  |  |  | ◎ Omega Workflows | MISSIONS |
| index.html | 1105 | button |  |  |  |  |  | ◉ Screen Vision | VISION & DEVICES |
| index.html | 1105 | button |  |  |  |  |  | ⌘ AI Coding | COMMAND CORE |
| index.html | 1105 | button |  |  |  |  |  | ✦ Mission Goals | MISSIONS |
| index.html | 1105 | button |  |  |  |  |  | ♫ Multimedia Studio | COMMAND CORE |
| index.html | 1105 | button |  |  |  |  |  | ⌁ Phone & Email | COMMUNICATIONS |
| index.html | 1105 | button |  |  |  |  |  | ▣ Feature Atlas | COMMAND CORE |
| index.html | 1113 | input | paletteSearch |  |  |  | Search commands or ask JARVIS... |  | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 1 | section | view-infinity-core | infinity-core |  |  |  |  | COMMAND CORE |
| infinity-core-views.html | 2 | button |  |  |  |  |  | REFRESH LIVE SYSTEM | COMMAND CORE |
| infinity-core-views.html | 4 | button |  |  |  |  |  | TOGGLE REACTOR EFFECTS | COMMAND CORE |
| infinity-core-views.html | 4 | button |  |  |  |  |  | VOICE TEST | COMMAND CORE |
| infinity-core-views.html | 4 | button |  |  |  |  |  | MISSION DATABASE | MISSIONS |
| infinity-core-views.html | 4 | button |  |  |  |  |  | TRUST ENGINE | COMMAND CORE |
| infinity-core-views.html | 5 | button |  |  |  |  |  | CHANGE APPEARANCE | COMMAND CORE |
| infinity-core-views.html | 5 | button |  |  |  |  |  | SPEAK | COMMAND CORE |
| infinity-core-views.html | 7 | button |  |  |  |  |  | READ LIVE METRICS | ANALYTICS |
| infinity-core-views.html | 7 | button |  |  |  |  |  | REALITY CHECK | COMMAND CORE |
| infinity-core-views.html | 8 | button |  |  |  |  |  | PHONE STATUS | COMMUNICATIONS |
| infinity-core-views.html | 8 | button |  |  |  |  |  | TRANSFER CENTER | COMMAND CORE |
| infinity-core-views.html | 9 | button |  |  |  |  |  | ◈ MISSION INTELLIGENCE | MISSIONS |
| infinity-core-views.html | 9 | button |  |  |  |  |  | ⌘ WORKSPACE & AUTOMATION | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 9 | button |  |  |  |  |  | ✧ CONNECTED PHYSICAL WORLD | COMMAND CORE |
| infinity-core-views.html | 9 | button |  |  |  |  |  | ⬡ TRUST & RECOVERY | COMMAND CORE |
| infinity-core-views.html | 9 | button |  |  |  |  |  | ↳ PREVIOUS NEBULA MODULES | COMMAND CORE |
| infinity-core-views.html | 12 | section | view-infinity-missions | infinity-missions |  |  |  |  | MISSIONS |
| infinity-core-views.html | 13 | button |  |  |  |  |  | LOAD GOALS | COMMAND CORE |
| infinity-core-views.html | 15 | input | icGoalTitle |  |  |  |  |  | COMMAND CORE |
| infinity-core-views.html | 15 | textarea | icGoalCriteria |  |  |  |  | A working index.html exists The README describes how to run it Project files have been reviewed | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 17 | button |  |  |  |  |  | CREATE WITH APPROVAL | COMMAND CORE |
| infinity-core-views.html | 17 | button |  |  |  |  |  | LIST SAVED GOALS | COMMAND CORE |
| infinity-core-views.html | 18 | input | icGoalId |  |  |  | ID from created goal |  | COMMAND CORE |
| infinity-core-views.html | 18 | input | icCheckCriterion |  |  |  | A working index.html exists |  | COMMAND CORE |
| infinity-core-views.html | 18 | select | icCheckKind |  |  |  |  | File exists + SHA-256File matches expected hashFile contains textUser-attested test result | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 18 | input | icCheckPath |  |  |  | C:\Users\...\Documents\project\index.html |  | COMMAND CORE |
| infinity-core-views.html | 18 | input | icCheckExpected |  |  |  |  |  | COMMAND CORE |
| infinity-core-views.html | 18 | button |  |  |  |  |  | VERIFY AND RECORD | COMMAND CORE |
| infinity-core-views.html | 18 | button |  |  |  |  |  | VIEW CHECKS | COMMAND CORE |
| infinity-core-views.html | 19 | textarea | icCouncilPrompt |  |  |  | Compare two implementation approaches |  | AI BRAIN |
| infinity-core-views.html | 19 | input | icCouncilModels |  |  |  | qwen2.5:7b, llama3.2:3b |  | AI BRAIN |
| infinity-core-views.html | 19 | button |  |  |  |  |  | ASK MODEL COUNCIL | AI BRAIN |
| infinity-core-views.html | 19 | button |  |  |  |  |  | MODEL DISCOVERY | AI BRAIN |
| infinity-core-views.html | 20 | textarea | icResearchQuestion |  |  |  |  | What is the latest research on local speech recognition quality? | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 20 | button |  |  |  |  |  | RESEARCH WITH SOURCES | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 21 | textarea | icVoiceText |  |  |  |  | Open calculator then wait 2 seconds then notify review complete | COMMAND CORE |
| infinity-core-views.html | 21 | button |  |  |  |  |  | PREVIEW WORKFLOW | MISSIONS |
| infinity-core-views.html | 21 | button |  |  |  |  |  | FIND SAVED MACRO | COMMAND CORE |
| infinity-core-views.html | 21 | input | icMacroPhrase |  |  |  |  |  | COMMAND CORE |
| infinity-core-views.html | 21 | textarea | icMacroSteps |  |  |  |  | [{"action":"status"},{"action":"open_screen","view":"productivity"}] | COMMAND CORE |
| infinity-core-views.html | 21 | button |  |  |  |  |  | SAVE REVIEWED MACRO | COMMAND CORE |
| infinity-core-views.html | 21 | button |  |  |  |  |  | LIST MACROS | COMMAND CORE |
| infinity-core-views.html | 22 | input | icSkillName |  |  |  |  |  | COMMAND CORE |
| infinity-core-views.html | 22 | textarea | icSkillExamples |  |  |  |  | [{"phrase":"explain this Java code","label":"coding"},{"phrase":"help me solve a programming problem","label":"coding"}] | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 22 | button |  |  |  |  |  | SAVE EXAMPLES | COMMAND CORE |
| infinity-core-views.html | 22 | button |  |  |  |  |  | TEST INTENT | COMMAND CORE |
| infinity-core-views.html | 23 | button |  |  |  |  |  | LOAD ACTION RESULTS | COMMAND CORE |
| infinity-core-views.html | 23 | button |  |  |  |  |  | OLDER MISSION REPLAY | MISSIONS |
| infinity-core-views.html | 26 | section | view-infinity-workspace | infinity-workspace |  |  |  |  | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 27 | button |  |  |  |  |  | OPEN APPROVED PC TOOLS | COMMAND CORE |
| infinity-core-views.html | 29 | input | icFolder |  |  |  | C:\Users\...\Documents\YourProject |  | COMMAND CORE |
| infinity-core-views.html | 29 | input | icSearch |  |  |  |  |  | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 29 | button |  |  |  |  |  | SEMANTIC FILE SEARCH | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 29 | button |  |  |  |  |  | CONTEXTUAL SUGGESTIONS | COMMAND CORE |
| infinity-core-views.html | 29 | button |  |  |  |  |  | PROJECT PROGRESS | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 30 | input | icBrowserUrl |  |  |  |  |  | COMMAND CORE |
| infinity-core-views.html | 30 | textarea | icBrowserActions |  |  |  |  | [{"type":"click","selector":"button.learn-more"}] | COMMAND CORE |
| infinity-core-views.html | 30 | button |  |  |  |  |  | REVIEW ACTION PLAN | MISSIONS |
| infinity-core-views.html | 30 | button |  |  |  |  |  | OPEN RESTRICTED BROWSER EXECUTOR | COMMAND CORE |
| infinity-core-views.html | 31 | button |  |  |  |  |  | CHECK CURRENT CLIPBOARD | COMMAND CORE |
| infinity-core-views.html | 31 | button |  |  |  |  |  | VIEW SAVED SAFE ENTRIES | COMMAND CORE |
| infinity-core-views.html | 31 | button |  |  |  |  |  | CLEAR SESSION HISTORY | COMMAND CORE |
| infinity-core-views.html | 32 | input | icTimerLabel |  |  |  |  |  | COMMAND CORE |
| infinity-core-views.html | 32 | input | icTimerDue |  |  |  | 2026-11-20T10:00:00+05:30 |  | COMMAND CORE |
| infinity-core-views.html | 32 | button |  |  |  |  |  | SAVE REMINDER | MISSIONS |
| infinity-core-views.html | 32 | button |  |  |  |  |  | CHECK DUE | COMMAND CORE |
| infinity-core-views.html | 33 | select | icWinAction |  |  |  |  | Arrange JARVIS windowsSet volume (review)Select audio output (review)Display info (review) | COMMAND CORE |
| infinity-core-views.html | 33 | button |  |  |  |  |  | SHOW ACTION BOUNDARIES | COMMAND CORE |
| infinity-core-views.html | 33 | button |  |  |  |  |  | EXISTING WIN UIA TOOLS | COMMAND CORE |
| infinity-core-views.html | 33 | button |  |  |  |  |  | APPLICATION DISCOVERY | COMMAND CORE |
| infinity-core-views.html | 34 | textarea | icFaultText |  |  |  | Paste a log without passwords or tokens |  | COMMAND CORE |
| infinity-core-views.html | 34 | button |  |  |  |  |  | ANALYZE LOG | COMMAND CORE |
| infinity-core-views.html | 34 | button |  |  |  |  |  | INCIDENT CENTER | COMMAND CORE |
| infinity-core-views.html | 37 | section | view-infinity-devices | infinity-devices |  |  |  |  | VISION & DEVICES |
| infinity-core-views.html | 38 | button |  |  |  |  |  | DEVICE STATUS | VISION & DEVICES |
| infinity-core-views.html | 40 | input | icEntity |  |  |  |  |  | COMMAND CORE |
| infinity-core-views.html | 40 | select | icHomeAction |  |  |  |  | Turn onTurn off | COMMAND CORE |
| infinity-core-views.html | 40 | button |  |  |  |  |  | PREVIEW DEVICE ACTION | VISION & DEVICES |
| infinity-core-views.html | 40 | button |  |  |  |  |  | CONFIRM AND SEND | COMMAND CORE |
| infinity-core-views.html | 41 | textarea | icRobotProgram |  |  |  |  | [{"mode":"digital","pin":13,"value":1},{"mode":"wait","ms":500},{"mode":"pwm","pin":9,"value":128},{"mode":"digital","pin":13,"value":0}] | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 41 | button |  |  |  |  |  | RUN SAFE SIMULATION | COMMAND CORE |
| infinity-core-views.html | 41 | button |  |  |  |  |  | HARDWARE FOUNDATIONS | COMMAND CORE |
| infinity-core-views.html | 42 | button |  |  |  |  |  | DISPLAY PAIRING STATUS | COMMAND CORE |
| infinity-core-views.html | 42 | button |  |  |  |  |  | PHONE COMPANION CAPABILITIES | COMMUNICATIONS |
| infinity-core-views.html | 42 | button |  |  |  |  |  | PAIR PHONE | COMMUNICATIONS |
| infinity-core-views.html | 43 | button |  |  |  |  |  | NEURAL UNIVERSE | COMMAND CORE |
| infinity-core-views.html | 43 | button |  |  |  |  |  | 3D WORKSPACE | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 43 | button |  |  |  |  |  | DESKTOP OVERLAY | COMMAND CORE |
| infinity-core-views.html | 46 | section | view-infinity-guardian | infinity-guardian |  |  |  |  | SYSTEM & GUARDIAN |
| infinity-core-views.html | 47 | button |  |  |  |  |  | RUN REALITY CHECK | COMMAND CORE |
| infinity-core-views.html | 49 | textarea | icPermissionsPlan |  |  |  |  | [{"action":"read_file"},{"action":"write_file"},{"action":"browser"}] | SYSTEM & GUARDIAN |
| infinity-core-views.html | 49 | button |  |  |  |  |  | PREVIEW PERMISSIONS | SYSTEM & GUARDIAN |
| infinity-core-views.html | 49 | textarea | icThreatText |  |  |  | Paste suspicious instructions for inspection |  | COMMAND CORE |
| infinity-core-views.html | 49 | button |  |  |  |  |  | SCAN PROMPT INJECTION SIGNALS | AI BRAIN |
| infinity-core-views.html | 50 | select | icMemoryCompartment |  |  |  |  | personalcodingstudyworkresearch | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 50 | input | icMemoryPassphrase |  |  | password |  |  | AI BRAIN |
| infinity-core-views.html | 50 | input | icMemoryPath |  |  |  | Path from successful export |  | AI BRAIN |
| infinity-core-views.html | 50 | button |  |  |  |  |  | APPROVE ENCRYPTED EXPORT | COMMAND CORE |
| infinity-core-views.html | 50 | button |  |  |  |  |  | VERIFY PACKAGE / NO IMPORT | COMMAND CORE |
| infinity-core-views.html | 51 | button |  |  |  |  |  | DEPENDENCY CHECK | COMMAND CORE |
| infinity-core-views.html | 51 | button |  |  |  |  |  | LIVE FEATURE HEALTH | SYSTEM & GUARDIAN |
| infinity-core-views.html | 51 | button |  |  |  |  |  | RESOURCE GOVERNOR | COMMAND CORE |
| infinity-core-views.html | 52 | input | icRecoveryPath |  |  |  | Path of backup file |  | COMMAND CORE |
| infinity-core-views.html | 52 | input | icRecoveryHash |  |  |  | 64 lowercase hex characters |  | COMMAND CORE |
| infinity-core-views.html | 52 | button |  |  |  |  |  | VERIFY FILE SHA-256 | WORKSPACE & KNOWLEDGE |
| infinity-core-views.html | 52 | button |  |  |  |  |  | OLDER ENCRYPTED RECOVERY | COMMAND CORE |
| infinity-core-views.html | 53 | button |  |  |  |  |  | PRIVACY EVENTS | SYSTEM & GUARDIAN |
| infinity-core-views.html | 53 | button |  |  |  |  |  | ACTION OUTCOMES | COMMAND CORE |
| infinity-core-views.html | 53 | button |  |  |  |  |  | PERMISSION RECEIPTS | SYSTEM & GUARDIAN |
| infinity-core-views.html | 53 | button |  |  |  |  |  | EXISTING INTEGRATION TESTS | COMMAND CORE |
| overlay.html | 8 | button | close |  |  |  | Close floating HUD | × | COMMAND CORE |
| overlay.html | 8 | input | prompt |  |  |  | Quick AI command |  | AI BRAIN |
| overlay.html | 8 | button | send |  |  |  |  | SEND ↗ | COMMAND CORE |
| overlay.html | 8 | button | open |  |  |  |  | ◈ | COMMAND CORE |
| pro-view.html | 1 | section | view-pro | pro |  |  |  |  | COMMAND CORE |
| pro-view.html | 5 | button |  |  |  |  |  | ◉ RUN READINESS CHECK | SYSTEM & GUARDIAN |
| pro-view.html | 5 | button |  |  |  |  |  | OPEN APPROVED MISSIONS ↗ | MISSIONS |
| pro-view.html | 5 | button |  |  |  |  |  | AI CONVERSATION ↗ | COMMAND CORE |
| pro-view.html | 12 | button |  |  |  |  |  | REFRESH STATUS | COMMAND CORE |
| pro-view.html | 12 | button |  |  |  |  |  | STABLE DIAGNOSTICS | SYSTEM & GUARDIAN |
| pro-view.html | 13 | button |  |  |  |  |  | REQUEST WINDOWS HELLO | COMMAND CORE |
| pro-view.html | 13 | button |  |  |  |  |  | PASSPHRASE & MISSIONS | MISSIONS |
| pro-view.html | 16 | input | proPassphrase |  |  | password | Enter your local passphrase to unlock PRO controls |  | COMMAND CORE |
| pro-view.html | 17 | button |  |  |  |  |  | UNLOCK FOR 10 MIN | COMMAND CORE |
| pro-view.html | 17 | button |  |  |  |  |  | LOCK PRO CONTROLS | COMMAND CORE |
| pro-view.html | 18 | button |  |  |  |  |  | VIEW TOGGLES | COMMAND CORE |
| pro-view.html | 18 | button |  |  |  |  |  | PERMISSION HISTORY | SYSTEM & GUARDIAN |
| pro-view.html | 20 | input | proSearchQuery |  |  |  | project notes or error text |  | WORKSPACE & KNOWLEDGE |
| pro-view.html | 20 | button |  |  |  |  |  | SEARCH NOW | WORKSPACE & KNOWLEDGE |
| pro-view.html | 20 | button |  |  |  |  |  | MEMORY VAULT | SYSTEM & GUARDIAN |
| pro-view.html | 21 | button |  |  |  |  |  | DETECT AUDIO DEVICES | VISION & DEVICES |
| pro-view.html | 21 | button |  |  |  |  |  | OPEN VOICE CHAT | AI BRAIN |
| pro-view.html | 22 | button |  |  |  |  |  | CHECK SYNC READINESS | COMMUNICATIONS |
| pro-view.html | 22 | button |  |  |  |  |  | ENCRYPTED BACKUPS ↗ | SYSTEM & GUARDIAN |
| pro-view.html | 23 | button |  |  |  |  |  | LIVE PERFORMANCE | ANALYTICS |
| pro-view.html | 23 | button |  |  |  |  |  | TEST RECORDS | COMMAND CORE |
| pro-view.html | 23 | button |  |  |  |  |  | RECOVERY CENTER ↗ | COMMAND CORE |
| pro-view.html | 24 | button |  |  |  |  |  | INSTALLATION STATUS | COMMAND CORE |
| pro-view.html | 24 | button |  |  |  |  |  | VERIFY SIGNED ZIP ↗ | COMMAND CORE |
| pro-view.html | 26 | button |  |  |  |  |  | ◇ Knowledge Lab | WORKSPACE & KNOWLEDGE |
| pro-view.html | 26 | button |  |  |  |  |  | ◎ Omega Workflows | MISSIONS |
| pro-view.html | 26 | button |  |  |  |  |  | ◉ Screen Vision | VISION & DEVICES |
| pro-view.html | 26 | button |  |  |  |  |  | ⌘ AI Coding | COMMAND CORE |
| pro-view.html | 26 | button |  |  |  |  |  | ✦ Mission Goals | MISSIONS |
| pro-view.html | 26 | button |  |  |  |  |  | ♫ Multimedia Studio | COMMAND CORE |
| pro-view.html | 26 | button |  |  |  |  |  | ⌁ Phone & Email | COMMUNICATIONS |
| pro-view.html | 26 | button |  |  |  |  |  | ▣ Feature Atlas | COMMAND CORE |
| renderer.js | 368 | select | ja-app |  |  |  |  | Notepad Calculator Paint File Explorer | WORKSPACE & KNOWLEDGE |
| renderer.js | 374 | button | ja-open-app |  |  |  |  | Open application | COMMAND CORE |
| renderer.js | 377 | input | ja-url |  |  |  | https://example.com |  | COMMAND CORE |
| renderer.js | 378 | button | ja-open-url |  |  |  |  | Open website | COMMAND CORE |
| renderer.js | 381 | input | ja-search |  |  |  | e.g. resume or notes |  | WORKSPACE & KNOWLEDGE |
| renderer.js | 382 | button | ja-search-btn |  |  |  |  | Search Documents, Downloads and Desktop | WORKSPACE & KNOWLEDGE |
| renderer.js | 385 | textarea | ja-text |  |  |  | Only type text you review first |  | COMMAND CORE |
| renderer.js | 387 | button | ja-type |  |  |  |  | Type text (requires confirmation) | COMMAND CORE |
| renderer.js | 390 | select | ja-hotkey |  |  |  |  | Increase volume Decrease volume Mute / unmute Pause / resume media Switch active window Copy selection Paste clipboard Save screenshot to Pictures/JARVIS | COMMAND CORE |
| renderer.js | 400 | button | ja-control |  |  |  |  | Execute PC control (confirmation required) | COMMAND CORE |
| renderer.js | 418 | button | ja-speech-toggle |  |  |  |  | Voice replies: ON | COMMAND CORE |
| renderer.js | 419 | button | ja-stop-speaking |  |  |  |  | Stop speaking | COMMAND CORE |
| renderer.js | 536 | input | jm-search |  |  |  | Search memories |  | WORKSPACE & KNOWLEDGE |
| renderer.js | 537 | button | jm-search-btn |  |  |  |  | Search | WORKSPACE & KNOWLEDGE |
| renderer.js | 538 | button | jm-refresh |  |  |  |  | Refresh | COMMAND CORE |

## Event binding candidates

| Source | Line | Code excerpt |
|---|---:|---|
| annotation.js | 4 | size();window.addEventListener('resize',size); |
| annotation.js | 5 | canvas.addEventListener('pointerdown',e=>{if(e.button!==0)return;active=true;last=[e.clientX*devicePixelRatio,e.clientY*devicePixelRatio];canvas.setPointerCapture(e.pointerId);}); |
| annotation.js | 6 | canvas.addEventListener('pointermove',e=>{if(!active\|\|!last)return;const next=[e.clientX*devicePixelRatio,e.clientY*devicePixelRatio];ctx.beginPath();ctx.strokeStyle=document.getElementById('ink').value;ctx.lineWidth=Number(document.getElementById('size').value)*devicePixelRatio;ctx.moveTo(...last);ctx.lineTo(...next);ctx.stroke();last=next;}); |
| annotation.js | 7 | canvas.addEventListener('pointerup',()=>{active=false;last=null;});canvas.addEventListener('pointercancel',()=>{active=false;last=null;}); |
| annotation.js | 8 | document.getElementById('clear').addEventListener('click',()=>ctx.clearRect(0,0,canvas.width,canvas.height)); |
| annotation.js | 10 | document.getElementById('exit').addEventListener('click',exit);window.addEventListener('keydown',e=>{if(e.key==='Escape')exit();}); |
| apex-ui.js | 48 | for(const btn of document.querySelectorAll('[data-apex-nav]'))btn.addEventListener('click',()=>axGo(btn.dataset.apexNav)); |
| apex-ui.js | 49 | for(const btn of document.querySelectorAll('[data-apex-action]'))btn.addEventListener('click',async()=>{const fn=APEX[btn.dataset.apexAction];if(typeof fn!=='function')return;btn.disabled=true;const text=btn.textContent;btn.textContent='WORKING…';try{await fn();}catch(err){axToast(err?.message\|\|'Request failed.')}finally{btn.disabled=false;btn.text |
| apex-ui.js | 50 | for(const btn of document.querySelectorAll('[data-apex-mode]'))btn.addEventListener('click',()=>{const mode=btn.dataset.apexMode;for(const name of ['coding','research','meeting','monitor'])document.body.classList.toggle('apex-'+name,name===mode);localStorage.setItem('jarvis_apex_cockpit',mode);axToast(`${mode.toUpperCase()} cockpit layout`);}); |
| apex-ui.js | 52 | document.querySelector('[data-view-link="apex"]')?.addEventListener('click',()=>APEX.reality().catch(e=>axToast(e.message))); |
| apex-ui.js | 53 | document.querySelector('[data-view-link="apex-guardian"]')?.addEventListener('click',()=>APEX.reality().catch(e=>axToast(e.message))); |
| apex-ui.js | 54 | document.addEventListener('jarvis-audio-level',e=>{axLevel=Math.min(1,Math.max(0,Number(e.detail)\|\|0));}); |
| apex-ui.js | 64 | galaxy?.addEventListener('click',selectGalaxy); |
| apex-ui.js | 65 | galaxy?.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();axGo('apex-missions');}}); |
| complete-ui.js | 26 | for(const id of ['completeTheme','completeLayout','completeMotion'])$(id)?.addEventListener('change',theme); |
| complete-ui.js | 34 | btn.addEventListener('click',()=>{steps.splice(i,1);reviewed=null;$('completeExecute').disabled=true;drawSteps()}); |
| complete-ui.js | 132 | root.addEventListener('click',async e=>{ |
| completion-plus-ui.js | 56 | document.querySelectorAll('[data-cp3-action]').forEach(button=>button.addEventListener('click',async()=>{ |
| completion-plus-ui.js | 61 | document.querySelector('[data-view-link="completion"]')?.addEventListener('click',()=>act('status').catch(()=>{})); |
| completion-ui.js | 36 | document.querySelectorAll('[data-cp-action]').forEach(button=>button.addEventListener('click',async()=>{ |
| completion-ui.js | 41 | document.querySelector('[data-view-link="completion"]')?.addEventListener('click',()=>cpAction('status').catch(e=>cpShow('cpStatusOut',e.message))); |
| completion-ui.js | 43 | document.querySelectorAll('[data-cp-nav]').forEach(b=>b.addEventListener('click',()=>document.querySelector(`[data-view-link="${b.dataset.cpNav}"]`)?.click())); |
| cosmos-ui.js | 19 | function cxBtn(root,label,fn){const b=document.createElement('button');b.type='button';b.textContent=label;b.addEventListener('click',async()=>{b.disabled=true;try{await fn();}catch(e){cxAlert(e.message)}finally{b.disabled=false}});root.appendChild(b);return b;} |
| cosmos-ui.js | 69 | for(const btn of document.querySelectorAll('[data-cx-action]'))btn.addEventListener('click',async()=>{ |
| cosmos-ui.js | 77 | const action=CX_NAV_REFRESH[btn.dataset.viewLink];if(action)btn.addEventListener('click',()=>COSMOS[action]().catch(e=>cxAlert(e.message))); |
| cosmos-ui.js | 79 | document.addEventListener('jarvis-audio-level',e=>{cxAudio=Math.max(0,Math.min(1,Number(e.detail)\|\|0));}); |
| cosmos-ui.js | 101 | cxSpace?.addEventListener('click',e=>cxSpaceSelect(e.clientX,e.clientY)); |
| cosmos-ui.js | 102 | cxSpace?.addEventListener('keydown',e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();cxNav(cxNodes[(Math.abs(cxUniverseShift)+1)%cxNodes.length][1]);}if(e.key==='ArrowRight'){cxUniverseShift++;cx('cxUniverseInfo').textContent='NETWORK ROTATION '+cxUniverseShift;}}); |
| eclipse-ui.js | 51 | for(const btn of document.querySelectorAll('[data-ec-action]'))btn.addEventListener('click',async()=>{const action=btn.dataset.ecAction;btn.disabled=true;try{await EC[action]?.();}catch(err){const output=btn.closest('article')?.querySelector('.ec-output');if(output)output.textContent='ERROR: '+(err?.message\|\|String(err));else ecOut('ecCoreOutput',' |
| eclipse-ui.js | 52 | for(const btn of document.querySelectorAll('[data-ec-nav]'))btn.addEventListener('click',()=>ecGo(btn.dataset.ecNav)); |
| eclipse-ui.js | 53 | function drawEcReplay(){const total=ecReplay.length;const e=ecReplay[ecReplayPos];ec('ecReplayCount').textContent=String(total?ecReplayPos+1:0).padStart(2,'0')+' / '+String(total).padStart(2,'0');ec('ecReplayCaption').textContent=e?e.title+' • '+e.at:'No ECLIPSE activity has been recorded yet.';ec('ecReplaySlider').value=ecReplayPos;const host=ec(' |
| eclipse-ui.js | 54 | ec('ecReplaySlider')?.addEventListener('input',e=>{ecReplayPos=Number(e.target.value);drawEcReplay();}); |
| eclipse-ui.js | 55 | ec('ecReplayPlay')?.addEventListener('click',()=>{clearInterval(ecReplayTimer);ecReplayTimer=setInterval(()=>{if(ecReplayPos>=ecReplay.length-1){clearInterval(ecReplayTimer);return;}ecReplayPos++;drawEcReplay();},900);}); |
| eclipse-ui.js | 56 | ec('ecReplayPause')?.addEventListener('click',()=>clearInterval(ecReplayTimer)); |
| eclipse-ui.js | 60 | document.addEventListener('jarvis-audio-level',ev=>{ecAudio=Math.min(1,Math.max(0,Number(ev.detail)\|\|0));}); |
| eclipse-ui.js | 67 | ecAtlas?.addEventListener('click',ecPickAtlas);ecAtlas?.addEventListener('keydown',ev=>{if(ev.key==='Enter'\|\|ev.key===' '){ev.preventDefault();ecGo('eclipse-missions');}}); |
| eclipse-ui.js | 68 | ec('ecMotionToggle')?.addEventListener('click',()=>{ecMotion=!ecMotion;localStorage.setItem('jarvis_eclipse_motion',ecMotion?'on':'off');ec('ecMotionToggle').setAttribute('aria-pressed',String(!ecMotion));ec('ecMotionToggle').textContent=ecMotion?'REDUCE MOTION':'ENABLE MOTION';}); |
| feature-showcase.js | 26 | const more=scNode('button','sc-btn','Details');more.type='button';more.style.marginTop='7px';more.addEventListener('click',()=>scDetail(feature)); |
| feature-showcase.js | 35 | SC('scOpenModule').disabled=false;SC('scOpenModule').onclick=()=>scMove(feature.view); |
| feature-showcase.js | 74 | const row=scNode('li'),input=document.createElement('input');input.type='checkbox';input.setAttribute('aria-label',`Rehearsed: ${title}`);input.checked=scRehearsed.has(i);input.addEventListener('change',()=>{if(input.checked)scRehearsed.add(i);else scRehearsed.delete(i);scDemoCount()}); |
| feature-showcase.js | 75 | const label=scNode('label','',`${i+1}. ${title}`),open=scNode('button','','Open');open.type='button';open.addEventListener('click',()=>scMove(view));row.append(input,label,open);target.append(row); |
| feature-showcase.js | 87 | SC('scSearch').addEventListener('input',scFilter);SC('scVersion').addEventListener('change',scFilter);SC('scStatus').addEventListener('change',scFilter); |
| feature-showcase.js | 88 | SC('scMore').addEventListener('click',()=>{scVisible+=50;scRender()}); |
| feature-showcase.js | 89 | SC('scDownloadCSV').addEventListener('click',scCSV); |
| feature-showcase.js | 90 | SC('scHealthBtn').addEventListener('click',scHealth); |
| feature-showcase.js | 91 | SC('scPresentation').addEventListener('click',()=>{const on=document.body.classList.toggle('sc-presentation');SC('scPresentation').textContent=on?'EXIT PRESENTATION MODE':'PRESENTATION MODE'}); |
| feature-showcase.js | 92 | document.querySelectorAll('[data-showcase-nav]').forEach(button=>button.addEventListener('click',()=>scMove(button.dataset.showcaseNav))); |
| feature-showcase.js | 93 | SC('scResetDemo').addEventListener('click',()=>{scRehearsed=new Set();scInitDemo()}); |
| horizon-ui.js | 124 | for(const button of document.querySelectorAll('[data-hz-action]'))button.addEventListener('click',async()=>{ |
| horizon-ui.js | 130 | for(const button of document.querySelectorAll('[data-hz-nav]'))button.addEventListener('click',()=>hzNavigate(button.dataset.hzNav)); |
| horizon-ui.js | 133 | for(const tile of host.children){tile.addEventListener('dragstart',()=>{dragged=tile;tile.classList.add('hz-dragged');});tile.addEventListener('dragend',()=>{tile.classList.remove('hz-dragged');dragged=null;});tile.addEventListener('dragover',e=>e.preventDefault());tile.addEventListener('drop',e=>{e.preventDefault();if(dragged&&dragged!==tile){host |
| horizon-ui.js | 136 | hz('hzAvatarHue')?.setAttribute('min','0');hz('hzAvatarHue')?.setAttribute('max','360');hz('hzAvatarHue')?.addEventListener('input',hzAvatarUpdate); |
| horizon-ui.js | 137 | hz('hzAvatarStyle')?.addEventListener('change',hzAvatarUpdate); |
| horizon-ui.js | 140 | window.addEventListener('beforeunload',()=>{HA.stopEye();HA.gamepadOff();}); |
| hud.js | 26 | $$('[data-view-link]').forEach(el=>el.addEventListener('click',(e)=>{e.preventDefault();navigate(el.dataset.viewLink);})); |
| hud.js | 27 | $$('[data-nav]').forEach(el=>el.addEventListener('click',()=>navigate(el.dataset.nav))); |
| hud.js | 36 | $$('[data-quick]').forEach(el=>el.addEventListener('click',()=>executeQuick(el.dataset.quick))); |
| hud.js | 37 | $('#quickSend').addEventListener('click',()=>{const input=$('#quickPrompt');executeQuick(input.value);input.value='';}); |
| hud.js | 38 | $('#quickPrompt').addEventListener('keydown',e=>{if(e.key==='Enter'){$('#quickSend').click();}}); |
| hud.js | 98 | $('#copyChat').addEventListener('click',async()=>{ |
| hud.js | 104 | $('#clearChat').addEventListener('click',()=>{ |
| hud.js | 117 | $$('[data-theme]').forEach(el=>el.addEventListener('click',()=>{setTheme(el.dataset.theme);notify('Accent updated');})); |
| hud.js | 126 | motionToggle.addEventListener('click',()=>setMotion(!motionToggle.classList.contains('on'))); |
| hud.js | 135 | voiceToggle.addEventListener('click',()=>{ $('#ja-speech-toggle')?.click(); syncVoiceSetting(); notify(voiceToggle.classList.contains('on')?'Spoken replies enabled':'Spoken replies disabled'); }); |
| hud.js | 136 | $('#stopSpeech').addEventListener('click',()=>{ $('#ja-stop-speaking')?.click();notify('Speech stopped'); }); |
| hud.js | 140 | $('#checkNow').addEventListener('click',async()=>{ |
| hud.js | 197 | b.addEventListener('mouseenter',()=>{selected=index;$$('.palette-row').forEach((e,i)=>e.classList.toggle('selected',i===selected));}); |
| hud.js | 198 | b.addEventListener('click',()=>{closePalette();item.run();});paletteList.appendChild(b); |
| hud.js | 203 | $('#openPalette').addEventListener('click',openPalette); |
| hud.js | 204 | backdrop.addEventListener('pointerdown',e=>{if(e.target===backdrop)closePalette();}); |
| hud.js | 205 | paletteSearch.addEventListener('input',()=>{selected=0;renderPalette();}); |
| hud.js | 206 | paletteSearch.addEventListener('keydown',e=>{ |
| hud.js | 211 | document.addEventListener('keydown',e=>{ |
| infinity-3d.js | 12 | b.addEventListener('click',()=>{currentMode=b.dataset.infCore;localStorage.setItem(MODE_KEY,currentMode);coreStage.dataset.infinityMode=currentMode;document.querySelectorAll('[data-inf-core]').forEach(btn=>btn.classList.toggle('selected',btn.dataset.infCore===currentMode));for(const draw of drawers)draw.update(currentMode);}); |
| infinity-core-ui.js | 63 | for(const button of document.querySelectorAll('[data-ic-action]'))button.addEventListener('click',async()=>{if(button.disabled)return;const action=button.dataset.icAction;button.disabled=true;const before=button.textContent;button.textContent='PROCESSING…';try{if(typeof IC[action]!=='function')throw Error('Unknown action');await IC[action]()}catch( |
| infinity-core-ui.js | 64 | for(const button of document.querySelectorAll('[data-ic-nav]'))button.addEventListener('click',()=>icNav(button.dataset.icNav)); |
| infinity-core-ui.js | 76 | (function neuronMap(){const canvas=ic('icUniverse');if(!canvas)return;const g=canvas.getContext('2d');if(!g)return;const spots=[{x:.21,y:.24,name:'MISSIONS',view:'infinity-missions'},{x:.69,y:.2,name:'WORKSPACE',view:'infinity-workspace'},{x:.5,y:.53,name:'CORE',view:'infinity-core'},{x:.8,y:.72,name:'DEVICES',view:'infinity-devices'},{x:.24,y:.78, |
| infinity-core-ui.js | 78 | for(const view of ['infinity-core','infinity-missions','infinity-guardian'])document.querySelector(`[data-view-link="${view}"]`)?.addEventListener('click',()=>{if(view==='infinity-core')IC.status().catch(()=>{});if(view==='infinity-missions')IC.goals().catch(()=>{});if(view==='infinity-guardian')IC.reliability().catch(()=>{})}); |
| infinity-ui.js | 22 | if(buttons.length){const actions=document.createElement('div');actions.className='omega-actions';buttons.forEach(([label,fn])=>{const b=document.createElement('button');b.textContent=label;b.addEventListener('click',fn);actions.append(b);});box.append(actions);}root.append(box);return box;} |
| infinity-ui.js | 36 | $inf('infinityOverlay')?.addEventListener('click',overlayToggle); |
| infinity-ui.js | 37 | $inf('infOverlayHero')?.addEventListener('click',overlayToggle); |
| infinity-ui.js | 38 | document.querySelectorAll('[data-infinity-nav]').forEach(btn=>btn.addEventListener('click',()=>{ |
| infinity-ui.js | 42 | $inf('infTeamRun').addEventListener('click',async()=>{ |
| infinity-ui.js | 50 | $inf('infTranslate').addEventListener('click',async()=>{ |
| infinity-ui.js | 56 | $inf('infSpeakTranslation').addEventListener('click',()=>{ |
| infinity-ui.js | 61 | $inf('infRoute').addEventListener('click',async()=>{ |
| infinity-ui.js | 65 | $inf('infBenchmark').addEventListener('click',async()=>{ |
| infinity-ui.js | 71 | $inf('infCodeInspect').addEventListener('click',async()=>{ |
| infinity-ui.js | 80 | $inf('infRecordStart').addEventListener('click',()=>{recorder.active=true;recorder.steps=[];$inf('infRecordStart').disabled=true;$inf('infRecordStop').disabled=false; |
| infinity-ui.js | 82 | $inf('omegaStepAdd')?.addEventListener('click',()=>{ |
| infinity-ui.js | 90 | $inf('infRecordStop').addEventListener('click',async()=>{ |
| infinity-ui.js | 99 | $inf('infClipboardRead').addEventListener('click',async()=>{ |
| infinity-ui.js | 105 | $inf('infClipboardSummarize').addEventListener('click',async()=>{ |
| infinity-ui.js | 126 | $inf('infProactive').addEventListener('change',()=>{localStorage.setItem('jarvis_infinity_watch',String($inf('infProactive').checked));$inf('infWatchNotice').textContent=$inf('infProactive').checked?'CPU watch enabled while JARVIS is open.':'Monitoring is off by default.';}); |
| infinity-ui.js | 128 | $inf('infModelProbe').addEventListener('click',async()=>{ |
| infinity-ui.js | 154 | $inf('infNodeAdd').addEventListener('click',async()=>{ |
| infinity-ui.js | 159 | $inf('infNodeLink').addEventListener('click',async()=>{ |
| infinity-ui.js | 177 | $inf('infVaultSave').addEventListener('click',async()=>{ |
| infinity-ui.js | 193 | $inf('infSnapshotBrowse').addEventListener('click',async()=>{ |
| infinity-ui.js | 198 | $inf('infSnapshotSave').addEventListener('click',async()=>{ |
| infinity-ui.js | 208 | const b=document.createElement('button');b.textContent=t.enabled?'DISABLE':'ENABLE';b.title='Toggle this Infinity module';b.addEventListener('click',async()=>{ |
| infinity-ui.js | 214 | $inf('infToolsRefresh').addEventListener('click',toolsRefresh); |
| infinity-ui.js | 215 | $inf('infRecovery').addEventListener('click',async()=>{ |
| infinity-ui.js | 231 | menu.value=localStorage.getItem('jarvis_infinity_voice_style')\|\|'neutral';menu.addEventListener('change',()=>{localStorage.setItem('jarvis_infinity_voice_style',menu.value);infStatus('Voice style updated for future spoken replies.');});picker.append(menu); |
| infinity-ui.js | 237 | infinityNav?.addEventListener('click',()=>infinityHealth()); |
| infinity-ui.js | 238 | securityNav?.addEventListener('click',()=>{graphRefresh();vaultRefresh();snapshotsRefresh();toolsRefresh();}); |
| infinity-ui.js | 252 | $inf('infVisionRead')?.addEventListener('click',async()=>{ |
| infinity-ui.js | 259 | $inf('infVisionPlan')?.addEventListener('click',async()=>{ |
| infinity-ui.js | 277 | $inf('infSkillsRefresh')?.addEventListener('click',skillsRefresh); |
| infinity-ui.js | 278 | securityNav?.addEventListener('click',skillsRefresh); |
| infinity-ui.js | 279 | $inf('infDebugExplain')?.addEventListener('click',async()=>{ |
| infinity-ui.js | 286 | $inf('infVisionExecute')?.addEventListener('click',async()=>{ |
| infinity-ui.js | 298 | $inf('infLiveCaptions').addEventListener('change',()=>{localStorage.setItem('jarvis_infinity_captions',String($inf('infLiveCaptions').checked));infStatus($inf('infLiveCaptions').checked?'Voice command translation enabled.':'Voice command captions disabled.');}); |
| infinity-ui.js | 300 | document.addEventListener('jarvis-voice-command',async event=>{ |
| main.js | 126 | ipcMain.handle('jarvis:eclipse:tray',event=>{ |
| main.js | 137 | ipcMain.handle('jarvis:prime:fullscreen',primeFullScreen); |
| main.js | 138 | ipcMain.handle('jarvis:prime:monitor-layout',primeMonitorLayout); |
| main.js | 139 | ipcMain.handle('jarvis:cosmos:session:save',cosmosSessionWrite); |
| main.js | 140 | ipcMain.handle('jarvis:cosmos:session:load',event=>{if(!mainWindow\|\|event.sender!==mainWindow.webContents)throw Error('Main JARVIS window required.');return cosmosSessionRead();}); |
| main.js | 141 | ipcMain.handle('jarvis:choose-document',async()=>{ |
| main.js | 148 | ipcMain.handle('jarvis:overlay:toggle',()=>toggleOverlay()); |
| main.js | 149 | ipcMain.handle('jarvis:quantum:annotate',event=>{ |
| main.js | 152 | ipcMain.handle('jarvis:quantum:annotate-close',event=>{ |
| main.js | 156 | ipcMain.handle('jarvis:quantum:layout',event=>{ |
| main.js | 159 | ipcMain.handle('jarvis:quantum:external',async(event,raw)=>{ |
| main.js | 166 | ipcMain.handle('jarvis:overlay:close',()=>{if(overlayWindow&&!overlayWindow.isDestroyed())overlayWindow.close();return true;}); |
| main.js | 167 | ipcMain.handle('jarvis:overlay:focus',()=>{if(!mainWindow\|\|mainWindow.isDestroyed())return false; |
| main.js | 169 | ipcMain.handle('jarvis:overlay:prompt',(_event,text)=>{ |
| main.js | 174 | ipcMain.handle('jarvis:clipboard:read',event=>{ |
| nebula-ui.js | 49 | for(const button of document.querySelectorAll('[data-nb-action]')){button.addEventListener('click',async()=>{button.disabled=true;const label=button.textContent;button.textContent='WORKING…';try{const action=button.dataset.nbAction;if(typeof NB[action]!=='function')throw Error('Unsupported action '+action);await NB[action]();}catch(e){const output= |
| nebula-ui.js | 50 | for(const button of document.querySelectorAll('[data-nb-nav]'))button.addEventListener('click',()=>nbGo(button.dataset.nbNav)); |
| nebula-ui.js | 51 | for(const view of ['nebula','nebula-missions','nebula-guard'])document.querySelector(`[data-view-link="${view}"]`)?.addEventListener('click',()=>{if(view==='nebula')NB.status().catch(()=>{});if(view==='nebula-missions')NB.missions().catch(()=>{});if(view==='nebula-guard')NB.readiness().catch(()=>{});}); |
| nebula-ui.js | 63 | space?.addEventListener('click',e=>{const b=space.getBoundingClientRect(),x=(e.clientX-b.left)*space.width/b.width,y=(e.clientY-b.top)*space.height/b.height;const hit=nbNodes.find(n=>Math.hypot(x-space.width*n.x,y-space.height*n.y)<37);if(hit)nbGo(hit.view);}); |
| nebula-ui.js | 64 | space?.addEventListener('keydown',e=>{if(e.key==='Enter'\|\|e.key===' '){e.preventDefault();nbGo('nebula-missions');}}); |
| nebula-ui.js | 65 | document.addEventListener('jarvis-audio-level',e=>{nbAudio=Math.max(0,Math.min(1,Number(e.detail)\|\|0));}); |
| nexus-ui.js | 18 | function attach(id, callback){el(id)?.addEventListener('click',callback);} |
| nexus-ui.js | 65 | const done=document.createElement('button');done.textContent='DONE';done.addEventListener('click',async()=>{ |
| nexus-ui.js | 70 | runButton.addEventListener('click',async()=>{ |
| nexus-ui.js | 250 | action.addEventListener('click',async()=>{ |
| nexus-ui.js | 286 | el('nx-language').addEventListener('change',()=>{ |
| nexus-ui.js | 291 | el('nx-locale').addEventListener('change',()=>{ |
| nexus-ui.js | 301 | el('nx-vosk-model').addEventListener('change',()=>{ |
| nexus-ui.js | 310 | stage?.addEventListener('pointermove',event=>{ |
| nexus-ui.js | 316 | stage?.addEventListener('pointerleave',()=>{el('orb').style.transform='';}); |
| nexus-ui.js | 318 | document.addEventListener('jarvis-audio-level',event=>{ |
| nexus-ui.js | 326 | window.addEventListener('beforeunload',cameraOff); |
| nexus-ui.js | 338 | glowSlider.addEventListener('input',()=>applyGlow(glowSlider.value)); |
| nexus-ui.js | 339 | zoomSlider.addEventListener('input',()=>applyZoom(zoomSlider.value)); |
| omega-ui.js | 18 | function omegaButton(parent,label,callback){const b=document.createElement('button');b.textContent=label;b.addEventListener('click',callback);parent.append(b);return b;} |
| omega-ui.js | 38 | oe('omegaScanModels').addEventListener('click',omegaModels); |
| omega-ui.js | 54 | oe('omegaStepAction').addEventListener('change',omegaStepControls); |
| omega-ui.js | 65 | oe('omegaStepAdd').addEventListener('click',()=>{ |
| omega-ui.js | 77 | oe('omegaSkillReset').addEventListener('click',()=>{omegaState.draft=[];omegaRenderDraft();oe('omegaSkillName').value='';}); |
| omega-ui.js | 107 | oe('omegaSkillRefresh').addEventListener('click',omegaBlueprints); |
| omega-ui.js | 108 | oe('omegaSkillSave').addEventListener('click',async()=>{ |
| omega-ui.js | 138 | oe('omegaJournalRefresh').addEventListener('click',omegaJournal); |
| omega-ui.js | 139 | oe('omegaJournalExport').addEventListener('click',async()=>{ |
| omega-ui.js | 150 | oe('omegaJournalClear').addEventListener('click',async()=>{ |
| omega-ui.js | 177 | document.addEventListener('jarvis-system-data',event=>{ |
| omega-ui.js | 182 | window.addEventListener('resize',omegaScopeDraw); |
| omega-ui.js | 191 | oe('omegaFocus').addEventListener('click',()=>omegaSetMode('focus',!document.body.classList.contains('omega-focus'))); |
| omega-ui.js | 192 | oe('omegaCinema').addEventListener('click',()=>omegaSetMode('cinema',!document.body.classList.contains('omega-cinema'))); |
| omega-ui.js | 193 | oe('omegaPresetFocus').addEventListener('click',()=>oe('omegaFocus').click()); |
| omega-ui.js | 194 | oe('omegaPresetCinema').addEventListener('click',()=>oe('omegaCinema').click()); |
| omega-ui.js | 195 | oe('omegaEndSessions').addEventListener('click',async()=>{ |
| omega-ui.js | 209 | oe('omegaPresetCyber').addEventListener('click',()=>omegaTheme('blue')); |
| omega-ui.js | 210 | oe('omegaPresetCrimson').addEventListener('click',()=>omegaTheme('crimson')); |
| omega-ui.js | 211 | oe('omegaPresetIce').addEventListener('click',()=>omegaTheme('ice')); |
| omega-ui.js | 237 | document.querySelector('[data-view-link="omega"]')?.addEventListener('click',()=>{omegaScopeDraw();omegaJournal();omegaBlueprints();}); |
| overlay.js | 2 | document.querySelector('#close').addEventListener('click',()=>api?.closeOverlay()); |
| overlay.js | 3 | document.querySelector('#open').addEventListener('click',()=>api?.focusChat()); |
| overlay.js | 6 | document.querySelector('#send').addEventListener('click',send); |
| overlay.js | 7 | input.addEventListener('keydown',event=>{if(event.key==='Enter')send();}); |
| prime-ui.js | 21 | function primeRow(root,title,subtitle,buttons=[]){const div=document.createElement('div');div.className='cx-item';const text=document.createElement('div'),head=document.createElement('strong'),desc=document.createElement('span');head.textContent=title;desc.textContent=subtitle;text.append(head,desc);div.append(text);for(const [label,action] of butt |
| prime-ui.js | 65 | for(const button of document.querySelectorAll('[data-prime-nav]'))button.addEventListener('click',()=>primeNav(button.dataset.primeNav)); |
| prime-ui.js | 66 | for(const button of document.querySelectorAll('[data-prime-action]'))button.addEventListener('click',async()=>{ |
| prime-ui.js | 72 | document.querySelector(`[data-view-link="${view}"]`)?.addEventListener('click',()=>PRIME[action]().catch(()=>{})); |
| prime-ui.js | 74 | document.addEventListener('jarvis-audio-level',e=>{primeVoiceLevel=Math.min(1,Math.max(0,Number(e.detail)\|\|0))}); |
| prime-ui.js | 100 | pNodes?.addEventListener('click',e=>{const b=pNodes.getBoundingClientRect(),x=(e.clientX-b.left)*pNodes.width/b.width,y=(e.clientY-b.top)*pNodes.height/b.height;const p=pPositions.find(a=>Math.hypot(a.x-x,a.y-y)<a.radius+18);if(p)primeNav(p.view)}); |
| prime-ui.js | 101 | pNodes?.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();primeNav('prime-brain')}else if(e.key==='ArrowRight'){e.preventDefault();primeNav('prime-engineering')}}); |
| pro-ui.js | 7 | window.addEventListener('jarvis:local-session',event=>{const token=event.detail?.token;authSession=typeof token==='string'&&token.length<200?token:null;}); |
| pro-ui.js | 37 | button.textContent=value?'DISABLE':'ENABLE';button.onclick=async()=>{if(!confirm(`Change ${name} to ${value?'disabled':'enabled'}? This affects selected JARVIS routes, not Windows permissions.`))return; |
| pro-ui.js | 60 | root.addEventListener('click',async event=>{ |
| quantum-ui.js | 44 | async taskRefresh(){const d=await qFetch('/tasks');const root=q('qTasks');root.replaceChildren();for(const t of d.tasks){const row=qDiv(root,'q-item');const info=qDiv(row,'q-task-info');qDiv(info,'',t.kind+' · '+t.status);qDiv(info,'',t.created);if(t.status==='pending'){const btn=document.createElement('button');btn.textContent='REVIEW & RUN';btn.o |
| quantum-ui.js | 52 | async permissions(){const d=await qFetch('/permissions');const root=q('qPermissions');root.replaceChildren();for(const x of d.items){const row=qDiv(root,'q-item');const label=document.createElement('label');label.textContent=x.name;const cb=document.createElement('input');cb.type='checkbox';cb.checked=x.enabled;cb.setAttribute('aria-label',x.name); |
| quantum-ui.js | 64 | document.querySelectorAll('[data-q-action]').forEach(btn=>btn.addEventListener('click',async()=>{ |
| quantum-ui.js | 69 | for(const [id,key]of [['qRate','jarvis_v7_voice_rate'],['qPitch','jarvis_v7_voice_pitch']]){q(id).value=localStorage.getItem(key)\|\|1;q(id).addEventListener('input',()=>q(id+'Value').textContent=Number(q(id).value).toFixed(2));q(id).dispatchEvent(new Event('input'));} |
| quantum-ui.js | 72 | el.addEventListener('change',()=>{localStorage.setItem(key,String(el.checked));document.body.classList.toggle(cls,el.checked);}); |
| quantum-ui.js | 74 | document.addEventListener('jarvis-audio-level',e=>qAudio=Number(e.detail)\|\|0); |
| quantum-ui.js | 108 | qCity.addEventListener('click',event=>{ |
| quantum-ui.js | 127 | document.querySelector('[data-view-link="quantum-guard"]')?.addEventListener('click',()=>QACT.permissions().catch(e=>qToast(e.message))); |
| quantum-ui.js | 128 | document.querySelector('[data-view-link="quantum"]')?.addEventListener('click',()=>QACT.diagnostics().catch(()=>{})); |
| quantum-ui.js | 129 | document.querySelector('[data-view-link="quantum-lab"]')?.addEventListener('click',()=>QACT.taskRefresh().catch(()=>{})); |
| quantum-ui.js | 131 | window.addEventListener('beforeunload',()=>{qMicStream?.getTracks().forEach(track=>track.stop());}); |
| quantum-ui.js | 132 | for(const nav of document.querySelectorAll('[data-view-link]'))nav.addEventListener('click',()=>{if(qMicStream){qMicStream.getTracks().forEach(track=>track.stop());qMicStream=null;qMicContext?.close();qMicContext=null;qPrint('qMicResult','Preview stopped on navigation.');}}); |
| renderer.js | 338 | sendButton.addEventListener("click", () => { |
| renderer.js | 342 | promptInput.addEventListener("keydown", (event) => { |
| renderer.js | 349 | micButton.addEventListener("click", () => { |
| renderer.js | 431 | toggle.addEventListener("click", () => { |
| renderer.js | 444 | stopButton.addEventListener("click", stopSpeaking); |
| renderer.js | 477 | ja("ja-open-app").addEventListener("click", async () => { |
| renderer.js | 488 | ja("ja-open-url").addEventListener("click", async () => { |
| renderer.js | 499 | ja("ja-search-btn").addEventListener("click", async () => { |
| renderer.js | 506 | ja("ja-type").addEventListener("click", async () => { |
| renderer.js | 582 | edit.addEventListener("click", async () => { |
| renderer.js | 600 | remove.addEventListener("click", async () => { |
| renderer.js | 631 | jm("jm-refresh").addEventListener("click", () => { jm("jm-search").value = ""; loadMemories(); }); |
| renderer.js | 632 | jm("jm-search-btn").addEventListener("click", () => loadMemories(jm("jm-search").value)); |
| renderer.js | 633 | jm("jm-search").addEventListener("keydown", (event) => { |
| renderer.js | 638 | ja("ja-control").addEventListener("click", async () => { |
| singularity-ui.js | 38 | const reveal=sgElement('button','CHECK ANSWER');reveal.type='button';const result=sgElement('small','');reveal.addEventListener('click',()=>{result.textContent=select.value===''?'Select an answer first.':Number(select.value)===q.answer_index?'Correct.':'Try again — review your source notes.';});row.append(select,reveal,result); |
| singularity-ui.js | 48 | row.classList.add('sg-permission');const title=sgElement('span',x.name);const label=document.createElement('label');label.className='sg-switch';const cb=document.createElement('input');cb.type='checkbox';cb.checked=x.enabled;cb.setAttribute('aria-label',x.name);cb.addEventListener('change',async()=>{ |
| singularity-ui.js | 77 | document.querySelectorAll('[data-sg-action]').forEach(btn=>btn.addEventListener('click',async()=>{ |
| singularity-ui.js | 88 | sg('sgAmbient').value=localStorage.getItem('jarvis_v6_ambient')\|\|'auto';sg('sgAmbient').addEventListener('change',sgAmbient);sgAmbient();setInterval(()=>{if(sg('sgAmbient').value==='auto')sgAmbient();},120000); |
| singularity-ui.js | 95 | sg('sgBootSkip').addEventListener('click',()=>{clearInterval(sgBoot.timer);sg('sgBoot').hidden=true;}); |
| singularity-ui.js | 99 | const row=document.createElement('div');row.className='sg-key-row';for(const letter of line){const button=sgElement('button',letter);button.type='button';button.addEventListener('click',()=>sg('sgKeyboardText').value+=letter.toLowerCase());row.append(button);}sg('sgKeyboard').append(row); |
| singularity-ui.js | 101 | const btn=sgElement('button',label);btn.type='button';btn.addEventListener('click',()=>{const e=sg('sgKeyboardText');e.value=value==='BACK'?e.value.slice(0,-1):e.value+value;});sg('sgKeyboard').append(btn); |
| singularity-ui.js | 109 | tile.addEventListener('keydown',e=>{if(e.key==='Enter'\|\|e.key===' '){e.preventDefault();document.querySelector(`[data-view-link="${tile.dataset.target}"]`)?.click();}}); |
| singularity-ui.js | 110 | tile.addEventListener('pointerdown',e=>{if(e.button!==0)return;const b=bounds.getBoundingClientRect();const item=tile.getBoundingClientRect();drag={tile,startX:e.clientX,startY:e.clientY,left:item.left-b.left,top:item.top-b.top,moved:false};tile.setPointerCapture(e.pointerId);tile.classList.add('dragging');}); |
| singularity-ui.js | 111 | tile.addEventListener('pointermove',e=>{if(!drag\|\|drag.tile!==tile)return;const b=bounds.getBoundingClientRect();const dx=e.clientX-drag.startX,dy=e.clientY-drag.startY;if(Math.hypot(dx,dy)>5)drag.moved=true; |
| singularity-ui.js | 113 | tile.addEventListener('pointerup',e=>{if(!drag\|\|drag.tile!==tile)return;tile.classList.remove('dragging');if(!drag.moved){document.querySelector(`[data-view-link="${tile.dataset.target}"]`)?.click();}else{ |
| singularity-ui.js | 115 | drag=null;});tile.addEventListener('pointercancel',()=>{tile.classList.remove('dragging');drag=null;}); |
| singularity-ui.js | 126 | map.addEventListener('click',event=>{const b=map.getBoundingClientRect();const x=(event.clientX-b.left)/b.width,y=(event.clientY-b.top)/b.height; |
| singularity-ui.js | 129 | sg('sgGesture').addEventListener('change',()=>{const map=JSON.parse(localStorage.getItem('jarvis_v6_gestures')\|\|'{}');const fallbacks={open_palm:'stop',point:'chat',fist:'dashboard'};sg('sgGestureAction').value=map[sg('sgGesture').value]\|\|fallbacks[sg('sgGesture').value];});sg('sgGesture').dispatchEvent(new Event('change')); |
| singularity-ui.js | 141 | session.requestAnimationFrame(frame);sgWrite('sgXRResult','Immersive ring demo launched. Exit using the headset system controls.');session.addEventListener('end',()=>sgWrite('sgXRResult','Immersive session ended.')); |
| singularity-ui.js | 144 | document.querySelector('[data-view-link="aegis"]')?.addEventListener('click',()=>{SG_ACTIONS.permissions().catch(e=>sgToast(e.message));}); |
| stable-ui.js | 26 | const remove=document.createElement('button');remove.textContent='REMOVE';remove.type='button';remove.addEventListener('click',()=>{draft.splice(i,1);reviewed=null;$('stableExecute').disabled=true;renderDraft()}); |
| stable-ui.js | 97 | for(const button of document.querySelectorAll('[data-stable-action]'))button.addEventListener('click',async()=>{ |
| stable-ui.js | 103 | for(const button of document.querySelectorAll('[data-stable-nav]'))button.addEventListener('click',()=>nav(button.dataset.stableNav)); |
| stable-ui.js | 104 | $('stablePrompt')?.addEventListener('keydown',e=>{if(e.key==='Enter')document.querySelector('[data-stable-action="route"]')?.click()}); |
| stable-ui.js | 109 | checkbox.addEventListener('change',()=>applyMotion(checkbox.checked)); |
| stable-ui.js | 110 | document.querySelector('[data-view-link="stable"]')?.addEventListener('click',()=>health().catch(e=>{output('stableCoreState','Backend offline: '+e.message);$('stableBackend').textContent='OFFLINE'})); |
| titan-ui.js | 59 | for(const button of document.querySelectorAll('[data-titan-nav]'))button.addEventListener('click',()=>nav(button.dataset.titanNav)); |
| titan-ui.js | 60 | for(const button of document.querySelectorAll('[data-titan-action]'))button.addEventListener('click',async()=>{const name=button.dataset.titanAction,fn=TITAN[name];if(typeof fn!=='function')return;button.disabled=true;const original=button.textContent;button.textContent='PROCESSING…';try{await fn();}catch(e){toast(e.message);}finally{button.disable |
| titan-ui.js | 61 | for(const button of document.querySelectorAll('[data-titan-mode]'))button.addEventListener('click',()=>{const mode=button.dataset.titanMode;for(const name of ['coding','research','devices','focus'])document.body.classList.toggle('titan-'+name,name===mode);localStorage.setItem('jarvis_titan_workspace',mode);out('titanLayoutOut',{ok:true,mode,notice: |
| titan-ui.js | 64 | for(const [view,fn] of [['titan','status'],['titan-mind','profiles'],['titan-engineering','widgetList'],['titan-guardian','activity'],['titan-devices','wearableList']])document.querySelector(`[data-view-link="${view}"]`)?.addEventListener('click',()=>TITAN[fn]().catch(e=>toast(e.message))); |
| titan-ui.js | 65 | function startBoot(){const boot=document.createElement('div');boot.className='titan-boot';boot.setAttribute('role','dialog');boot.setAttribute('aria-label','TITAN startup diagnostics');const box=document.createElement('div');box.className='titan-boot-box';const kicker=document.createElement('small');kicker.textContent='J.A.R.V.I.S. // GENERATION TE |
| titan-ui.js | 79 | orbit?.addEventListener('click',e=>{const b=orbit.getBoundingClientRect(),x=(e.clientX-b.left)*orbit.width/b.width,y=(e.clientY-b.top)*orbit.height/b.height;const match=titanTargets.find(n=>Math.hypot(n.px-x,n.py-y)<n.size+22);if(match)nav(match.view);}); |
| titan-ui.js | 80 | orbit?.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();nav('titan-mind')}if(e.key==='ArrowRight'){e.preventDefault();nav('titan-engineering')}}); |
| titan-ui.js | 81 | document.addEventListener('jarvis-audio-level',e=>{titanLevel=Math.max(0,Math.min(1,Number(e.detail)\|\|0));}); |
| v19-ui.js | 30 | root.addEventListener('click',async event=>{const nav=event.target.closest('[data-v19-nav]');if(nav){document.querySelector(`[data-view-link="${nav.dataset.v19Nav}"]`)?.click();return} |
## Expanded source archive

Replacement desktop-source.zip was readable; 55 JS/CJS/HTML/CSS/JSON source/config files inspected (including catalog and lockfile). No Electron/Chromium launch or dynamic control tests performed. Original static control counts remain candidates rather than verified runtime totals.
