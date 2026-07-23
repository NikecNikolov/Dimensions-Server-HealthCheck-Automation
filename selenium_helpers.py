"""Selenium helper functions for browser automation."""

import os
import time
import inspect
from datetime import datetime
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def save_screenshot(driver, picName, script_dir=None):
    """Save a screenshot with date suffix.
    
    Args:
        driver: Selenium WebDriver instance
        picName: Base name for the screenshot file
        script_dir: Optional script directory path. If not provided, uses caller's directory
    """
    # Get current date in DDMMYY format
    date_suffix = datetime.now().strftime("_%d%m%y")

    # Final filename with date
    filename = f"{picName}{date_suffix}.png"

    # Get the directory - use provided script_dir or fall back to caller's directory
    if script_dir is None:
        frame = inspect.stack()[1]
        caller_file = frame.filename
        script_dir = os.path.dirname(os.path.abspath(caller_file))
    
    # Create Output Files for Check/Screenshots folder structure
    output_folder = os.path.join(script_dir, "Output Files for Check")
    screenshots_folder = os.path.join(output_folder, "Screenshots")

    # Create folders if they don't exist
    os.makedirs(screenshots_folder, exist_ok=True)

    # Full path for screenshot
    screenshot_path = os.path.join(screenshots_folder, filename)

    # Delete existing file if present
    if os.path.exists(screenshot_path):
        try:
            os.remove(screenshot_path)
            print(f"🗑️ Old screenshot deleted: {screenshot_path}")
        except Exception as e:
            print(f"⚠️ Failed to delete existing file: {e}")

    # Save new screenshot
    success = driver.save_screenshot(screenshot_path)

    if success:
        print(f"✅ Screenshot saved to: {screenshot_path}")
    else:
        print("❌ Screenshot failed to save.")


def click_activity_link(driver, activity_text, url=None, keep_window_open=False, script_dir=None):
    """Click a main-page activity link (handles nested iframes and new windows).
    
    Universal function to click an activity link by its visible text on the main page.
    
    Args:
        driver: Selenium WebDriver instance
        activity_text: the visible text of the activity link to click (e.g., 'Build')
        url: optional URL to load before searching/clicking
        keep_window_open: if True, don't close or screenshot the new window
        script_dir: optional script directory for screenshots
    """
    if url:
        driver.get(url)
        print(f"Loaded URL: {url}")
        time.sleep(0.2)
    # Always switch to default content before searching for the link
    try:
        driver.switch_to.default_content()
    except Exception:
        pass
    wait = WebDriverWait(driver, 10)
    try:
        # Store current window handles before click
        original_window = driver.current_window_handle
        handles_before = set(driver.window_handles)

        # Switch to 'frmTop' iframe
        driver.switch_to.frame(driver.find_element(By.ID, 'frmTop'))
        # Switch to 'frmeRHS' iframe inside 'frmTop'
        driver.switch_to.frame(driver.find_element(By.ID, 'frmeRHS'))
        # Find the <a class='RoundedTableText'> element with the given text
        xpath = f"//a[contains(@class, 'RoundedTableText') and normalize-space(text())='{activity_text}']"
        elem = wait.until(EC.element_to_be_clickable((By.XPATH, xpath)))
        elem.click()
        print(f"Clicked the activity link with text '{activity_text}' in nested iframes.")

        # After click, check if a new window/tab opened
        time.sleep(0.2)  # Give time for new window/tab to open
        handles_after = set(driver.window_handles)
        new_windows = handles_after - handles_before
        if new_windows:
            new_window_handle = new_windows.pop()
            print(f"New window/tab opened: {new_window_handle}")
            
            # If keep_window_open is True, don't take screenshot or close - let caller handle it
            if not keep_window_open:
                driver.switch_to.window(new_window_handle)
                time.sleep(0.2)  # Wait for new window/tab to load
                save_screenshot(driver, f"Activity_{activity_text}_newwindow", script_dir)
                driver.close()
                print(f"Closed new window/tab: {new_window_handle}")
                driver.switch_to.window(original_window)
        else:
            # No new window/tab, just take screenshot of current window after click
            if not keep_window_open:
                driver.switch_to.default_content()
                save_screenshot(driver, f"Activity_{activity_text}", script_dir)
    except Exception as e:
        print(f"⚠️ Could not access '{activity_text}' activity - may already be in correct location")
    finally:
        # Always return to default content
        try:
            driver.switch_to.default_content()
        except Exception:
            pass
    time.sleep(0.2)


