from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
import os
import time

DEBUG=False
OUTPUT_PATH="./sonar_cube_out" # Directory to save hotspots and issues
SONAR_CUBE_BASE_URL="https://sonarqube.hostname.com"
PROJECT_ID="my-project_nnbd75f-445b-5235-5345-sfbb54y3"

# Saves a page as html and png (Only Firefox supports screenshots)
def save_page(driver, output_path, page_name, output_type='both'):
    os.makedirs(output_path, exist_ok=True)
    html_response = driver.page_source
    if os.path.exists(output_path):
        if output_type in ['html', 'both']:
            page_file_name=f"{page_name}.html"
            if DEBUG:
                page_file_name=f"{page_name}.html"
            save_as=os.path.join(output_path, page_file_name)
            # if DEBUG: print(f"Saving current page to {save_as}")
            html_response_trimmed=html_response
            # html_response_trimmed=re.sub(r"^.*<body", "<html><body", html_response)
            # html_response_trimmed=re.sub(r"</body>.*", "</body></html>", html_response_trimmed)
            # html_response_trimmed=re.sub(r"\\n", "\n", html_response_trimmed)
            with open(save_as, "w") as f:
                f.write(str(html_response_trimmed))
    
        if output_type in ['image', 'both']:
            try:
                save_as_png = os.path.join(output_path, f"{page_name}.png")
                driver.save_full_page_screenshot(save_as_png)
                #if DEBUG: print(f"Saving current page state to {save_as_png}")
            except:
                if DEBUG: print(f"Failed to save a screenshot, note that Chrome does not support screenshot API")
    else:
        if DEBUG: print(f"WARNING: {output_path} does not exists, html output not saved")


# The Firefox browser will open automatically
driver = webdriver.Firefox()


driver.get(f"{SONAR_CUBE_BASE_URL}/")

# Wait for the user menu to appear - this would indicate we have been logged in
wait = WebDriverWait(driver, 60*5) # wait 5 minutes for the user to login
wait.until(EC.presence_of_element_located((By.ID, "dropdown-menu-trigger"))) # Replace with an actual element from your post-login page
#id=otp
# {SONAR_CUBE_BASE_URL}/dashboard?id={PROJECT_ID}
# {SONAR_CUBE_BASE_URL}/security_hotspots?id={PROJECT_ID}


# Process HOTSPOTS
driver.get(f"{SONAR_CUBE_BASE_URL}/security_hotspots?id={PROJECT_ID}")
# accordion = driver.find_element(By.ID, "hotspot-category-MEDIUM-subnavigation-accordion")
accordion = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "hotspot-category-MEDIUM-subnavigation-accordion")))
hotspot_buttons = accordion.find_elements(By.TAG_NAME, "button")
len_hotspot_buttons = len(hotspot_buttons)
for idx, button in enumerate(hotspot_buttons):
    print(f"Processing Hotspot {idx} out of {len_hotspot_buttons}")
    # button.location_once_scrolled_into_view
    try:
        button.click()
        for button_id_secondary in ["tab-code", "tab-risk", "tab-vulnerability", "tab-fix", "tab-activity"]:
            try:
                WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, button_id_secondary))).click()
                
                # Strip the sw-overflow-y-auto that hides longer sections behind a vertical scroll
                # text_container=WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, "//div[@data-component='hotspot-header']/..")))
                # elements = text_container.find_elements(By.CLASS_NAME, "sw-overflow-y-auto")
                elements = driver.find_elements(By.CLASS_NAME, "sw-overflow-y-auto")
                for element in elements:
                    driver.execute_script(f"arguments[0].classList.remove('sw-overflow-y-auto')", element)


                save_page(driver, os.path.join(os.path.join(OUTPUT_PATH, 'hotspots'),str(idx+1)), button_id_secondary.replace('tab-', ''))
            except:
                pass
    except:
        pass


# Process ISSUES
driver.get(f"{SONAR_CUBE_BASE_URL}/project/issues?id={PROJECT_ID}&issueStatuses=OPEN%2CCONFIRMED")

# Click Show More button until we have loaded the full list
WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a.it__issue-message"))).click()
while True:
    try:
        show_more = WebDriverWait(driver, 3).until(EC.element_to_be_clickable((By.XPATH, "//button[@data-test='show-more']")))
        if not show_more:
            break

        else:
            show_more.click()
    except:
        break

# Now iterate through the issues
issues_section = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, "//nav[@data-testid='issues-nav-bar']")))
issue_buttons = issues_section.find_elements(By.TAG_NAME, "button")
len_issue_buttons = len(issue_buttons)
for idx, button in enumerate(issue_buttons):
    print(f"Processing Issue {idx} out of {len_issue_buttons}")
    try:
        # button.location_once_scrolled_into_view
        button.click()
        for button_id_secondary in ["tab-code", "tab-why", "tab-how_to_fix", "tab-activity", "tab-more_info"]:
            try:
                WebDriverWait(driver, 1).until(EC.presence_of_element_located((By.ID, button_id_secondary))).click()
                
                # Strip the sw-overflow-y-auto that hides longer sections behind a vertical scroll
                # text_container=WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, "//div[@data-component='screen-position-helper']")))
                # elements = text_container.find_elements(By.CLASS_NAME, "sw-overflow-y-auto")
                elements = driver.find_elements(By.CLASS_NAME, "sw-overflow-y-auto")
                for element in elements:
                    driver.execute_script(f"arguments[0].classList.remove('sw-overflow-y-auto')", element)

                # time.sleep(30)
                save_page(driver, os.path.join(os.path.join(OUTPUT_PATH, 'issues'),str(idx+1)),  button_id_secondary.replace('tab-', ''))
            except:
                pass
    except:
        pass

time.sleep(10)
driver.quit()
