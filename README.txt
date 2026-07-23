Created by Engineer Nikolay Nikolov, a.k.a Nikec
Senior Production Support Engineer
Sofia, Bulgaria
Nikolay.nikolov@ipsos.com

Version 1.03
================================================================================
                    HEALTHCHECK AUTOMATION - USER GUIDE
================================================================================

OVERVIEW:
---------
This tool automates the complete end-to-end survey deployment health check
process across Market Manager servers. Duration: 5-8 minutes per server.


WHAT IT DOES:
-------------
1. Renames and prepares survey files (.mdd, .mqd)
2. Creates new project on selected server
3. Uploads participant sample and survey files
4. Configures Launch settings (Active, Sample Management, Quotas)
5. Tests live survey with authentication
6. Tests Phone/CATI functionality
7. Verifies Quotas menu and Quota_Q1_SA button
8. Tests Export Data and Survey Results
9. Takes 15+ screenshots at key checkpoints


REQUIREMENTS:
-------------
✅ Google Chrome (latest version) - MUST be installed and updated
✅ Notepad++ (optional) - Opens files automatically for verification
❌ Python - NOT required (standalone .exe ~28MB includes all dependencies)

Windows: Windows 10/11 (64-bit)
Network: VPN connection may be required for some servers


SERVERS:
--------
The tool supports 10 Market Manager environments:

1. Global MM Prod Staging: mmstg.ipsosinteractive.com
2. Global MM Prod Production: mm.ipsosinteractive.com
3. MM EU Prod Staging: eustgmm.ipsosinteractive.com
4. MM EU Prod Production: eumm.ipsosinteractive.com
5. MM Dev Staging: dstgmm.ipsosinteractive.com
6. MM Dev Production: dwebmm.ipsosinteractive.com
7. MM Test Staging: tstgmm.ipsosinteractive.com
8. MM Test Production: twebmm.ipsosinteractive.com
9. Global Online Prod Staging (no CATI): stgacc751.ipsosinteractive.com
10. Global Online Prod Production (no CATI): online751-prod.ipsosinteractive.com

Select the appropriate server when prompted at startup.

⚠️ IMPORTANT CATI BEHAVIOR:
   • Servers 9 and 10 do NOT support CATI functionality.
     If you select one of these servers and choose CATI=Yes, the tool will
     display a warning and ask for confirmation before proceeding.
   
   • Servers 2 and 4 (Production environments) use dedicated CATI servers:
     - Server 2: Uses mm-cati.ipsosinteractive.com for Phone Participants
     - Server 4: Uses eumm-cati.ipsosinteractive.com for Phone Participants
     The tool automatically opens a separate window, logs in, and conducts
     the CATI test on these dedicated servers.
   
   • Other servers (1, 3, 5-8): Use standard Phone Participants on main server


USERNAME OPTIONS:
-----------------
Available preset usernames (select 1-4):
1. Nikec
2. Mariyan
3. KrasiTest
4. Ivaylo

