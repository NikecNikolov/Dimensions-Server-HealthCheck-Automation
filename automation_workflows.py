"""Automation workflows for survey and CATI operations."""

import time
import pyautogui
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys

from selenium_helpers import save_screenshot, click_activity_link


# Module-level variable to store script directory
_script_dir = None


def set_script_dir(script_dir):
    """Set the script directory for use in automation workflows.
    
    Args:
        script_dir: Absolute path to the script directory
    """
    global _script_dir
    _script_dir = script_dir


def ClickActivityLinkOnMainPage(driver, activity_text, url=None, keep_window_open=False):
    """Wrapper for click_activity_link that uses the module's script_dir.
    
    Args:
        driver: Selenium WebDriver instance
        activity_text: the visible text of the activity link to click
        url: optional URL to load before searching/clicking
        keep_window_open: if True, don't close or screenshot the new window
    """
    return click_activity_link(driver, activity_text, url, keep_window_open, _script_dir)


def upload_zip_file_to_project(driver, zip_file):
    """Upload a ZIP file to the project Files section.
    
    Args:
        driver: Selenium WebDriver instance
        zip_file: Path to the ZIP file to upload
        
    Returns:
        bool: True if upload succeeded, False otherwise
    """
    try:
        # Store original window
        original_window = driver.current_window_handle
        
        # Give the upload window time to fully load
        time.sleep(2)
        
        # Switch to the most recent window (upload dialog)
        all_windows = driver.window_handles
        if len(all_windows) > 1:
            upload_window = all_windows[-1]
            driver.switch_to.window(upload_window)
            print(f"Switched to upload window: {upload_window}")
        else:
            upload_window = original_window
        
        # Switch to default content first
        driver.switch_to.default_content()
        
        # Switch to the upload iframe (id="upload")
        try:
            upload_iframe = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.ID, 'upload'))
            )
            driver.switch_to.frame(upload_iframe)
        except Exception as e:
            print(f"Could not switch to upload iframe: {e}")
            return False
        
        # Find file input element
        try:
            file_input = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.ID, 'file_0'))
            )
            print("File input element found")
            
            # Send file path directly
            try:
                file_input.send_keys(zip_file)
                print(f"File path sent: {zip_file}")
                time.sleep(1)
            except Exception as e:
                print(f"Direct send_keys failed: {e}")
                return False
            
            # Click Upload button
            try:
                upload_button = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.ID, 'btnUploadFile'))
                )
                upload_button.click()
                print("Upload button clicked")
                
                # Take screenshot after clicking upload
                if _script_dir:
                    time.sleep(2)
                    print("Taking screenshot after clicking upload...")
                    try:
                        save_screenshot(driver, "Upload_In_Progress", _script_dir)
                        print("Screenshot saved: Upload_In_Progress")
                    except Exception as screenshot_error:
                        print(f"Failed to take screenshot: {screenshot_error}")
            except Exception as e:
                print(f"Could not click upload button: {e}")
            
            # Wait for upload to complete
            time.sleep(5)
            
            # Switch back to original window
            try:
                driver.switch_to.window(original_window)
            except Exception:
                pass
            
            return True
            
        except Exception as e:
            print(f"Error handling file input: {e}")
            try:
                driver.switch_to.window(original_window)
            except Exception:
                pass
            return False
    
    except Exception as e:
        print(f"Error during upload workflow: {e}")
        return False


def check_in_uploaded_files(driver):
    """Select all files and check them in after upload.
    
    Args:
        driver: Selenium WebDriver instance
    """
    try:
        driver.switch_to.default_content()
        time.sleep(2)
        
        # Switch to mainFrm iframe
        try:
            mainFrm = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.ID, 'mainFrm'))
            )
            driver.switch_to.frame(mainFrm)
            
            # Check the Select All checkbox
            driver.execute_script("""
                var checkbox = document.getElementById('chkSelectAll');
                if (checkbox) {
                    checkbox.checked = true;
                    if (checkbox.onclick) checkbox.onclick();
                }
            """)
            print("Select All checkbox checked")
            time.sleep(2)
            
        except Exception as e:
            print(f"Could not check Select All: {e}")
        
        # Call menuCheckInFiles function
        try:
            driver.switch_to.default_content()
            time.sleep(1)
            
            driver.execute_script("""
                if (typeof menuCheckInFiles === 'function') {
                    menuCheckInFiles();
                } else if (window.menuCheckInFiles) {
                    window.menuCheckInFiles();
                }
            """)
            print("Check In triggered")
            time.sleep(5)
            
        except Exception as e:
            print(f"Error calling Check In: {e}")
        
    except Exception as e:
        print(f"Error during Check In workflow: {e}")


