"""Main entry point for HealthCheck automation - refactored version.

This module provides the same functionality as HealthCheck_clean.py but with
better organization and separation of concerns.
"""

import os
import sys
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Import from refactored modules
from logger import Logger
from config import (
    SERVER_URLS, SERVER_NAMES, USERNAME_MAP, USERNAME_NAMES, 
    DEFAULT_PREFIX, SAMPLE_FILE_NAME, CATI_SERVER_URLS
)

from file_operations import (
    run_full, check_required_files, create_zip_for_upload
)
from selenium_helpers import save_screenshot, click_activity_link, upload_participants_txt
from project_operations import createNewProject, set_project_name
from automation_workflows import (
    ClickActivityLinkOnMainPage,
    upload_zip_file_to_project,
    check_in_uploaded_files,
    answer_survey_questions,
    configure_launch_settings,
    activate_launch,
    set_script_dir,
    handle_cati_pretest_for_production_servers
)


def setup_logging(script_dir):
    """Initialize logging to capture all output.
    
    Args:
        script_dir: Directory where script is located
        
    Returns:
        tuple: (logger instance, log_file_path, temp_dir)
    """
    # Delete Temp folder at the start to clean up old files (before logging)
    temp_dir = os.path.join(script_dir, "Temp")
    temp_deleted = False
    if os.path.exists(temp_dir):
        try:
            import shutil
            shutil.rmtree(temp_dir)
            temp_deleted = True
        except Exception as e:
            print(f"⚠️ Warning: Could not delete Temp folder: {e}")
    
    # Create Temp folder (before logging)
    os.makedirs(temp_dir, exist_ok=True)
    
    # NOW start logging to Temp/Log.txt
    log_file_path = os.path.join(temp_dir, "Log.txt")
    logger = Logger(log_file_path)
    sys.stdout = logger
    sys.stderr = logger
    
    # Log the startup information and store start time
    start_time = datetime.now()
    print(f"\n{'='*60}")
    print(f"Logging started at {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Log file: {log_file_path}")
    print(f"{'='*60}\n")
    
    # Log what happened with the Temp folder
    if temp_deleted:
        print(f"✅ Deleted old Temp folder: {temp_dir}")
    print(f"✅ Created Temp folder: {temp_dir}\n")
    
    return logger, log_file_path, temp_dir, start_time


def get_server_choice():
    """Prompt user to select a server.
    
    Returns:
        tuple: (server_url, server_name)
    """
    print("\n" + "="*60)
    print("Which server do you want to test?")
    print("="*60)
    print("0. Enter custom server address")
    print("1. Global MM Prod Staging")
    print("2. Global MM Prod Production")
    print("3. MM EU Prod Staging")
    print("4. MM EU Prod Production")
    print("5. MM Dev Staging")
    print("6. MM Dev Production")
    print("7. MM Test Staging")
    print("8. MM Test Production")
    print("9. Global Online Prod Staging (no CATI)")
    print("10. Global Online Prod Production (no CATI)")
    print("="*60)
    
    server_url = None
    server_name = None
    
    while server_url is None:
        # Get valid user input (loop until valid choice)
        server_choice = None
        valid_choices = list(SERVER_URLS.keys()) + ["0"]
        
        while server_choice not in valid_choices:
            server_choice = input("Enter your choice (0-10): ").strip()
            if server_choice not in valid_choices:
                print("❌ ERROR: Invalid choice! Please enter a number from 0 to 10.\n")
        
        # Handle custom server entry
        if server_choice == "0":
            print("\n" + "="*60)
            print("Enter the full server address:")
            print("Including the '/SPSSMR/DimensionNet/' path")
            print("Example (correct): https://tstgmm.ipsosinteractive.com/SPSSMR/DimensionNet/")
            print("Example (wrong): https://tstgmm.ipsosinteractive.com")
            print("="*60)
            custom_url = input("Server address: ").strip()
            
            # Validate the custom URL
            if validate_server_url(custom_url):
                server_url = custom_url
                server_name = "Custom Server"
                print(f"\n✅ Selected: {server_name}")
                print(f"   URL: {server_url}\n")
            else:
                print(f"\n❌ ERROR: Server address is incorrect, please check the server you entered!")
                print(f"   Entered server: {custom_url}")
                print("   Please try again.\n")
        else:
            # Get the selected server URL from predefined options
            server_url = SERVER_URLS[server_choice]
            server_name = SERVER_NAMES[server_choice]
            print(f"\n✅ Selected: {server_name}")
            print(f"   URL: {server_url}\n")
    
    return server_url, server_name