def upload_files_via_menu(driver, file_paths, timeout: float = 20.0) -> bool:
    """Upload helper: click the Upload menu item, switch to the upload popup and set the file input.
    
    The function will try to locate the Upload menu item inside known
    framesets (e.g., "frmTop" > "frmeRHS"). It will then attempt to find
    a new popup window, switch to it, and locate the file input element
    `#file_0` (if present) and send the joined list of file paths into
    that input.
    
    Args:
        driver: Selenium WebDriver instance
        file_paths: List of absolute file paths to upload
        timeout: Maximum time to wait for elements
    
    Returns:
        bool: True if upload succeeded, False otherwise
    """
    if not file_paths:
        print('upload_files_via_menu: no file paths provided')
        return False

    # Ensure all paths are absolute
    abs_paths = [os.path.abspath(p) for p in file_paths]
    combined_path = '\n'.join(abs_paths)
    original_window = driver.current_window_handle
    handles_before = set(driver.window_handles)

    try:
        driver.switch_to.default_content()
        # Try common iframe locations where the Upload menu lives
        upload_el = None
        try:
            driver.switch_to.frame('frmTop')
            try:
                driver.switch_to.frame('frmeRHS')
                try:
                    upload_el = WebDriverWait(driver, 3).until(
                        EC.element_to_be_clickable((By.ID, 'muUpload_text'))
                    )
                    try:
                        upload_el.click()
                    except Exception:
                        driver.execute_script('arguments[0].click();', upload_el)
                except Exception:
                    pass
            except Exception:
                pass
        except Exception:
            pass

        if upload_el is None:
            print('upload_files_via_menu: could not find Upload menu item')
            return False

        # Wait for new window to appear
        time.sleep(0.5)
        end = time.time() + timeout
        upload_window = None
        while time.sleep() < end:
            handles_after = set(driver.window_handles)
            if len(handles_after) > len(handles_before):
                diff = handles_after - handles_before
                upload_window = list(diff)[0]
                break
            time.sleep(0.2)

        if upload_window is None:
            print('upload_files_via_menu: upload window did not appear')
            return False

        # Switch to upload window and find the file input
        driver.switch_to.window(upload_window)
        file_input = None
        try:
            file_input = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.ID, 'file_0'))
            )
        except Exception:
            print('upload_files_via_menu: file input #file_0 not found')
            driver.switch_to.window(original_window)
            return False

        # Send the first file path to the input (common pattern for file upload)
        # Some systems allow multiple paths separated by newline
        try:
            file_input.send_keys(combined_path)
            print(f'upload_files_via_menu: sent {len(abs_paths)} file path(s) to input')
        except Exception as e:
            try:
                driver.execute_script("arguments[0].value = arguments[1];", file_input, abs_paths[0])
                print(f'upload_files_via_menu: set file path via JavaScript')
            except Exception as e2:
                print(f'upload_files_via_menu: failed to set file path: {e}')
                driver.switch_to.window(original_window)
                return False

        time.sleep(0.5)

        # Optionally try to click a known upload button if present
        try:
            btn = driver.find_element(By.ID, 'btnUploadFile')
            btn.click()
            print('upload_files_via_menu: clicked btnUploadFile')
        except Exception:
            pass  # No button found or click failed

        # Wait a bit then return to original window
        time.sleep(1)
        driver.switch_to.window(original_window)
        return True
    except Exception as e:
        print(f'upload_files_via_menu: ERROR - {e}')
        try:
            driver.switch_to.window(original_window)
        except Exception:
            pass
        return False