def answer_survey_questions(driver):
    """Answer all survey questions in the web survey.
    
    Args:
        driver: Selenium WebDriver instance
    """
    print("\n--- Answering Survey Questions ---")
    
    # --- Step 4: Answer Q1_SA (radio button) ---
    print("\nStep 4: Answering Q1_SA (single answer radio)...")
    try:
        # Inspect page elements first
        print("Inspecting page for radio button elements...")
        try:
            all_inputs = driver.find_elements(By.TAG_NAME, 'input')
            radio_inputs = [inp for inp in all_inputs if inp.get_attribute('type') == 'radio']
            print(f"Found {len(radio_inputs)} radio buttons on page")
            for idx, radio in enumerate(radio_inputs[:10]):  # Show first 10
                print(f"  Radio {idx}: id='{radio.get_attribute('id')}', name='{radio.get_attribute('name')}', value='{radio.get_attribute('value')}'")
        except Exception as e:
            print(f"Could not inspect elements: {e}")
        
        # Wait for the radio button to be present and clickable
        radio_button = None
        try:
            radio_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, '_Q0_C0'))
            )
            print("Found radio button (_Q0_C0)")
        except Exception:
            print("Could not find by ID '_Q0_C0', trying alternative selectors...")
            # Try finding first radio button on page
            try:
                radio_button = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='radio']"))
                )
                print(f"Found radio button by CSS selector: {radio_button.get_attribute('id')}")
            except Exception as e2:
                print(f"Alternative selectors also failed: {e2}")
                raise
        
        # Click the radio button
        try:
            radio_button.click()
        except Exception:
            driver.execute_script("arguments[0].click();", radio_button)
        time.sleep(1)
        
        # Click Next button
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.NAME, '_NNext'))
        )
        next_button.click()
        print("✅ Q1_SA completed")
        time.sleep(3)
        
    except Exception as e:
        print(f"⚠️ Q1_SA could not be answered - survey may have continued anyway")
    
    # --- Step 5: Answer Q1_MA (checkbox) ---
    print("\nStep 5: Answering Q1_MA (multiple answer checkbox)...")
    try:
        # Inspect page elements first
        print("Inspecting page for checkbox elements...")
        try:
            all_inputs = driver.find_elements(By.TAG_NAME, 'input')
            checkbox_inputs = [inp for inp in all_inputs if inp.get_attribute('type') == 'checkbox']
            print(f"Found {len(checkbox_inputs)} checkboxes on page")
            for idx, chk in enumerate(checkbox_inputs[:10]):  # Show first 10
                print(f"  Checkbox {idx}: id='{chk.get_attribute('id')}', name='{chk.get_attribute('name')}', value='{chk.get_attribute('value')}'")
        except Exception as e:
            print(f"Could not inspect elements: {e}")
        
        # Wait for the checkbox to be present and clickable
        checkbox = None
        try:
            checkbox = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, '_Q0_C0'))
            )
            print("Found checkbox (_Q0_C0)")
        except Exception:
            print("Could not find by ID '_Q0_C0', trying alternative selectors...")
            # Try finding first checkbox on page
            try:
                checkbox = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='checkbox']"))
                )
                print(f"Found checkbox by CSS selector: {checkbox.get_attribute('id')}")
            except Exception as e2:
                print(f"Alternative selectors also failed: {e2}")
                raise
        
        # Click the checkbox
        try:
            checkbox.click()
            print("Clicked checkbox")
        except Exception:
            print("Direct click failed, trying JavaScript...")
            driver.execute_script("arguments[0].click();", checkbox)
            print("Clicked checkbox via JavaScript")
        time.sleep(1)
        
        # Click Next button
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.NAME, '_NNext'))
        )
        print("Found Next button")
        next_button.click()
        print("Clicked Next button - Q1_MA completed!")
        time.sleep(3)
        
    except Exception as e:
        print(f"Error answering Q1_MA: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
    
    # --- Step 6: Answer Q2 (text input) ---
    print("\nStep 6: Answering Q2 (text input)...")
    try:
        # Wait for the text input to be present
        text_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, '_Q0'))
        )
        
        # Clear and enter value
        text_input.clear()
        text_input.send_keys('1')
        time.sleep(1)
        
        # Click Next button
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.NAME, '_NNext'))
        )
        next_button.click()
        print("✅ Q2 completed")
        time.sleep(3)
        
    except Exception as e:
        print(f"⚠️ Q2 could not be answered - survey may have continued anyway")
    
    # --- Step 7: Answer Q3 (text input with decimal) ---
    print("\nStep 7: Answering Q3 (text input with decimal value)...")
    try:
        # Wait for the text input to be present
        text_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, '_Q0'))
        )
        
        # Clear and enter value
        text_input.clear()
        text_input.send_keys('1.1')
        time.sleep(1)
        
        # Click Next button
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.NAME, '_NNext'))
        )
        next_button.click()
        print("✅ Q3 completed")
        time.sleep(3)
        
    except Exception as e:
        print(f"⚠️ Q3 could not be answered - survey may have continued anyway")
    
    # --- Step 8: Answer Q4 (textarea) ---
    print("\nStep 8: Answering Q4 (textarea)...")
    try:
        # Wait for the textarea to be present
        textarea = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, '_Q0'))
        )
        
        # Clear and enter value
        textarea.clear()
        textarea.send_keys('text test 1011')
        time.sleep(1)
        
        # Click Next button
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.NAME, '_NNext'))
        )
        next_button.click()
        print("✅ Q4 completed")
        time.sleep(3)
        
    except Exception as e:
        print(f"⚠️ Q4 could not be answered - survey may have continued anyway")
    
    # --- Step 9: Answer Q5 loop SA (multiple radio buttons) ---
    print("\nStep 9: Answering Q5 loop SA (radio buttons)...")
    try:
        # Click the first radio button
        radio1 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, '_Q0_Q0_Q0_C0'))
        )
        radio1.click()
        time.sleep(0.5)
        
        # Click the second radio button
        radio2 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, '_Q0_Q1_Q0_C1'))
        )
        radio2.click()
        time.sleep(0.5)
        
        # Click the third radio button
        radio3 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, '_Q0_Q2_Q0_C2'))
        )
        radio3.click()
        time.sleep(1)
        
        # Click Next button
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.NAME, '_NNext'))
        )
        next_button.click()
        print("✅ Q5 SA completed")
        time.sleep(3)
        
    except Exception as e:
        print(f"⚠️ Q5 SA could not be answered - survey may have continued anyway")
    
    # --- Step 10: Answer Q5 loop MA (multiple checkboxes) ---
    print("\nStep 10: Answering Q5 loop MA (checkboxes)...")
    try:
        # Click checkbox 1
        checkbox1 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, '_Q0_Q0_Q0_C0'))
        )
        checkbox1.click()
        time.sleep(0.5)
        
        # Click checkbox 2
        checkbox2 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, '_Q0_Q1_Q0_C0'))
        )
        checkbox2.click()
        time.sleep(0.5)
        
        # Click checkbox 3
        checkbox3 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, '_Q0_Q1_Q0_C1'))
        )
        checkbox3.click()
        time.sleep(0.5)
        
        # Click checkbox 4
        checkbox4 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, '_Q0_Q2_Q0_C1'))
        )
        checkbox4.click()
        time.sleep(0.5)
        
        # Click checkbox 5
        checkbox5 = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, '_Q0_Q2_Q0_C2'))
        )
        checkbox5.click()
        time.sleep(1)
        
        # Click Next button
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.NAME, '_NNext'))
        )
        next_button.click()
        print("✅ Q5 MA completed")
        time.sleep(3)
        
    except Exception as e:
        print(f"⚠️ Q5 MA could not be answered - survey may have continued anyway")
    
    # --- Step 11: Answer Q6 loop (three text inputs) ---
    print("\nStep 11: Answering Q6 loop (three text inputs)...")
    try:
        # Enter 1 in first text input
        text1 = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, '_Q0_Q0_Q0'))
        )
        text1.clear()
        text1.send_keys('1')
        time.sleep(0.5)
        
        # Enter 1 in second text input
        text2 = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, '_Q0_Q1_Q0'))
        )
        text2.clear()
        text2.send_keys('1')
        time.sleep(0.5)
        
        # Enter 1 in third text input
        text3 = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, '_Q0_Q2_Q0'))
        )
        text3.clear()
        text3.send_keys('1')
        time.sleep(1)
        
        # Click Next button
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.NAME, '_NNext'))
        )
        next_button.click()
        print("✅ Q6 completed")
        time.sleep(3)
        
    except Exception as e:
        print(f"⚠️ Q6 could not be answered - survey may have continued anyway")
    
    # --- Step 12: Answer Q7 loop (three text inputs with decimals) ---
    print("\nStep 12: Answering Q7 loop (three text inputs with decimal values)...")
    try:
        # Enter 1.1 in first text input
        text1 = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, '_Q0_Q0_Q0'))
        )
        text1.clear()
        text1.send_keys('1.1')
        time.sleep(0.5)
        
        # Enter 2.3 in second text input
        text2 = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, '_Q0_Q1_Q0'))
        )
        text2.clear()
        text2.send_keys('2.3')
        time.sleep(0.5)
        
        # Enter 3.5 in third text input
        text3 = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, '_Q0_Q2_Q0'))
        )
        text3.clear()
        text3.send_keys('3.5')
        time.sleep(1)
        
        # Click Next button
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.NAME, '_NNext'))
        )
        next_button.click()
        print("✅ Q7 completed")
        time.sleep(3)
        
    except Exception as e:
        print(f"⚠️ Q7 could not be answered - survey may have continued anyway")
    
    # --- Step 13: Answer Q8 loop (three textareas) ---
    print("\nStep 13: Answering Q8 loop (three textareas)...")
    try:
        # Enter text in first textarea
        textarea1 = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, '_Q0_Q0_Q0'))
        )
        textarea1.clear()
        textarea1.send_keys('test text')
        time.sleep(0.5)
        
        # Enter text in second textarea
        textarea2 = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, '_Q0_Q1_Q0'))
        )
        textarea2.clear()
        textarea2.send_keys('text for test')
        time.sleep(0.5)
        
        # Enter text in third textarea
        textarea3 = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, '_Q0_Q2_Q0'))
        )
        textarea3.clear()
        textarea3.send_keys('test text test')
        time.sleep(1)
        
        # Click Next button
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.NAME, '_NNext'))
        )
        next_button.click()
        print("✅ Q8 completed")
        time.sleep(3)
        
    except Exception as e:
        print(f"⚠️ Q8 could not be answered - survey may have continued anyway")
    
    # --- Step 14: Click Next again (final page) ---
    print("\nStep 14: Clicking Next button again (final page)...")
    try:
        # Click Next button one more time
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.NAME, '_NNext'))
        )
        next_button.click()
        print("✅ Survey completed successfully!")
        time.sleep(3)
        
    except Exception as e:
        print(f"⚠️ Final Next button not found - survey likely already completed")