def validate_server_url(url):
    """Validate if the server URL is reachable.
    
    Args:
        url: Server URL to validate
        
    Returns:
        bool: True if server is reachable, False otherwise
    """
    try:
        # Quick validation: check if URL has proper format
        if not url.startswith("http://") and not url.startswith("https://"):
            return False
        
        # Try to reach the server with a quick test
        chrome_options = Options()
        chrome_options.add_argument('--headless')  # Run in background
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        test_driver = webdriver.Chrome(options=chrome_options)
        test_driver.set_page_load_timeout(10)  # 10 second timeout
        
        try:
            test_driver.get(url)
            time.sleep(2)
            # Check if we can find the login page elements
            test_driver.find_element(By.ID, "tbUserName")
            test_driver.quit()
            return True
        except Exception:
            test_driver.quit()
            return False
            
    except Exception:
        return False


def get_username_choice():
    """Prompt user to select a username.
    
    Returns:
        str: Selected username in format "ipsosgroup\\username"
    """
    print("\n" + "="*60)
    print("Choose a username (if your name is not in the list, select 0):")
    print("="*60)
    print("1. Nikec")
    print("2. Max")
    print("3. KrasiTest")
    print("4. Ivaylo")
    print("0. Other")
    print("="*60)
    
    # Get valid user input (loop until valid choice)
    username_choice = None
    valid_choices = ["0", "1", "2", "3", "4"]
    while username_choice not in valid_choices:
        username_choice = input("Enter your choice (0-4): ").strip()
        if username_choice not in valid_choices:
            print("❌ ERROR: Invalid choice! Please enter only 0, 1, 2, 3, or 4.\n")
    
    # Handle the username selection
    if username_choice == "0":
        # Custom username
        custom_user = input("\nPlease enter your username, after ipsosgroup\\ : ").strip()
        selected_username = f"ipsosgroup\\{custom_user}"
        print(f"\n✅ Using custom username: {selected_username}\n")
    else:
        # Predefined username
        selected_username = USERNAME_MAP[username_choice]
        print(f"\n✅ Selected: {USERNAME_NAMES[username_choice]}")
        print(f"   Username: {selected_username}\n")
    
    return selected_username


def get_password(logger):
    """Prompt user to enter password (without logging it).
    
    Args:
        logger: Logger instance for output control
        
    Returns:
        str: The password entered by user
    """
    # === PAUSE LOGGING BEFORE PASSWORD INPUT ===
    print("\n[Pausing logging for password entry - password will not be logged]")
    sys.stdout = logger.terminal
    sys.stderr = sys.__stderr__
    
    # Ask user to enter password
    user_password = input("\nPlease enter your password: ").strip()
    
    # === RESUME LOGGING AFTER PASSWORD IS ENTERED ===
    sys.stdout = logger
    sys.stderr = logger
    print("[Logging resumed after password entry]\n")
    
    return user_password


def get_cati_choice():
    """Prompt user to choose if project should be CATI.
    
    Returns:
        bool: True if CATI, False otherwise
    """
    print("\n" + "="*60)
    print("Do you want the project to be CATI?")
    print("="*60)
    print("1. Yes")
    print("2. No")
    print("="*60)
    
    cati_choice = None
    while cati_choice not in ["1", "2"]:
        cati_choice = input("Enter your choice (1 or 2): ").strip()
        if cati_choice not in ["1", "2"]:
            print("❌ ERROR: Invalid choice! Please enter 1 or 2.\n")
    
    is_cati = (cati_choice == "1")
    print(f"\n✅ CATI Mode: {'Enabled' if is_cati else 'Disabled'}\n")
    
    return is_cati


def validate_cati_for_server(server_choice, server_name, is_cati):
    """Validate CATI choice for non-CATI servers (9 and 10).
    
    Args:
        server_choice: Server choice string ("9" or "10" for non-CATI servers)
        server_name: Display name of the server
        is_cati: Current CATI choice
        
    Returns:
        bool: True to continue with current CATI choice, False to re-ask CATI question
    """
    # Check if server is 9 or 10 (non-CATI servers) and CATI is enabled
    if server_choice in ["9", "10"] and is_cati:
        print("\n" + "="*60)
        print("⚠️  WARNING: CATI Configuration Conflict")
        print("="*60)
        print(f"The server '{server_name}' does not support CATI.")
        print("Are you sure you want to go further?")
        print("More probably the test will not complete successfully!")
        print("Please confirm:")
        print("="*60)
        print("1. Yes")
        print("2. No")
        print("="*60)
        
        confirmation = None
        while confirmation not in ["1", "2"]:
            confirmation = input("Enter your choice (1 or 2): ").strip()
            if confirmation not in ["1", "2"]:
                print("❌ ERROR: Invalid choice! Please enter 1 or 2.\n")
        
        if confirmation == "2":
            print("\n➡️  Returning to CATI selection...\n")
            return False  # Re-ask CATI question
        else:
            print("\n⚠️  Continuing with CATI enabled on non-CATI server...\n")
            return True  # Continue with test
    
    return True  # No validation issue, continue