def upload_participants_txt(driver, file_path):
    """Upload a .txt file on the Participants page.
    
    Frame structure: 
    - Participants.html (top)
      - Banner.html frame
      - Frameset with 'main' frame (menu.html)
        - iframe 'mainFrm' (location.html - the actual form)
    
    Args:
        driver: Selenium WebDriver instance
        file_path: Path to the .txt file to upload
        
    Returns:
        bool: True if upload succeeded, False otherwise
    """
    if not os.path.exists(file_path):
        print(f"upload_participants_txt: ERROR - file not found: {file_path}")
        return False
    
    abs_path = os.path.abspath(file_path)
    print(f"upload_participants_txt: uploading: {abs_path}")
    
    original = None
    
    try:
        # Check if driver is still valid
        try:
            test_url = driver.current_url
            print(f"upload_participants_txt: driver is active, current_url={test_url}")
        except Exception as e:
            print(f"upload_participants_txt: ERROR - driver session is invalid: {e}")
            return False
        
        original = driver.current_window_handle
        
        # Navigate to top-level content first
        driver.switch_to.default_content()
        time.sleep(0.5)
        
        # Switch to 'main' frame (the second frame in the nested frameset)
        try:
            main_frame = driver.find_element(By.NAME, 'main')
            driver.switch_to.frame(main_frame)
        except Exception as e:
            print(f"upload_participants_txt: ERROR - could not find 'main' frame: {e}")
            try:
                driver.switch_to.frame(1)
            except Exception as e2:
                print(f"upload_participants_txt: ERROR - could not switch to frame by index: {e2}")
                return False
        
        # Now switch to mainFrm iframe inside the main frame
        try:
            main_frm = driver.find_element(By.NAME, 'mainFrm')
            driver.switch_to.frame(main_frm)
        except Exception as e:
            print(f"upload_participants_txt: ERROR - could not find 'mainFrm' iframe: {e}")
            return False
        
        before = set(driver.window_handles)
        
        # Click Load File button
        print("upload_participants_txt: clicking btnLoadFile...")
        load_btn = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.ID, 'btnLoadFile'))
        )
        try:
            load_btn.click()
        except Exception:
            driver.execute_script('arguments[0].click();', load_btn)
        print("upload_participants_txt: btnLoadFile clicked")
        
        # Wait for dialog window to open
        timeout = 5.0
        end = time.time() + timeout
        new_handle = None
        while time.time() < end:
            try:
                after = set(driver.window_handles)
                diff = after - before
                if diff:
                    new_handle = diff.pop()
                    break
            except Exception:
                time.sleep(0.1)
            time.sleep(0.2)
        
        if not new_handle:
            print("upload_participants_txt: ERROR - upload window did not open")
            return False
        
        driver.switch_to.window(new_handle)
        time.sleep(2)
        
        # Switch to upload iframe
        try:
            driver.switch_to.default_content()
            upload_iframe = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.ID, 'upload'))
            )
            driver.switch_to.frame(upload_iframe)
        except Exception as e:
            print(f"upload_participants_txt: ERROR - could not find upload iframe: {e}")
            driver.switch_to.window(original)
            return False
        
        # Find the fileUpload input
        file_input = None
        try:
            file_input = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.ID, 'fileUpload'))
            )
        except Exception:
            try:
                file_input = WebDriverWait(driver, 3).until(
                    EC.presence_of_element_located((By.NAME, "fileUpload"))
                )
            except Exception:
                try:
                    file_input = WebDriverWait(driver, 3).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']"))
                    )
                except Exception as e:
                    print(f"upload_participants_txt: ERROR - file input not found: {e}")
                    driver.switch_to.window(original)
                    return False
        
        # Send file path
        try:
            file_input.send_keys(abs_path)
        except Exception:
            try:
                driver.execute_script('arguments[0].click();', file_input)
                time.sleep(0.5)
                file_input.send_keys(abs_path)
            except Exception as e:
                print(f"upload_participants_txt: ERROR - failed to send path: {e}")
                driver.switch_to.window(original)
                return False
        
        # Click upload button
        try:
            btn = WebDriverWait(driver, 3).until(
                EC.element_to_be_clickable((By.ID, 'btnUpload'))
            )
            try:
                btn.click()
            except Exception:
                driver.execute_script('arguments[0].click();', btn)
            print("upload_participants_txt: btnUpload clicked")
        except Exception:
            print("upload_participants_txt: no upload button found")
        
        # Wait for dialog to close
        timeout = 10.0
        end = time.time() + timeout
        while time.time() < end:
            try:
                if new_handle not in driver.window_handles:
                    break
            except Exception:
                break
            time.sleep(0.3)
        
        # Return to original window
        try:
            driver.switch_to.window(original)
        except Exception:
            driver.switch_to.default_content()
        
        time.sleep(1)
        driver.switch_to.default_content()
        
        # Navigate back to the correct frames
        try:
            driver.switch_to.frame(driver.find_element(By.NAME, 'main'))
            driver.switch_to.frame(driver.find_element(By.NAME, 'mainFrm'))
        except Exception:
            try:
                driver.switch_to.frame(1)
                driver.switch_to.frame(0)
            except Exception:
                pass
        
        # Click Import Participants button
        import_btn = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.ID, 'btnImportParticipants'))
        )
        try:
            import_btn.click()
        except Exception:
            driver.execute_script('arguments[0].click();', import_btn)
        print("upload_participants_txt: btnImportParticipants clicked")
        time.sleep(10)
        
        return True
        
    except Exception as e:
        print(f"upload_participants_txt: unexpected error: {e}")
        import traceback
        print(f"upload_participants_txt: {traceback.format_exc()}")
        try:
            if original:
                driver.switch_to.window(original)
        except Exception:
            pass
        return False