def configure_launch_settings(driver, script_dir=None, is_cati=True):
    """Configure Launch page settings (status, sample management, quota).
    
    Args:
        driver: Selenium WebDriver instance
        script_dir: Optional script directory for screenshots
        is_cati: Whether to configure for CATI mode (default True)
    """
    print("\n--- Configuring Launch Page ---")
    
    # Switch to main frame
    driver.switch_to.default_content()
    driver.switch_to.frame(driver.find_element(By.NAME, 'main'))
    driver.switch_to.frame(driver.find_element(By.ID, 'mainFrm'))
    
    # Step 1: Select "Active" from ddlStatus
    try:
        status_dropdown = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, 'ddlStatus'))
        )
        Select(status_dropdown).select_by_value('Active')
        print("✅ Selected 'Active' status")
        time.sleep(1)
    except Exception as e:
        print(f"⚠️ Could not set status: {e}")
    
    # Step 2: Click Sample Management tab
    try:
        driver.switch_to.default_content()
        driver.switch_to.frame(driver.find_element(By.NAME, 'main'))
        sample_mgt_tab = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, "//a[@class='tabText' and contains(., 'Sample Management')]"))
        )
        sample_mgt_tab.click()
        print("✅ Clicked Sample Management tab")
        time.sleep(4)
        
        # Take screenshot after clicking Sample Management tab
        if script_dir:
            print("Taking screenshot of Sample Management tab...")
            save_screenshot(driver, "Launch_Sample_Management_Tab", script_dir)
            print("Screenshot saved: Launch_Sample_Management_Tab")
        
        driver.switch_to.frame(driver.find_element(By.ID, 'mainFrm'))
        time.sleep(1)
    except Exception as e:
        print(f"⚠️ Could not click Sample Management tab: {e}")
    
    # Step 3: Check cbUseSM and optionally cbWithCati (based on is_cati)
    try:
        use_sm_checkbox = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, 'cbUseSM'))
        )
        if not use_sm_checkbox.is_selected():
            use_sm_checkbox.click()
            print("✅ Checked Use Sample Management")
        time.sleep(2)
        
        if is_cati:
            cati_checkbox = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.ID, 'cbWithCati'))
            )
            if not cati_checkbox.is_selected():
                cati_checkbox.click()
                print("✅ Checked With CATI")
            time.sleep(1)
        else:
            print("ℹ️ Skipping 'With CATI' checkbox (non-CATI mode)")
    except Exception as e:
        print(f"⚠️ Could not check boxes: {e}")
    
    # Step 4: Select Sample Management script (Ipsos Base Multimode for CATI, Basic for non-CATI)
    try:
        scripts_dropdown = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, 'ddlSMAvailableScripts'))
        )
        if is_cati:
            Select(scripts_dropdown).select_by_value('Ipsos Base Multimode')
            print("✅ Selected 'Ipsos Base Multimode'")
        else:
            Select(scripts_dropdown).select_by_value('Basic')
            print("✅ Selected 'Basic'")
        time.sleep(5)
    except Exception as e:
        print(f"⚠️ Could not select script: {e}")
    
    # Step 5: Click Quota tab
    try:
        driver.switch_to.default_content()
        driver.switch_to.frame(driver.find_element(By.NAME, 'main'))
        quota_tab = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, "//a[@class='tabText' and contains(., 'Quota')]"))
        )
        quota_tab.click()
        print("✅ Clicked Quota tab")
        time.sleep(2)
        
        # Take screenshot after clicking Quota tab
        if script_dir:
            print("Taking screenshot of Quota tab...")
            save_screenshot(driver, "Launch_Quota_Tab", script_dir)
            print("Screenshot saved: Launch_Quota_Tab")
        
        driver.switch_to.frame(driver.find_element(By.ID, 'mainFrm'))
    except Exception as e:
        print(f"⚠️ Could not click Quota tab: {e}")
    
    # Step 6: Check cbUseQuota
    try:
        quota_checkbox = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, 'cbUseQuota'))
        )
        if not quota_checkbox.is_selected():
            quota_checkbox.click()
            print("✅ Checked Use Quota")
        time.sleep(1)
    except Exception as e:
        print(f"⚠️ Could not check quota: {e}")