def get_project_id():
    """Prompt user to enter a project ID.
    
    Returns:
        str: The project ID to use (either custom or default)
    """
    print("\n" + "="*60)
    print("Project ID Selection")
    print("="*60)
    print("Enter the project ID (which will be name as well) for this test.")
    print("Leave empty to use the default: TestEvent<DDMMYY>")
    print("⚠️  Note: Project ID cannot contain spaces")
    print("="*60)
    
    project_id = None
    while project_id is None:
        project_id_input = input("Project ID: ").strip()
        
        if project_id_input:
            # Check if project ID contains spaces
            if ' ' in project_id_input:
                print("❌ Error: Project ID cannot contain spaces. Please try again.")
                continue
            # Use custom project ID
            project_id = project_id_input
            print(f"\n✅ Using project ID: {project_id}\n")
        else:
            # If empty, use default TestEvent<ddmmyy> format
            from datetime import datetime
            date_suffix = datetime.now().strftime("%d%m%y")
            project_id = f"TestEvent{date_suffix}"
            print(f"\n✅ Using default project ID: {project_id}\n")
    
    return project_id


def perform_login(driver, server_url, username, password, script_dir):
    """Perform login to the application.
    
    Args:
        driver: Selenium WebDriver instance
        server_url: URL to navigate to
        username: Username for login
        password: Password for login
        script_dir: Script directory path
    """
    # Open the webpage (the selected server)
    driver.get(server_url)
    
    # Fill in username
    driver.find_element(By.ID, "tbUserName").send_keys(username)
    
    # Fill in password
    driver.find_element(By.ID, "tbPassword").send_keys(password)
    
    # Click login button
    driver.find_element(By.ID, "btnLogin").click()
    
    # Wait for page to load after login
    time.sleep(3)
    
    # Take screenshot after successful login
    print("Taking screenshot after login...")
    save_screenshot(driver, "After_Login", script_dir)
    print("Screenshot saved: After_Login")


def handle_file_upload(driver, script_dir, last_new_name, project_url):
    """Handle the file upload workflow (ZIP creation and upload).
    
    Args:
        driver: Selenium WebDriver instance
        script_dir: Script directory path
        last_new_name: Base name for the ZIP file
        project_url: Project URL
        
    Returns:
        bool: True if upload succeeded, False otherwise
    """
    print("\n--- File Upload Workflow ---")
    
    # Navigate to Files activity
    ClickActivityLinkOnMainPage(driver, "Files", project_url)
    time.sleep(3)
    
    # Take screenshot of Files activity before upload
    print("Taking screenshot of Files activity...")
    save_screenshot(driver, "Activity_Files", script_dir)
    print("Screenshot saved: Activity_Files")
    
    # Click Upload menu item
    try:
        driver.switch_to.default_content()
        print("Attempting to click Upload menu item...")
        
        try:
            upload_row = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.ID, 'muUpload'))
            )
            upload_row.click()
            print("Successfully clicked Upload menu")
        except Exception:
            try:
                upload_label = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.ID, 'muUpload_text'))
                )
                upload_label.click()
                print("Successfully clicked Upload menu label")
            except Exception:
                upload_elem = driver.find_element(By.ID, 'muUpload_text')
                driver.execute_script('arguments[0].click();', upload_elem)
                print("Successfully clicked Upload menu using JavaScript")
        
        time.sleep(2)
    except Exception as e:
        print(f"Error clicking Upload menu: {e}")
        return False
    
    # Create ZIP file
    workfiles_dir = os.path.join(script_dir, "WorkFiles")
    temp_dir = os.path.join(script_dir, "Temp")
    zip_file = create_zip_for_upload(workfiles_dir, last_new_name, temp_dir)
    
    if not zip_file:
        print("Failed to create zip file; aborting upload.")
        return False
    
    print(f"Zip file created successfully: {zip_file}")
    
    # Upload ZIP file
    if upload_zip_file_to_project(driver, zip_file):
        # Check in files
        check_in_uploaded_files(driver)
        
        # Navigate back to project URL
        driver.switch_to.default_content()
        time.sleep(1)
        driver.get(project_url)
        print("Successfully navigated back to ProjectURL")
        time.sleep(2)
        
        return True
    
    return False