Option 0: Enter custom username
- Format: username.familyname (WITHOUT "ipsosgroup\")
- Example: If full username is "ipsosgroup\john.doe", enter only "john.doe"
- The tool automatically adds "ipsosgroup\" prefix


PROJECT NAMING:
---------------
When prompted for Project ID:
- Enter a custom name (e.g., "MyHealthCheck2026")
- Press ENTER for default: TestEvent<DDMMYY> (e.g., TestEvent200126)
- Must be unique - delete existing projects with same ID before running

Files are automatically renamed to match your project ID.


REQUIRED FILES & FOLDERS:
-------------------------
Before running:

📁 HealthCheck_Automation.exe
📁 WorkFiles/
   ├── YourSurvey.mdd (any name - will be renamed)
   ├── YourSurvey.mqd (any name - will be renamed)
   └── TestSample_UPLOAD.txt (EXACT name required)


HOW TO RUN:
-----------
1. Double-click HealthCheck_Automation.exe
2. Select server (0-10, or enter custom URL)
3. Select username (0-4) or enter custom (without "ipsosgroup\")
4. Enter password (visible on screen, NOT saved)
5. Enter project ID or press ENTER for default (TestEvent<DDMMYY>)
6. Choose CATI mode (Yes/No) - Note: Servers 9 & 10 don't support CATI
7. Wait while automation runs (DO NOT interact with browser)
8. Check results when "Automation script completed successfully!" appears


OUTPUT:
-------
After execution, two folders are automatically created:

📄 Temp\Log.txt
   - Complete execution log with timestamps
   - Total duration displayed in minutes and seconds
   - All console output captured here
   - Use for debugging and verification

📸 Output Files for Check\Screenshots\
   - 15+ screenshots from key workflow steps
   - Named by activity (e.g., Activity_Participants.png)
   - Use to verify automation completed correctly
   - Screenshots include:
     * Activity_Participants
     * Activity_Participants_Uploaded
     * Activity_Launch
     * Launch_Sample_Management_Tab
     * Launch_Quota_Tab
     * Activity_Quotas
     * Activity_Quotas_Q1_SA
     * Survey_After_Authentication
     * Survey_Completed
     * Phone_Participants_Next_Contact (or CATI_PreTest_* for servers 2 & 4)
     * Survey_Results_DataCollection_Status
   
   Additional screenshots for Servers 2 & 4 with CATI:
     * CATI_PreTest_After_Login
     * CATI_PreTest_Project_Main_Page
     * CATI_PreTest_Next_Contact
     * CATI_PreTest_Monitoring_Consent
     * CATI_PreTest_Interview_Started
     * CATI_PreTest_Interview_Completed

Note: Temp folder is automatically deleted at the start of each run.


EXECUTION FLOW:
---------------
The automation follows this sequence:
1. File Preparation (10-20 sec) - Renames files, creates ZIP
2. Login & Project Creation (30-45 sec) - Creates project on server
3. File Upload (30-60 sec) - Uploads ZIP and checks in files
4. Participants Upload (30-45 sec) - Imports sample file
5. Launch Configuration (60-90 sec) - Sets Active, Sample Management, Quotas
6. Survey Testing (90-120 sec) - Completes live survey with ID 1001
7. CATI Testing (60-90 sec) - Tests Phone Participants workflow:
   • Servers 2 & 4 (if CATI=Yes): Opens dedicated CATI server in new window,
     logs in, conducts survey, then closes CATI window
   • Other servers (if CATI=Yes): Uses standard Phone Participants on main server
   • If CATI=No: Skipped entirely
8. Quotas Check (30-45 sec) - Verifies Quota_Q1_SA button
9. Export Data (45-60 sec) - Downloads data export
10. Survey Results (30-45 sec) - Checks DataCollection.Status

Total typical duration: 5-8 minutes


TROUBLESHOOTING:
----------------
❌ Chrome doesn't open
   → Install/update Google Chrome to latest version
   → Check Chrome is in default installation location

❌ "Files not found" error
   → Verify WorkFiles\ folder exists next to .exe
   → Check all 3 files exist: .mdd, .mqd, TestSample_UPLOAD.txt
   → Ensure .txt file name is exactly "TestSample_UPLOAD.txt"

❌ Login fails
   → Verify username format (without "ipsosgroup\" if entering custom)
   → Check password is correct
   → Ensure network/VPN connection is active
   → Try different server option

❌ CATI warning for servers 9 or 10
   → These servers don't support CATI functionality
   → Either select No for CATI question
   → Or choose a different server (1-8) if CATI testing is required

❌ Script hangs or stops
   → DO NOT interact with browser during execution
   → Close other Chrome windows before running
   → Check Temp\Log.txt for last successful step
   → Restart and run again

❌ "Project already exists" error
   → Log into server manually and delete existing project
   → Choose different project ID

❌ Screenshots not captured
   → Check disk space is available
   → Verify Output Files for Check\Screenshots\ folder permissions


BEST PRACTICES:
---------------
✓ Close all Chrome windows before starting
✓ Ensure stable network connection (VPN if required)
✓ Use unique project IDs for each test run
✓ Review Temp\Log.txt after completion for any warnings
✓ Check screenshots to verify all steps completed
✓ Delete old projects from servers periodically
✓ Keep Chrome updated to latest version


SECURITY NOTES:
---------------
🔒 Password is visible during input but NEVER saved to log file
🔒 All connections use HTTPS encryption
🔒 No data transmitted outside your network
🔒 Log files may contain usernames (not passwords)


NOTES:
------
⚠️ Password is visible during input but NEVER saved in the Log
⚠️ Delete existing projects with same ID before running
⚠️ Do NOT interact with browser window during execution
⚠️ TestSample_UPLOAD.txt must have exact name (case-sensitive)
⚠️ All .mdd and .mqd files in WorkFiles will be renamed automatically
⚠️ Survey authentication uses test ID: 1001


COMMON WARNINGS (SAFE TO IGNORE):
----------------------------------
These warnings in log are normal:
- "Ignoring invalid distribution -ip"
- "DevTools listening on..."
- "Download is starting" notifications


SUPPORT:
--------
Created by: Engineer Nikolay Nikolov (Nikec)
Role: Senior Production Support Engineer
Location: Sofia, Bulgaria
Email: Nikolay.nikolov@ipsos.com

For questions, issues, or feedback, contact the author.


VERSION INFO:
-------------
Platform: Windows 10/11 (64-bit)
Executable Size: ~28 MB (includes all dependencies)
Built with: Python 3.10.11, Selenium WebDriver
No installation required - fully portable

Current Features:
- Automated end-to-end health check
- Multi-server support (10 environments + custom URL option)
- CATI mode selection with validation for non-CATI servers
- Dedicated CATI server testing for production environments (servers 2 & 4)
- Screenshot capture (15+ checkpoints)
- Detailed logging with execution timing
- Error handling and recovery


================================================================================
                              END OF GUIDE
================================================================================

For best results, follow the step-by-step instructions carefully.
Keep this guide handy for reference during execution.