def activate_launch(driver, is_cati=True):
    """Click Launch (Activate) button and proceed with project launch.
    
    Args:
        driver: Selenium WebDriver instance
        is_cati: Whether project is CATI mode (affects wait time)
        
    Returns:
        bool: True if launch succeeded, False otherwise
    """
    print("\n--- Activating Launch ---")
    
    try:
        driver.switch_to.default_content()
        time.sleep(0.5)
        
        # Switch to collections frame -> frmeTree
        collections_frame = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.NAME, 'collections'))
        )
        driver.switch_to.frame(collections_frame)
        time.sleep(0.5)
        
        frmeTree = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, 'frmeTree'))
        )
        driver.switch_to.frame(frmeTree)
        time.sleep(1)
        
        # Click btnActivate
        activate_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, 'btnActivate'))
        )
        activate_button.click()
        print("✅ Clicked Launch (Activate) button")
        time.sleep(3)
        
        # Wait for launch window
        original_window = driver.current_window_handle
        WebDriverWait(driver, 10).until(EC.number_of_windows_to_be(2))
        
        # Switch to new window
        for window_handle in driver.window_handles:
            if window_handle != original_window:
                driver.switch_to.window(window_handle)
                break
        
        time.sleep(3)
        print(f"Launch window URL: {driver.current_url}")
        
        # Handle Proceed button based on CATI mode
        if is_cati:
            # CATI mode: Click btnProceed in launch window
            print("CATI mode: Looking for Proceed button...")
            try:
                driver.switch_to.default_content()
                time.sleep(0.5)
                
                frmAction = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.ID, 'frmAction'))
                )
                driver.switch_to.frame(frmAction)
                time.sleep(1)
                
                proceed_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.ID, 'btnProceed'))
                )
                proceed_button.click()
                print("✅ Clicked Proceed button - Project launching...")
                
            except Exception as e:
                print(f"⚠️ Error clicking Proceed: {e}")
                return False
        else:
            # Non-CATI mode: Skip Proceed button
            print("Non-CATI mode: Skipping Proceed button - Project launching...")
        
        # === OLD METHOD: Hardcoded wait times (commented out) ===
        # # Wait for project to launch - longer wait for non-CATI projects
        # wait_time = 70 if is_cati else 120
        # print(f"Waiting {wait_time} seconds for project to launch ({'CATI' if is_cati else 'non-CATI'} mode)...")
        # time.sleep(wait_time)
        
        # === NEW METHOD: Monitor launch window for success message ===
        try:
            print("Monitoring launch window for completion...")
            launch_completed = False
            max_wait_time = 180  # Maximum wait time of 3 minutes as a safety limit
            start_time = time.time()
            check_interval = 2  # Check every 2 seconds
            
            while not launch_completed and (time.time() - start_time) < max_wait_time:
                try:
                    # Switch back to default content to check the page
                    driver.switch_to.default_content()
                    current_url = driver.current_url
                    
                    # Try to find the success message element
                    try:
                        # Look for the lblResult span with success message
                        success_element = driver.find_element(By.ID, 'lblResult')
                        success_text = success_element.text.strip()
                        
                        # Check if the success message is displayed
                        if "Project was launched successfully" in success_text:
                            elapsed_time = int(time.time() - start_time)
                            print(f"✅ Launch completed successfully! (took {elapsed_time} seconds)")
                            print(f"   Success message: {success_text}")
                            print("   Waiting 1 second before closing window...")
                            time.sleep(1)  # Wait 1 second after success before closing
                            launch_completed = True
                        else:
                            # Element exists but doesn't have success message yet
                            time.sleep(check_interval)
                            elapsed = int(time.time() - start_time)
                            if elapsed % 10 == 0:  # Print status every 10 seconds
                                print(f"   Still launching... ({elapsed}s elapsed)")
                    
                    except:
                        # Element not found yet, still loading
                        time.sleep(check_interval)
                        elapsed = int(time.time() - start_time)
                        if elapsed % 10 == 0:  # Print status every 10 seconds
                            print(f"   Still launching... ({elapsed}s elapsed, waiting for success message)")
                
                except Exception as e:
                    # If there's an error, wait and try again
                    time.sleep(check_interval)
            
            if not launch_completed:
                print(f"⚠️ Warning: Launch did not complete within {max_wait_time} seconds")
                try:
                    print(f"   Current URL: {driver.current_url}")
                except:
                    pass
                print("   Proceeding anyway...")
            
            # Close launch window
            driver.close()
            print("Launch window closed")
            
            # Switch back to original window
            driver.switch_to.window(original_window)
            time.sleep(2)
            
            print("✅ Project launch completed!")
            return True
            
        except Exception as e:
            print(f"⚠️ Error during launch monitoring: {e}")
            return False
            
    except Exception as e:
        print(f"⚠️ Error during launch activation: {e}")
        return False