def handle_participants_upload(driver, script_dir, project_url):
    """Handle participants file upload.
    
    Args:
        driver: Selenium WebDriver instance
        script_dir: Script directory path
        project_url: Project URL
    """
    print("\n--- Starting Participants file upload ---")
    
    try:
        # Check if browser is still active
        current_url = driver.current_url
        print(f"Browser is active, current URL: {current_url}")
    except Exception as e:
        print(f"Browser session is inactive: {e}")
        print("Skipping Participants upload")
        return
    
    try:
        ClickActivityLinkOnMainPage(driver, "Participants", project_url)
        time.sleep(3)
        
        # Take screenshot after opening Participants tab
        print("Taking screenshot of Participants page...")
        save_screenshot(driver, "Activity_Participants", script_dir)
        print("Screenshot saved: Activity_Participants")
        
        workfiles_dir = os.path.join(script_dir, "WorkFiles")
        participants_file = os.path.join(workfiles_dir, SAMPLE_FILE_NAME)
        
        if os.path.exists(participants_file):
            print(f"Uploading participants file: {participants_file}")
            result = upload_participants_txt(driver, participants_file)
            if result:
                print("✅ Participants file uploaded successfully")
                # Take screenshot after successful upload
                print("Taking screenshot after participants upload...")
                save_screenshot(driver, "Activity_Participants_Uploaded", script_dir)
                print("Screenshot saved: Activity_Participants_Uploaded")
            else:
                print("⚠️ Participants file upload returned False")
            time.sleep(8)
        else:
            print(f"❌ Participants file not found: {participants_file}")
            
    except Exception as e:
        print(f"Error during participants upload: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")


def handle_launch_activity(driver, project_url, script_dir, is_cati=True):
    """Handle the Launch activity configuration and activation.
    
    Args:
        driver: Selenium WebDriver instance
        project_url: Project URL
        script_dir: Script directory path
        is_cati: Whether to configure for CATI mode (default True)
    """
    print("\n--- Starting Launch Activity ---")
    
    try:
        # Check for and dismiss any alerts
        try:
            alert = WebDriverWait(driver, 2).until(EC.alert_is_present())
            print(f"Alert found: {alert.text}")
            alert.accept()
            print("Alert dismissed")
            time.sleep(1)
        except Exception:
            pass
        
        current_url = driver.current_url
        print(f"Browser is active, current URL: {current_url}")
    except Exception as e:
        print(f"Browser session is inactive: {e}")
        print("Skipping Launch")
        return
    
    try:
        # Navigate to project and click Launch
        print("Clicking Launch activity...")
        ClickActivityLinkOnMainPage(driver, "Launch", project_url)
        time.sleep(3)
        
        # Take screenshot after opening Launch activity
        print("Taking screenshot of Launch page...")
        save_screenshot(driver, "Activity_Launch", script_dir)
        print("Screenshot saved: Activity_Launch")
        
        # Configure launch settings
        configure_launch_settings(driver, script_dir, is_cati)
        
        # Take screenshot before activating launch
        print("Taking screenshot before activating launch...")
        save_screenshot(driver, "Launch_Before_Activation", script_dir)
        print("Screenshot saved: Launch_Before_Activation")
        
        # Activate launch
        if activate_launch(driver, is_cati):
            print("✅ Launch activity completed successfully!")
            
            # Take screenshot after successful launch activation
            time.sleep(2)
            print("Taking screenshot after launch activation...")
            save_screenshot(driver, "Launch_After_Activation", script_dir)
            print("Screenshot saved: Launch_After_Activation")
        else:
            print("⚠️ Launch activation encountered issues")
            
    except Exception as e:
        print(f"Error during launch activity: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")


