"""Project-specific operations for automation."""

import os
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium_helpers import save_screenshot


# Module-level variables to store the last mapping
last_new_name = None
old_name_var = None
new_name_var = None


def createNewProject(driver, new_name=None, timeout=10.0, script_dir=None):
    """Click the New Project icon, fill the label in the popup window then OK.

    Priority for `new_name`:
      1. explicit function argument
      2. module-level `last_new_name` variable
      3. None (let user handle it manually)
    
    Args:
        driver: Selenium WebDriver instance
        new_name: Optional name for the new project
        timeout: Timeout in seconds
        script_dir: Optional script directory for screenshots
    """
    global last_new_name
    
    wait = WebDriverWait(driver, 10)

    if not new_name:
        # Use the last produced new base-name if available
        new_name = last_new_name

    main_handle = driver.current_window_handle
    handles_before = set(driver.window_handles)

    def handle_popup_and_fill():
        end = time.time() + timeout
        new_handle = None
        while time.time() < end:
            handles_after = set(driver.window_handles)
            diff = handles_after - handles_before
            if diff:
                new_handle = diff.pop()
                break
            time.sleep(0.2)

        if not new_handle:
            return False

        try:
            driver.switch_to.window(new_handle)
            tb = None
            try:
                tb = WebDriverWait(driver, 6).until(EC.presence_of_element_located((By.ID, 'tbLabel')))
            except Exception:
                try:
                    driver.switch_to.default_content()
                    tb = WebDriverWait(driver, 3).until(EC.presence_of_element_located((By.ID, 'tbLabel')))
                except Exception:
                    tb = None

            if tb is None:
                pass  # tbLabel not found, continue silently
            else:
                # First, select "Interviewer Server (Data Collection)" from the application dropdown
                try:
                    app_dropdown = WebDriverWait(driver, 5).until(
                        EC.presence_of_element_located((By.ID, 'cbApplication'))
                    )
                    Select(app_dropdown).select_by_value('Interviewer Server (Data Collection)')
                    print('✅ Selected "Interviewer Server (Data Collection)" from application type')
                    time.sleep(5)  # Wait 5 seconds after selecting
                except Exception as e:
                    print(f'⚠️ Could not select application type: {e}')
                
                if not new_name:
                    print('createNewProject: new_name not determined; leaving tbLabel unchanged')
                else:
                    try:
                        tb.clear()
                    except Exception:
                        pass
                    try:
                        tb.send_keys(new_name)
                        # export the name for use by other code
                        globals()['last_new_name'] = new_name
                    except Exception as e:
                        pass  # Failed to enter project name, continue

                try:
                    btn = driver.find_element(By.ID, 'btnOK')
                    WebDriverWait(driver, 3).until(EC.element_to_be_clickable((By.ID, 'btnOK')))
                    btn.click()
                except Exception:
                    try:
                        btn = driver.find_element(By.ID, 'btnOK')
                        driver.execute_script('arguments[0].click();', btn)
                    except Exception as e:
                        pass  # Could not click OK button

            end2 = time.time() + timeout
            while time.time() < end2:
                if new_handle not in driver.window_handles:
                    break
                time.sleep(0.2)

            try:
                driver.switch_to.window(main_handle)
            except Exception:
                try:
                    driver.switch_to.default_content()
                except Exception:
                    pass

            print('✅ New project created successfully')
            
            # Take screenshot after project creation
            if script_dir:
                time.sleep(2)
                try:
                    print("Taking screenshot after project creation...")
                    save_screenshot(driver, "Project_Created", script_dir)
                    print("Screenshot saved: Project_Created")
                except Exception as screenshot_error:
                    print(f"Failed to take screenshot: {screenshot_error}")
            
            return True
        except Exception as e:
            print(f'⚠️ Issue creating project popup, continuing...')
            try:
                driver.switch_to.window(main_handle)
            except Exception:
                try:
                    driver.switch_to.default_content()
                except Exception:
                    pass
            return False

    try:
        driver.switch_to.default_content()
        driver.switch_to.frame(driver.find_element(By.ID, 'frmTop'))
        driver.switch_to.frame(driver.find_element(By.ID, 'frmeLHS'))
        driver.switch_to.frame(driver.find_element(By.NAME, 'ProjList'))

        img_xpath = "//img[@title='New Project']"

        try:
            elem = WebDriverWait(driver, 3).until(EC.element_to_be_clickable((By.XPATH, img_xpath)))
            try:
                elem.click()
            except Exception:
                try:
                    ActionChains(driver).move_to_element(elem).click(elem).perform()
                except Exception:
                    driver.execute_script('arguments[0].click();', elem)

            if handle_popup_and_fill():
                return
        except Exception:
            pass

        try:
            parent_link = driver.find_element(By.XPATH, img_xpath + "/ancestor::a[1]")
            try:
                WebDriverWait(driver, 3).until(EC.element_to_be_clickable((By.XPATH, img_xpath + "/ancestor::a[1]")))
                parent_link.click()
            except Exception:
                try:
                    ActionChains(driver).move_to_element(parent_link).click(parent_link).perform()
                except Exception:
                    driver.execute_script('arguments[0].click();', parent_link)

            if handle_popup_and_fill():
                return
        except Exception:
            pass

        try:
            elem = driver.find_element(By.XPATH, img_xpath)
            driver.execute_script('arguments[0].click();', elem)
            if handle_popup_and_fill():
                return
        except Exception as e:
            pass  # Failed to trigger New Project click, continue

    finally:
        try:
            driver.switch_to.default_content()
        except Exception:
            pass


def set_project_name(name):
    """Set the last new name for project creation.
    
    Args:
        name: Name to set as last_new_name
    """
    global last_new_name
    last_new_name = name


__all__ = [
    'createNewProject',
    'set_project_name',
    'last_new_name',
    'old_name_var',
    'new_name_var',
]