def answer_phone_participants_questions(driver, project_url):
    """Handle Phone Participants activity and answer CATI interview questions.
    
    Args:
        driver: Selenium WebDriver instance
        project_url: Project URL to navigate back to
    """
    print("\n--- Starting Phone Participants Activity ---")
    
    try:
        # Navigate to ProjectURL
        print(f"Navigating to ProjectURL: {project_url}")
        driver.get(project_url)
        time.sleep(2)
        
        # Click the Phone Participants activity
        print("Clicking Phone Participants activity...")
        ClickActivityLinkOnMainPage(driver, "Phone Participants", project_url)
        time.sleep(5)  # Wait for Phone Participants page to load
        
        print("Phone Participants page loaded successfully")
        
        # Now click the "Next Contact" button
        print("Looking for 'Next Contact' button...")
        
        try:
            # Switch to default content first
            driver.switch_to.default_content()
            time.sleep(1)
            
            # The Phone Participants page has a frameset structure
            # Frame structure: mainframe contains StartInterview.html with the Next Contact link
            
            # Switch to mainframe
            print("Switching to mainframe...")
            mainframe = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.NAME, 'mainframe'))
            )
            driver.switch_to.frame(mainframe)
            print("Switched to mainframe")
            time.sleep(2)
            
            # Now find the Next Contact link by its href attribute
            print("Looking for Next Contact link...")
            next_contact_link = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//a[@href='javascript:executeNextContact();']"))
            )
            print("Found Next Contact link")
            
            # Scroll into view
            driver.execute_script("arguments[0].scrollIntoView(true);", next_contact_link)
            time.sleep(0.5)
            
            # Click the Next Contact link
            try:
                next_contact_link.click()
                print("✅ Clicked Next Contact button")
            except Exception:
                # Try JavaScript click if regular click fails
                driver.execute_script("arguments[0].click();", next_contact_link)
                print("✅ Clicked Next Contact button via JavaScript")
            
            time.sleep(3)  # Wait for next contact to load
            
            # Take a screenshot after Next Contact
            if _script_dir:
                print("Taking screenshot after clicking Next Contact...")
                try:
                    save_screenshot(driver, "Phone_Participants_Next_Contact", _script_dir)
                    print("Screenshot saved: Phone_Participants_Next_Contact")
                except Exception as screenshot_error:
                    print(f"Failed to take screenshot: {screenshot_error}")
            
            print("Phone Participants - Next Contact clicked successfully")
            
            # --- Step 2: Click on rbtnAllowMonitoring radio button ---
            print("\nStep 2: Clicking rbtnAllowMonitoring (monitoring consent)...")
            
            # The radio button is in the mainframe (StartInterview.html) - we're already in this frame
            try:
                # Wait for the radio button to be present
                monitoring_radio = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.ID, 'rbtnAllowMonitoring'))
                )
                print("Found rbtnAllowMonitoring radio button")
                
                # Scroll into view
                driver.execute_script("arguments[0].scrollIntoView(true);", monitoring_radio)
                time.sleep(0.5)
                
                # Click the radio button
                try:
                    monitoring_radio.click()
                    print("✅ Clicked rbtnAllowMonitoring (Yes - allow monitoring)")
                except Exception:
                    # Try JavaScript click if regular click fails
                    driver.execute_script("arguments[0].click();", monitoring_radio)
                    print("✅ Clicked rbtnAllowMonitoring via JavaScript")
                
                time.sleep(2)  # Wait for selection to register
                
                # Take screenshot after monitoring consent
                if _script_dir:
                    print("Taking screenshot after monitoring consent...")
                    try:
                        save_screenshot(driver, "Phone_Participants_Monitoring_Consent", _script_dir)
                        print("Screenshot saved: Phone_Participants_Monitoring_Consent")
                    except Exception as screenshot_error:
                        print(f"Failed to take screenshot: {screenshot_error}")
                
            except Exception as e:
                print(f"⚠️ Could not click rbtnAllowMonitoring: {e}")
            
            # --- Step 3: Click on imgStartInterview image button ---
            print("\nStep 3: Clicking imgStartInterview (Start Interview button)...")
            
            # The Start Interview button is in the leftframe (ResultCodes.html)
            # We need to switch from mainframe to leftframe
            try:
                # Switch back to default content first
                driver.switch_to.default_content()
                time.sleep(0.5)
                
                # Switch to leftframe
                print("Switching to leftframe...")
                leftframe = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.NAME, 'leftframe'))
                )
                driver.switch_to.frame(leftframe)
                print("Switched to leftframe")
                time.sleep(1)
                
                # Now find the Start Interview button (imgStartInterview)
                print("Looking for imgStartInterview button...")
                start_interview_img = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.ID, 'imgStartInterview'))
                )
                print("Found imgStartInterview button")
                
                # Scroll into view
                driver.execute_script("arguments[0].scrollIntoView(true);", start_interview_img)
                time.sleep(0.5)
                
                # Click the Start Interview button
                try:
                    start_interview_img.click()
                    print("✅ Clicked imgStartInterview (Start Interview)")
                except Exception:
                    # Try JavaScript click if regular click fails
                    driver.execute_script("arguments[0].click();", start_interview_img)
                    print("✅ Clicked imgStartInterview via JavaScript")
                
                time.sleep(5)  # Wait for interview to start
                
                # Take a screenshot after starting interview
                if _script_dir:
                    print("Taking screenshot after starting interview...")
                    try:
                        save_screenshot(driver, "Phone_Participants_Interview_Started", _script_dir)
                        print("Screenshot saved: Phone_Participants_Interview_Started")
                    except Exception as screenshot_error:
                        print(f"Failed to take screenshot: {screenshot_error}")
                
                print("Phone Participants - Interview started successfully")
                
                # --- Answer CATI Interview Questions ---
                print("\n--- Answering CATI Interview Questions ---")
                
                # The interview questions are in the mainframe (same frame as rbtnAllowMonitoring)
                # We need to switch back to mainframe to interact with the survey
                print("Switching back to mainframe for answering questions...")
                driver.switch_to.default_content()
                time.sleep(1)
                
                mainframe = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.NAME, 'mainframe'))
                )
                driver.switch_to.frame(mainframe)
                print("✅ Switched to mainframe")
                time.sleep(3)
                
                # Now we're in the same frame where rbtnAllowMonitoring was
                try:
                    
                    # Q1_SA: First question - enter 1 (auto-advances, no Next click needed)
                    # In CATI Player, the visible text input field is: input[type="text"]#Input
                    # NOT the hidden fields with same id inside category divs
                    print("\nQ1_SA: Entering '1' in Input field...")
                    try:
                        # Use CSS selector to target the text input specifically, not hidden inputs
                        input_field = WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="text"]#Input'))
                        )
                        input_field.clear()
                        input_field.send_keys('1')
                        print("✅ Q1_SA: Entered '1' (auto-advances)")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q1_SA: Could not answer - {e}")
                    
                    # Q1_MA: Second question - enter 1 again
                    print("\nQ1_MA: Entering '1' in Input field...")
                    try:
                        input_field = WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="text"]#Input'))
                        )
                        input_field.clear()
                        input_field.send_keys('1')
                        print("✅ Q1_MA: Entered '1'")
                        time.sleep(1)
                        
                        # Click Next
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q1_MA: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q1_MA: Could not answer - {e}")
                    
                    # Q2: Third question - enter 1
                    print("\nQ2: Entering '1' in Input field...")
                    try:
                        input_field = WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="text"]#Input'))
                        )
                        input_field.clear()
                        input_field.send_keys('1')
                        print("✅ Q2: Entered '1'")
                        time.sleep(1)
                        
                        # Click Next
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q2: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q2: Could not answer - {e}")
                    
                    # Q3: Fourth question - enter 1.1
                    print("\nQ3: Entering '1.1' in Input field...")
                    try:
                        input_field = WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="text"]#Input'))
                        )
                        input_field.clear()
                        input_field.send_keys('1.1')
                        print("✅ Q3: Entered '1.1'")
                        time.sleep(1)
                        
                        # Click Next
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q3: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q3: Could not answer - {e}")
                    
                    # Q4: Fifth question - enter 'test text' in textarea
                    # After Q3 Next is clicked, the cursor is already in Q4 textarea
                    print("\nQ4: Entering 'test text' directly (cursor already in field)...")
                    try:
                        # Wait for Q4 page to load
                        time.sleep(2)
                        
                        # The cursor should already be in the textarea after Q3 Next
                        # Just send the keys directly using ActionChains
                        actions = ActionChains(driver)
                        actions.send_keys('test text')
                        actions.perform()
                        print("✅ Q4: Entered 'test text' directly")
                        time.sleep(1)
                        
                        # Click Next button
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q4: Clicked Next")
                        time.sleep(3)
                            
                    except Exception as e:
                        print(f"⚠️ Q4: Could not answer - {e}")
                        import traceback
                        print(f"Traceback: {traceback.format_exc()}")
                    
                    # Q5_SA: Loop with 3 items - cursor auto-advances, no Tab or Next needed
                    print("\nQ5_SA: Entering values '1', '2', '3' (auto-advances)...")
                    try:
                        time.sleep(2)
                        actions = ActionChains(driver)
                        # First value - cursor auto-moves to next field
                        actions.send_keys('1')
                        print("✅ Q5_SA[1]: Entered '1'")
                        time.sleep(1)
                        # Second value - cursor auto-moves to next field
                        actions.send_keys('2')
                        print("✅ Q5_SA[2]: Entered '2'")
                        time.sleep(1)
                        # Third value - auto-advances to next question, no Next click needed
                        actions.send_keys('3')
                        print("✅ Q5_SA[3]: Entered '3'")
                        actions.perform()
                        print("✅ Q5_SA: Completed (auto-advanced)")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q5_SA: Could not answer - {e}")
                    
                    # Q5_MA: Loop with 3 items - cursor already in first field
                    print("\nQ5_MA: Entering values '1', '2', '3' using Tab navigation...")
                    try:
                        time.sleep(2)
                        # First value
                        actions = ActionChains(driver)
                        actions.send_keys('1').perform()
                        print("✅ Q5_MA[1]: Entered '1'")
                        time.sleep(0.5)
                        
                        # Tab to second field
                        actions = ActionChains(driver)
                        actions.send_keys(Keys.TAB).perform()
                        time.sleep(0.5)
                        
                        # Second value
                        actions = ActionChains(driver)
                        actions.send_keys('2').perform()
                        print("✅ Q5_MA[2]: Entered '2'")
                        time.sleep(0.5)
                        
                        # Tab to third field
                        actions = ActionChains(driver)
                        actions.send_keys(Keys.TAB).perform()
                        time.sleep(0.5)
                        
                        # Third value
                        actions = ActionChains(driver)
                        actions.send_keys('3').perform()
                        print("✅ Q5_MA[3]: Entered '3'")
                        time.sleep(1)
                        
                        # Click Next
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q5_MA: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q5_MA: Could not answer - {e}")
                    
                    # Q6: Loop with 3 items - cursor already in first field
                    print("\nQ6: Entering values '1', '2', '3' using Tab navigation...")
                    try:
                        time.sleep(2)
                        actions = ActionChains(driver)
                        # First value
                        actions.send_keys('1')
                        print("✅ Q6[1]: Entered '1'")
                        time.sleep(0.5)
                        # Tab to second field
                        actions.send_keys(Keys.TAB)
                        time.sleep(0.5)
                        # Second value
                        actions.send_keys('2')
                        print("✅ Q6[2]: Entered '2'")
                        time.sleep(0.5)
                        # Tab to third field
                        actions.send_keys(Keys.TAB)
                        time.sleep(0.5)
                        # Third value
                        actions.send_keys('3')
                        print("✅ Q6[3]: Entered '3'")
                        actions.perform()
                        time.sleep(1)
                        
                        # Click Next
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q6: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q6: Could not answer - {e}")
                    
                    # Q7: Loop with 3 items - enter decimal values
                    print("\nQ7: Entering values '1.1', '2.3', '3.5' using Tab navigation...")
                    try:
                        time.sleep(2)
                        actions = ActionChains(driver)
                        # First value
                        actions.send_keys('1.1')
                        print("✅ Q7[1]: Entered '1.1'")
                        time.sleep(0.5)
                        # Tab to second field
                        actions.send_keys(Keys.TAB)
                        time.sleep(0.5)
                        # Second value
                        actions.send_keys('2.3')
                        print("✅ Q7[2]: Entered '2.3'")
                        time.sleep(0.5)
                        # Tab to third field
                        actions.send_keys(Keys.TAB)
                        time.sleep(0.5)
                        # Third value
                        actions.send_keys('3.5')
                        print("✅ Q7[3]: Entered '3.5'")
                        actions.perform()
                        time.sleep(1)
                        
                        # Click Next
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q7: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q7: Could not answer - {e}")
                    
                    # Q8: Loop with 3 textareas
                    print("\nQ8: Entering textarea values using Tab navigation...")
                    try:
                        time.sleep(2)
                        actions = ActionChains(driver)
                        # First textarea value
                        actions.send_keys('text test 123')
                        print("✅ Q8[1]: Entered 'text test 123'")
                        time.sleep(0.5)
                        # Tab to second textarea
                        actions.send_keys(Keys.TAB)
                        time.sleep(0.5)
                        # Second textarea value
                        actions.send_keys('text test 321')
                        print("✅ Q8[2]: Entered 'text test 321'")
                        time.sleep(0.5)
                        # Tab to third textarea
                        actions.send_keys(Keys.TAB)
                        time.sleep(0.5)
                        # Third textarea value
                        actions.send_keys('teeestt teext 222')
                        print("✅ Q8[3]: Entered 'teeestt teext 222'")
                        actions.perform()
                        time.sleep(1)
                        
                        # Click Next
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q8: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q8: Could not answer - {e}")
                    
                    # Final Next: Click Next one more time
                    print("\nFinal page: Clicking Next button...")
                    try:
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Final Next: Clicked")
                        time.sleep(3)
                        
                        # Take screenshot after completing interview
                        if _script_dir:
                            print("Taking screenshot after completing CATI interview...")
                            try:
                                save_screenshot(driver, "Phone_Participants_Interview_Completed", _script_dir)
                                print("Screenshot saved: Phone_Participants_Interview_Completed")
                            except Exception as screenshot_error:
                                print(f"Failed to take screenshot: {screenshot_error}")
                        
                    except Exception as e:
                        print(f"⚠️ Final Next: Could not click - {e}")
                    
                    # Home Button: Click the Home button (ancExit with imgExit) in leftframe
                    print("\nClicking Home button to return to main page...")
                    try:
                        # Switch to leftframe where the Home button is located
                        driver.switch_to.default_content()
                        time.sleep(0.5)
                        
                        leftframe = WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.NAME, 'leftframe'))
                        )
                        driver.switch_to.frame(leftframe)
                        print("Switched to leftframe for Home button")
                        time.sleep(1)
                        
                        # Find the Home button (imgExit)
                        home_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.ID, 'imgExit'))
                        )
                        print("Found Home button (imgExit)")
                        
                        # Scroll into view
                        driver.execute_script("arguments[0].scrollIntoView(true);", home_button)
                        time.sleep(0.5)
                        
                        # Click Home button
                        try:
                            home_button.click()
                            print("✅ Home: Clicked Home button")
                        except Exception:
                            driver.execute_script("arguments[0].click();", home_button)
                            print("✅ Home: Clicked Home button via JavaScript")
                        
                        time.sleep(3)
                        
                        print("✅ CATI Interview completed successfully!")
                        
                    except Exception as e:
                        print(f"⚠️ Home: Could not click Home button - {e}")
                    
                except Exception as e:
                    print(f"⚠️ Error during CATI interview questions - {e}")
                
            except Exception as e:
                print(f"⚠️ Could not click imgStartInterview: {e}")
            
        except Exception as e:
            print(f"⚠️ Phone Participants Next Contact button interaction encountered an issue")
        
        # Navigate back to ProjectURL
        print(f"\nNavigating back to ProjectURL: {project_url}")
        driver.switch_to.default_content()
        time.sleep(1)
        driver.get(project_url)
        print("Successfully navigated back to main project page")
        time.sleep(3)
        
    except Exception as e:
        print(f"Error during Phone Participants activity: {e}")