def handle_survey_completion(driver, project_url, script_dir):
    """Handle View Survey Link and complete the survey.
    
    Args:
        driver: Selenium WebDriver instance
        project_url: Project URL
        script_dir: Script directory path
    """
    print("\n--- Opening View Survey Link ---")
    
    try:
        driver.get(project_url)
        time.sleep(3)
        
        windows_before = set(driver.window_handles)
        main_window = driver.current_window_handle
        
        print("Clicking on 'View Survey Link' activity...")
        ClickActivityLinkOnMainPage(driver, "View Survey Link", project_url, keep_window_open=True)
        time.sleep(5)
        
        # Find and switch to View Survey Link window
        time.sleep(1)
        windows_after = set(driver.window_handles)
        new_windows = windows_after - windows_before
        
        if new_windows:
            view_survey_window = list(new_windows)[0]
            driver.switch_to.window(view_survey_window)
            time.sleep(3)
            
            print("Taking screenshot of View Survey Link page...")
            save_screenshot(driver, "Activity_View Survey Link", script_dir)
            print("Screenshot saved: Activity_View Survey Link")
            
            # Click aLiveSurveyUrl link
            try:
                live_survey_link = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.ID, 'aLiveSurveyUrl'))
                )
                
                windows_before_survey = set(driver.window_handles)
                
                try:
                    live_survey_link.click()
                except Exception:
                    driver.execute_script("arguments[0].click();", live_survey_link)
                
                time.sleep(5)
                
                # Switch to survey window
                WebDriverWait(driver, 10).until(
                    lambda d: len(d.window_handles) > len(windows_before_survey)
                )
                
                windows_after_survey = set(driver.window_handles)
                new_survey_windows = windows_after_survey - windows_before_survey
                
                if new_survey_windows:
                    survey_window = list(new_survey_windows)[0]
                    driver.switch_to.window(survey_window)
                    time.sleep(3)
                    
                    # Enter authentication
                    print("Entering authentication ID '1001'...")
                    auth_input = WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.NAME, '_QSMAuth_QId'))
                    )
                    auth_input.clear()
                    auth_input.send_keys('1001')
                    time.sleep(1)
                    
                    enter_button = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.NAME, '_NNext'))
                    )
                    enter_button.click()
                    time.sleep(5)
                    
                    # Take screenshot after authentication
                    print("Taking screenshot after authentication...")
                    save_screenshot(driver, "Survey_After_Authentication", script_dir)
                    print("Screenshot saved: Survey_After_Authentication")
                    
                    # Answer survey questions
                    answer_survey_questions(driver)
                    
                    # Take screenshot after survey completion
                    print("Taking screenshot after survey completion...")
                    save_screenshot(driver, "Survey_Completed", script_dir)
                    print("Screenshot saved: Survey_Completed")
                    
                    # Close survey window
                    driver.close()
                    time.sleep(1)
                    
                    # Close View Survey Link window
                    all_windows = driver.window_handles
                    if all_windows:
                        driver.switch_to.window(all_windows[0])
                        try:
                            driver.close()
                        except Exception:
                            pass
                        
                        all_windows = driver.window_handles
                        if all_windows:
                            driver.switch_to.window(all_windows[0])
                    
                    driver.get(project_url)
                    time.sleep(3)
                    
                    # Maximize the browser window after returning to project page
                    driver.maximize_window()
                    print("Browser window maximized")
                    
                    print("✅ Survey completed successfully!")
                    
            except Exception as e:
                print(f"Error during survey: {e}")
                
    except Exception as e:
        print(f"Error during View Survey Link activity: {e}")


def handle_phone_participants(driver, project_url, script_dir):
    """Handle Phone Participants activity (CATI interview).
    
    Args:
        driver: Selenium WebDriver instance
        project_url: Project URL
        script_dir: Script directory path
    """
    from automation_workflows import answer_phone_participants_questions
    
    answer_phone_participants_questions(driver, project_url)


def handle_quotas_check(driver, project_url, script_dir):
    """Handle Quotas activity - click Quotas link and take screenshot.
    
    Args:
        driver: Selenium WebDriver instance
        project_url: Project URL
        script_dir: Script directory path
    """
    print("\n--- Checking Quotas ---")
    
    # Store original window
    original_window = driver.current_window_handle
    
    try:
        print("Looking for Quotas link...")
        # Click Quotas link - it will open in a new window, so keep it open
        ClickActivityLinkOnMainPage(driver, "Quotas", project_url, keep_window_open=True)
        time.sleep(2)
        
        # Switch to the new Quotas window
        all_windows = driver.window_handles
        if len(all_windows) > 1:
            quotas_window = [w for w in all_windows if w != original_window][0]
            driver.switch_to.window(quotas_window)
            print(f"Switched to Quotas window")
            time.sleep(2)
        else:
            print("⚠️ No new window opened for Quotas")
        
        # Click Quota_Q1_SA button
        print("Looking for Quota_Q1_SA button...")
        try:
            # Switch to default content first
            driver.switch_to.default_content()
            time.sleep(1)
            
            # Navigate to the 'main' frame where the button is located (Review Quotas.html frameset)
            try:
                main_frame = driver.find_element(By.NAME, 'main')
                driver.switch_to.frame(main_frame)
                time.sleep(1)
            except Exception as e:
                print(f"'main' frame not found: {e}")
                raise
            
            # Now try to find the Quota_Q1_SA button
            wait = WebDriverWait(driver, 10)
            
            try:
                # Try to find button by CSS selector with class and value
                quota_button = wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "input.QuotaSelectionButton[value='Quota_Q1_SA']"))
                )
                print("Found Quota_Q1_SA button by CSS selector")
            except Exception:
                # If not found, try by ID
                try:
                    quota_button = wait.until(
                        EC.element_to_be_clickable((By.ID, "0"))
                    )
                    print("Found Quota_Q1_SA button by ID")
                except Exception:
                    # Try by name attribute
                    try:
                        quota_button = wait.until(
                            EC.element_to_be_clickable((By.NAME, "0"))
                        )
                        print("Found Quota_Q1_SA button by name")
                    except Exception:
                        print("Could not find Quota_Q1_SA button with any selector")
                        raise
            
            # Scroll into view
            driver.execute_script("arguments[0].scrollIntoView(true);", quota_button)
            time.sleep(0.5)
            
            # Take screenshot before clicking (of the Quotas page with the button visible)
            print("Taking screenshot of Quotas page...")
            save_screenshot(driver, "Activity_Quotas", script_dir)
            print("Screenshot saved: Activity_Quotas")
            
            # Click the button
            try:
                quota_button.click()
                print("✅ Clicked Quota_Q1_SA button")
            except Exception:
                # Try JavaScript click if regular click fails
                driver.execute_script("arguments[0].click();", quota_button)
                print("✅ Clicked Quota_Q1_SA button via JavaScript")
            
            time.sleep(3)  # Wait for page to load
            
            # Take screenshot after Quota_Q1_SA page loads
            print("Taking screenshot after clicking Quota_Q1_SA...")
            save_screenshot(driver, "Activity_Quotas_Q1_SA", script_dir)
            print("Screenshot saved: Activity_Quotas_Q1_SA")
            
        except Exception as button_error:
            print(f"⚠️ Could not click Quota_Q1_SA button: {button_error}")
            import traceback
            print(f"Traceback: {traceback.format_exc()}")
        
        # Navigate back to ProjectURL instead of closing window
        print(f"\nNavigating back to ProjectURL: {project_url}")
        driver.switch_to.default_content()
        time.sleep(1)
        driver.get(project_url)
        print("Successfully navigated back to main project page")
        time.sleep(3)
        
        print("✅ Quotas check completed successfully!")
        
    except Exception as e:
        print(f"Error during Quotas check: {e}")
        # Navigate back to project URL even if error occurs
        try:
            print(f"Navigating back to ProjectURL after error: {project_url}")
            driver.switch_to.default_content()
            time.sleep(1)
            driver.get(project_url)
            time.sleep(2)
        except Exception as nav_error:
            print(f"Could not navigate back: {nav_error}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")


def handle_export_data(driver, project_url, script_dir):
    """Handle Export Data activity.
    
    Args:
        driver: Selenium WebDriver instance
        project_url: Project URL
    """
    print("\n--- Starting Export Data Activity ---")
    
    try:
        # Navigate to ProjectURL first to ensure we're on the right page
        print(f"Navigating to ProjectURL: {project_url}")
        driver.get(project_url)
        time.sleep(2)
        
        # Click the Export Data activity
        print("Clicking Export Data activity...")
        ClickActivityLinkOnMainPage(driver, "Export Data", project_url)
        time.sleep(5)
        
        # Take screenshot of Export Data page
        print("Taking screenshot of Export Data page...")
        save_screenshot(driver, "Activity_Export_Data", script_dir)
        print("Screenshot saved: Activity_Export_Data")
        
        driver.switch_to.default_content()
        time.sleep(1)
        
        # Switch to collections frame
        driver.switch_to.frame(1)
        
        # Click Download Now button
        download_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, 'btnExport'))
        )
        download_button.click()
        print("✅ Clicked Download Now button")
        
        # Wait for download
        print("Waiting 20 seconds for download to complete...")
        time.sleep(20)
        
        print("✅ Export Data download completed")
        
        driver.switch_to.default_content()
        time.sleep(1)
        driver.get(project_url)
        time.sleep(3)
        
    except Exception as e:
        print(f"Error during Export Data activity: {e}")