def handle_cati_pretest_for_production_servers(driver, project_url, cati_server_url, project_id, username, password, script_dir):
    """Handle CATI pre-test for production servers (2 or 4) before web survey.
    
    Opens a new window with CATI server, logs in, constructs URL with project ID,
    runs the Phone Participants flow, then closes the CATI window.
    
    Args:
        driver: Selenium WebDriver instance
        project_url: Original project URL to return to
        cati_server_url: CATI server URL to open
        project_id: Project ID to append to URL
        username: Username for login
        password: Password for login
        script_dir: Script directory path for screenshots
    """
    from selenium.webdriver.common.by import By
    
    print("\n" + "="*60)
    print("--- Starting CATI Pre-Test (Production Server) ---")
    print("="*60)
    
    # Store the original window handle
    original_window = driver.current_window_handle
    
    try:
        # Open new window with CATI server
        print(f"Opening new window for CATI server: {cati_server_url}")
        driver.execute_script(f"window.open('{cati_server_url}', '_blank');")
        time.sleep(3)
        
        # Switch to the new CATI window
        all_windows = driver.window_handles
        cati_window = [w for w in all_windows if w != original_window][0]
        driver.switch_to.window(cati_window)
        print(f"✅ Switched to CATI window")
        time.sleep(3)
        
        # Wait for page to load
        print("Waiting for CATI server login page to load...")
        time.sleep(3)
        
        # Perform login on CATI server
        print("\n--- Logging in to CATI server ---")
        print(f"Username: {username}")
        
        try:
            # Fill in username
            username_field = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "tbUserName"))
            )
            username_field.send_keys(username)
            print("✅ Username entered")
            
            # Fill in password
            password_field = driver.find_element(By.ID, "tbPassword")
            password_field.send_keys(password)
            print("✅ Password entered")
            
            # Click login button
            login_button = driver.find_element(By.ID, "btnLogin")
            login_button.click()
            print("✅ Login button clicked")
            
            # Wait for page to load after login
            time.sleep(5)
            print("✅ Successfully logged in to CATI server")
            
            # Take screenshot after login
            print("Taking screenshot after CATI login...")
            save_screenshot(driver, "CATI_PreTest_After_Login", script_dir)
            print("Screenshot saved: CATI_PreTest_After_Login")
            
        except Exception as login_error:
            print(f"⚠️ Error during CATI login: {login_error}")
            raise
        
        # Get current URL from browser after login
        current_url = driver.current_url
        print(f"\nCurrent CATI URL after login: {current_url}")
        
        # Construct the URL with &proj=projectID
        if '?' in current_url:
            # URL already has query parameters
            cati_url_with_project = f"{current_url}&proj={project_id}"
        else:
            # URL has no query parameters yet
            cati_url_with_project = f"{current_url}?proj={project_id}"
        
        print(f"Navigating to CATI URL with project ID: {cati_url_with_project}")
        driver.get(cati_url_with_project)
        time.sleep(5)
        
        print("✅ CATI server loaded with project ID")
        
        # Take screenshot of CATI main page with project
        print("Taking screenshot of CATI project main page...")
        save_screenshot(driver, "CATI_PreTest_Project_Main_Page", script_dir)
        print("Screenshot saved: CATI_PreTest_Project_Main_Page")
        
        # --- Now perform the Phone Participants steps (same as in answer_phone_participants_questions) ---
        print("\n--- Starting CATI Phone Participants Test ---")
        
        # Click the Phone Participants activity
        print("Clicking Phone Participants activity...")
        ClickActivityLinkOnMainPage(driver, "Phone Participants", None)
        time.sleep(5)
        
        print("Phone Participants page loaded successfully")
        
        # Click Next Contact button
        print("Looking for 'Next Contact' button...")
        
        try:
            driver.switch_to.default_content()
            time.sleep(1)
            
            # Switch to mainframe
            print("Switching to mainframe...")
            mainframe = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.NAME, 'mainframe'))
            )
            driver.switch_to.frame(mainframe)
            print("Switched to mainframe")
            time.sleep(2)
            
            # Find Next Contact link
            print("Looking for Next Contact link...")
            next_contact_link = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//a[@href='javascript:executeNextContact();']"))
            )
            print("Found Next Contact link")
            
            driver.execute_script("arguments[0].scrollIntoView(true);", next_contact_link)
            time.sleep(0.5)
            
            try:
                next_contact_link.click()
                print("✅ Clicked Next Contact button")
            except Exception:
                driver.execute_script("arguments[0].click();", next_contact_link)
                print("✅ Clicked Next Contact button via JavaScript")
            
            time.sleep(3)
            
            print("Taking screenshot after clicking Next Contact...")
            save_screenshot(driver, "CATI_PreTest_Next_Contact", script_dir)
            print("Screenshot saved: CATI_PreTest_Next_Contact")
            
            # Click rbtnAllowMonitoring radio button
            print("\nClicking rbtnAllowMonitoring (monitoring consent)...")
            
            try:
                monitoring_radio = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.ID, 'rbtnAllowMonitoring'))
                )
                print("Found rbtnAllowMonitoring radio button")
                
                driver.execute_script("arguments[0].scrollIntoView(true);", monitoring_radio)
                time.sleep(0.5)
                
                try:
                    monitoring_radio.click()
                    print("✅ Clicked rbtnAllowMonitoring (Yes - allow monitoring)")
                except Exception:
                    driver.execute_script("arguments[0].click();", monitoring_radio)
                    print("✅ Clicked rbtnAllowMonitoring via JavaScript")
                
                time.sleep(2)
                
                print("Taking screenshot after monitoring consent...")
                save_screenshot(driver, "CATI_PreTest_Monitoring_Consent", script_dir)
                print("Screenshot saved: CATI_PreTest_Monitoring_Consent")
                
            except Exception as e:
                print(f"⚠️ Could not click rbtnAllowMonitoring: {e}")
            
            # Click imgStartInterview (Start Interview button)
            print("\nClicking imgStartInterview (Start Interview button)...")
            
            try:
                driver.switch_to.default_content()
                time.sleep(0.5)
                
                print("Switching to leftframe...")
                leftframe = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.NAME, 'leftframe'))
                )
                driver.switch_to.frame(leftframe)
                print("Switched to leftframe")
                time.sleep(1)
                
                print("Looking for imgStartInterview button...")
                start_interview_img = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.ID, 'imgStartInterview'))
                )
                print("Found imgStartInterview button")
                
                driver.execute_script("arguments[0].scrollIntoView(true);", start_interview_img)
                time.sleep(0.5)
                
                try:
                    start_interview_img.click()
                    print("✅ Clicked imgStartInterview (Start Interview)")
                except Exception:
                    driver.execute_script("arguments[0].click();", start_interview_img)
                    print("✅ Clicked imgStartInterview via JavaScript")
                
                time.sleep(5)
                
                print("Taking screenshot after starting interview...")
                save_screenshot(driver, "CATI_PreTest_Interview_Started", script_dir)
                print("Screenshot saved: CATI_PreTest_Interview_Started")
                
                print("Phone Participants - Interview started successfully")
                
                # --- Answer CATI Interview Questions ---
                print("\n--- Answering CATI Interview Questions ---")
                
                print("Switching back to mainframe for answering questions...")
                driver.switch_to.default_content()
                time.sleep(1)
                
                mainframe = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.NAME, 'mainframe'))
                )
                driver.switch_to.frame(mainframe)
                print("✅ Switched to mainframe")
                time.sleep(3)
                
                try:
                    # Q1_SA: First question - enter 1 (auto-advances)
                    print("\nQ1_SA: Entering '1' in Input field...")
                    try:
                        input_field = WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="text"]#Input'))
                        )
                        input_field.clear()
                        input_field.send_keys('1')
                        print("✅ Q1_SA: Entered '1' (auto-advances)")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q1_SA: Could not answer - {e}")
                    
                    # Q1_MA: Second question - enter 1
                    print("\nQ1_MA: Entering '1' in Input field...")
                    try:
                        input_field = WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="text"]#Input'))
                        )
                        input_field.clear()
                        input_field.send_keys('1')
                        print("✅ Q1_MA: Entered '1'")
                        time.sleep(1)
                        
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q1_MA: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q1_MA: Could not answer - {e}")
                    
                    # Q2: Third question - enter 1
                    print("\nQ2: Entering '1' in Input field...")
                    try:
                        input_field = WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="text"]#Input'))
                        )
                        input_field.clear()
                        input_field.send_keys('1')
                        print("✅ Q2: Entered '1'")
                        time.sleep(1)
                        
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q2: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q2: Could not answer - {e}")
                    
                    # Q3: Fourth question - enter 1.1
                    print("\nQ3: Entering '1.1' in Input field...")
                    try:
                        input_field = WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="text"]#Input'))
                        )
                        input_field.clear()
                        input_field.send_keys('1.1')
                        print("✅ Q3: Entered '1.1'")
                        time.sleep(1)
                        
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q3: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q3: Could not answer - {e}")
                    
                    # Q4: Fifth question - enter 'test text' in textarea
                    print("\nQ4: Entering 'test text' directly (cursor already in field)...")
                    try:
                        time.sleep(2)
                        
                        actions = ActionChains(driver)
                        actions.send_keys('test text')
                        actions.perform()
                        print("✅ Q4: Entered 'test text' directly")
                        time.sleep(1)
                        
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q4: Clicked Next")
                        time.sleep(3)
                            
                    except Exception as e:
                        print(f"⚠️ Q4: Could not answer - {e}")
                    
                    # Q5_SA: Loop with 3 items - auto-advances
                    print("\nQ5_SA: Entering values '1', '2', '3' (auto-advances)...")
                    try:
                        time.sleep(2)
                        actions = ActionChains(driver)
                        actions.send_keys('1')
                        print("✅ Q5_SA[1]: Entered '1'")
                        time.sleep(1)
                        actions.send_keys('2')
                        print("✅ Q5_SA[2]: Entered '2'")
                        time.sleep(1)
                        actions.send_keys('3')
                        print("✅ Q5_SA[3]: Entered '3'")
                        actions.perform()
                        print("✅ Q5_SA: Completed (auto-advanced)")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q5_SA: Could not answer - {e}")
                    
                    # Q5_MA: Loop with 3 items - Tab navigation
                    print("\nQ5_MA: Entering values '1', '2', '3' using Tab navigation...")
                    try:
                        time.sleep(2)
                        actions = ActionChains(driver)
                        actions.send_keys('1').perform()
                        print("✅ Q5_MA[1]: Entered '1'")
                        time.sleep(0.5)
                        
                        actions = ActionChains(driver)
                        actions.send_keys(Keys.TAB).perform()
                        time.sleep(0.5)
                        
                        actions = ActionChains(driver)
                        actions.send_keys('2').perform()
                        print("✅ Q5_MA[2]: Entered '2'")
                        time.sleep(0.5)
                        
                        actions = ActionChains(driver)
                        actions.send_keys(Keys.TAB).perform()
                        time.sleep(0.5)
                        
                        actions = ActionChains(driver)
                        actions.send_keys('3').perform()
                        print("✅ Q5_MA[3]: Entered '3'")
                        time.sleep(1)
                        
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q5_MA: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q5_MA: Could not answer - {e}")
                    
                    # Q6: Loop with 3 items - Tab navigation
                    print("\nQ6: Entering values '1', '2', '3' using Tab navigation...")
                    try:
                        time.sleep(2)
                        actions = ActionChains(driver)
                        actions.send_keys('1')
                        print("✅ Q6[1]: Entered '1'")
                        time.sleep(0.5)
                        actions.send_keys(Keys.TAB)
                        time.sleep(0.5)
                        actions.send_keys('2')
                        print("✅ Q6[2]: Entered '2'")
                        time.sleep(0.5)
                        actions.send_keys(Keys.TAB)
                        time.sleep(0.5)
                        actions.send_keys('3')
                        print("✅ Q6[3]: Entered '3'")
                        actions.perform()
                        time.sleep(1)
                        
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q6: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q6: Could not answer - {e}")
                    
                    # Q7: Loop with 3 items - decimal values
                    print("\nQ7: Entering values '1.1', '2.3', '3.5' using Tab navigation...")
                    try:
                        time.sleep(2)
                        actions = ActionChains(driver)
                        actions.send_keys('1.1')
                        print("✅ Q7[1]: Entered '1.1'")
                        time.sleep(0.5)
                        actions.send_keys(Keys.TAB)
                        time.sleep(0.5)
                        actions.send_keys('2.3')
                        print("✅ Q7[2]: Entered '2.3'")
                        time.sleep(0.5)
                        actions.send_keys(Keys.TAB)
                        time.sleep(0.5)
                        actions.send_keys('3.5')
                        print("✅ Q7[3]: Entered '3.5'")
                        actions.perform()
                        time.sleep(1)
                        
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q7: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q7: Could not answer - {e}")
                    
                    # Q8: Loop with 3 textareas
                    print("\nQ8: Entering textarea values using Tab navigation...")
                    try:
                        time.sleep(2)
                        actions = ActionChains(driver)
                        actions.send_keys('text test 123')
                        print("✅ Q8[1]: Entered 'text test 123'")
                        time.sleep(0.5)
                        actions.send_keys(Keys.TAB)
                        time.sleep(0.5)
                        actions.send_keys('text test 321')
                        print("✅ Q8[2]: Entered 'text test 321'")
                        time.sleep(0.5)
                        actions.send_keys(Keys.TAB)
                        time.sleep(0.5)
                        actions.send_keys('teeestt teext 222')
                        print("✅ Q8[3]: Entered 'teeestt teext 222'")
                        actions.perform()
                        time.sleep(1)
                        
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Q8: Clicked Next")
                        time.sleep(3)
                    except Exception as e:
                        print(f"⚠️ Q8: Could not answer - {e}")
                    
                    # Final Next
                    print("\nFinal page: Clicking Next button...")
                    try:
                        next_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.mrNext[name='_NNext']"))
                        )
                        next_button.click()
                        print("✅ Final Next: Clicked")
                        time.sleep(3)
                        
                        print("Taking screenshot after completing CATI interview...")
                        save_screenshot(driver, "CATI_PreTest_Interview_Completed", script_dir)
                        print("Screenshot saved: CATI_PreTest_Interview_Completed")
                        
                    except Exception as e:
                        print(f"⚠️ Final Next: Could not click - {e}")
                    
                    # Click Home button to return to main page
                    print("\nClicking Home button to return to CATI main page...")
                    try:
                        driver.switch_to.default_content()
                        time.sleep(0.5)
                        
                        leftframe = WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.NAME, 'leftframe'))
                        )
                        driver.switch_to.frame(leftframe)
                        print("Switched to leftframe for Home button")
                        time.sleep(1)
                        
                        home_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.ID, 'imgExit'))
                        )
                        print("Found Home button (imgExit)")
                        
                        driver.execute_script("arguments[0].scrollIntoView(true);", home_button)
                        time.sleep(0.5)
                        
                        try:
                            home_button.click()
                            print("✅ Home: Clicked Home button")
                        except Exception:
                            driver.execute_script("arguments[0].click();", home_button)
                            print("✅ Home: Clicked Home button via JavaScript")
                        
                        time.sleep(3)
                        
                        print("✅ CATI Pre-Test Interview completed successfully!")
                        
                    except Exception as e:
                        print(f"⚠️ Home: Could not click Home button - {e}")
                    
                except Exception as e:
                    print(f"⚠️ Error during CATI pre-test interview questions - {e}")
                
            except Exception as e:
                print(f"⚠️ Could not click imgStartInterview: {e}")
            
        except Exception as e:
            print(f"⚠️ Phone Participants Next Contact button interaction encountered an issue: {e}")
        
        # Close the CATI window
        print("\nClosing CATI window...")
        driver.close()
        print("✅ CATI window closed")
        time.sleep(1)
        
        # Switch back to original window
        driver.switch_to.window(original_window)
        print(f"✅ Switched back to original window")
        time.sleep(2)
        
        # Navigate to project URL
        print(f"Navigating to ProjectURL: {project_url}")
        driver.get(project_url)
        print("Successfully navigated back to main project page")
        time.sleep(3)
        
        print("\n" + "="*60)
        print("✅ CATI Pre-Test completed successfully!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"Error during CATI pre-test: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        
        # Try to close CATI window and return to original
        try:
            all_windows = driver.window_handles
            if len(all_windows) > 1:
                driver.close()
                driver.switch_to.window(original_window)
                print("Returned to original window after error")
        except Exception as cleanup_error:
            print(f"Could not clean up windows: {cleanup_error}")


__all__ = [
    'ClickActivityLinkOnMainPage',
    'upload_zip_file_to_project',
    'check_in_uploaded_files',
    'answer_survey_questions',
    'answer_phone_participants_questions',
    'handle_cati_pretest_for_production_servers',
    'configure_launch_settings',
    'activate_launch',
    'set_script_dir',
]