def handle_survey_results(driver, project_url, script_dir):
    """Handle Survey Results activity and click DataCollection.Status.
    
    Args:
        driver: Selenium WebDriver instance
        project_url: Project URL
        script_dir: Script directory path
    """
    print("\n--- Starting Survey Results Activity ---")
    
    try:
        # Navigate to ProjectURL first to ensure we're on the right page
        print(f"Navigating to ProjectURL: {project_url}")
        driver.get(project_url)
        time.sleep(2)
        
        # Click the Survey Results activity
        print("Clicking Survey Results activity...")
        ClickActivityLinkOnMainPage(driver, "Survey Results", project_url)
        time.sleep(5)
        
        print("Survey Results page loaded successfully")
        
        # Take screenshot of Survey Results main page
        print("Taking screenshot of Survey Results page...")
        save_screenshot(driver, "Activity_Survey_Results", script_dir)
        print("Screenshot saved: Activity_Survey_Results")
        print("Looking for DataCollection.Status element...")
        
        try:
            driver.switch_to.default_content()
            time.sleep(1)
            
            # Navigate to Variables frame: MainWrap → Actions → Main → Variables
            main_wrap = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, 'MainWrap'))
            )
            driver.switch_to.frame(main_wrap)
            time.sleep(1)
            
            actions_frame = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.NAME, 'Actions'))
            )
            driver.switch_to.frame(actions_frame)
            time.sleep(1)
            
            main_frame = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.NAME, 'Main'))
            )
            driver.switch_to.frame(main_frame)
            time.sleep(1)
            
            variables_frame = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.NAME, 'Variables'))
            )
            driver.switch_to.frame(variables_frame)
            time.sleep(2)
            
            print("✅ Successfully navigated to Variables frame")
            
            # Find DataCollection.Status element
            datacollection_element = None
            try:
                datacollection_element = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.ID, 'VID_5'))
                )
                print("✅ Found DataCollection.Status element")
            except Exception:
                xpath = "//td[@class='mrVariables' and text()='DataCollection.Status']"
                datacollection_element = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, xpath))
                )
                print("✅ Found DataCollection.Status element by XPath")
            
            if datacollection_element:
                print("✅ Found DataCollection.Status - clicking...")
                
                driver.execute_script("arguments[0].scrollIntoView(true);", datacollection_element)
                time.sleep(0.5)
                
                try:
                    datacollection_element.click()
                except Exception:
                    driver.execute_script("arguments[0].click();", datacollection_element)
                
                print("Clicked DataCollection.Status - waiting for page to load...")
                time.sleep(2)
                
                # Switch to Results frame
                try:
                    driver.switch_to.default_content()
                    driver.switch_to.frame('MainWrap')
                    driver.switch_to.frame('Actions')
                    driver.switch_to.frame('Main')
                    driver.switch_to.frame('Results')
                    time.sleep(3)
                    print("✅ Results frame loaded")
                except Exception:
                    print("⚠️ Could not switch to Results frame")
                
                # Take screenshot
                print("Taking screenshot of DataCollection.Status...")
                save_screenshot(driver, "Survey_Results_DataCollection_Status", script_dir)
                print("Screenshot saved: Survey_Results_DataCollection_Status")
                
                print("✅ DataCollection.Status interaction completed successfully")
            else:
                print("❌ DataCollection.Status element not found")
                
        except Exception as e:
            print(f"Error clicking DataCollection.Status: {e}")
            import traceback
            print(f"Traceback: {traceback.format_exc()}")
        
        # Navigate back to ProjectURL
        print(f"\nNavigating back to ProjectURL: {project_url}")
        driver.switch_to.default_content()
        time.sleep(1)
        driver.get(project_url)
        print("Successfully navigated back to main project page")
        time.sleep(3)
        
    except Exception as e:
        print(f"Error during Survey Results activity: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")


def cleanup_logging(logger, log_file_path, start_time):
    """Close logging and restore stdout/stderr.
    
    Args:
        logger: Logger instance
        log_file_path: Path to log file
        start_time: Script start time
    """
    try:
        end_time = datetime.now()
        elapsed_time = end_time - start_time
        total_seconds = int(elapsed_time.total_seconds())
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        
        print(f"\n{'='*60}")
        print(f"Logging ended at {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Total execution time: {minutes} minutes and {seconds} seconds")
        print(f"{'='*60}")
        sys.stdout = logger.terminal
        sys.stderr = sys.__stderr__
        logger.close()
        print(f"\nLog file saved to: {log_file_path}")
    except Exception as log_error:
        print(f"Error closing log file: {log_error}")


def main():
    """Main execution function."""
    # === START LOGGING IMMEDIATELY (BEFORE ANYTHING ELSE) ===
    # Get the correct base directory (handles both .py script and .exe)
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        script_dir = os.path.dirname(sys.executable)
    else:
        # Running as .py script
        script_dir = os.path.dirname(os.path.abspath(__file__))
    
    logger, log_file_path, temp_dir, start_time = setup_logging(script_dir)
    
    # Set script directory for automation workflows
    set_script_dir(script_dir)
    
    # === CHECK IF REQUIRED FILES EXIST ===
    workfiles_dir = os.path.join(script_dir, "WorkFiles")
    check_required_files(workfiles_dir, SAMPLE_FILE_NAME)
    
    # Get server and user choices BEFORE file processing
    server_url, server_name = get_server_choice()
    selected_username = get_username_choice()
    user_password = get_password(logger)
    
    # Get project ID from user
    project_id = get_project_id()
    
    # Get CATI choice from user with validation for non-CATI servers
    # Determine server choice number from URL for validation
    server_choice = None
    for choice, url in SERVER_URLS.items():
        if url == server_url:
            server_choice = choice
            break
    
    # Loop until valid CATI configuration is confirmed
    is_cati = None
    while is_cati is None:
        is_cati = get_cati_choice()
        
        # Validate CATI choice for non-CATI servers
        if not validate_cati_for_server(server_choice, server_name, is_cati):
            is_cati = None  # Reset to re-ask the question
    
    # Proceed with file renaming using the selected project ID
    is_frozen = getattr(sys, 'frozen', False)
    mappings, replace_results = run_full(prefix=project_id, open_in_notepadpp=not is_frozen, script_dir=script_dir)
    
    # Store last mapping and set project name
    last_new_name = None
    if mappings:
        old_full, new_full = mappings[-1]
        new_base_name = os.path.splitext(os.path.basename(new_full))[0]
        set_project_name(new_base_name)
        last_new_name = new_base_name
    
    print("\nRename summary:")
    if mappings:
        for old, new in mappings:
            print(f"  {old} -> {new}")
    else:
        print("  No .mdd or .mqd files found to rename.")
    
    print("\nReplace summary for .mqd files:")
    if replace_results:
        for path, status in replace_results:
            print(f"  {os.path.basename(path)}: {status}")
    else:
        print("  No .mqd files were processed.")
    
    # --- Script-run WebDriver setup ---
    print("\n" + "="*60)
    print("Opening Chrome browser...")
    print("="*60 + "\n")
    
    chrome_options = Options()
    output_folder = os.path.join(script_dir, "Output Files for Check")
    os.makedirs(output_folder, exist_ok=True)
    
    prefs = {
        "download.default_directory": output_folder,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True
    }
    chrome_options.add_experimental_option("prefs", prefs)
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        # Perform login with collected credentials
        perform_login(driver, server_url, selected_username, user_password, script_dir)
        
        # Create new project
        createNewProject(driver, last_new_name, script_dir=script_dir)
        
        # Get current URL
        project_url = driver.current_url
        print(f"\n✅ Project URL: {project_url}\n")
        
        # Execute automation workflow
        if last_new_name:
            handle_file_upload(driver, script_dir, last_new_name, project_url)
        
        handle_participants_upload(driver, script_dir, project_url)
        handle_launch_activity(driver, project_url, script_dir, is_cati)
        handle_survey_completion(driver, project_url, script_dir)
        
        # Handle Phone Participants based on server type
        if is_cati:
            # For production servers 2 or 4: Use CATI server in new window
            if server_choice in ["2", "4"]:
                cati_server_url = CATI_SERVER_URLS.get(server_choice)
                if cati_server_url:
                    handle_cati_pretest_for_production_servers(
                        driver, project_url, cati_server_url, project_id, 
                        selected_username, user_password, script_dir
                    )
                else:
                    print(f"⚠️ No CATI server URL found for server {server_choice}")
            else:
                # For other servers: Use standard Phone Participants on main server
                handle_phone_participants(driver, project_url, script_dir)
        else:
            print("\nℹ️ Skipping Phone Participants test (non-CATI mode)\n")
        
        handle_quotas_check(driver, project_url, script_dir)
        handle_export_data(driver, project_url, script_dir)
        handle_survey_results(driver, project_url, script_dir)
        
        print("\n✅ Automation script completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during execution: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
    
    finally:
        # Final cleanup - close the driver if window still exists
        try:
            driver.quit()
            print("WebDriver closed successfully")
        except Exception as e:
            print(f"WebDriver was already closed: {e}")
        
        # Stop logging and restore stdout/stderr
        cleanup_logging(logger, log_file_path, start_time)
        
        # Keep console window open if running as executable
        if getattr(sys, 'frozen', False):
            print("\n" + "="*60)
            print("Press Enter to close this window...")
            print("="*60)
            input()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        # Catch any unhandled exceptions at the top level
        print(f"\n❌ FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        
        # Keep window open if running as executable
        if getattr(sys, 'frozen', False):
            print("\nPress Enter to exit...")
            input()
        sys.exit(1)
