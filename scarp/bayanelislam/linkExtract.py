import json
import time
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By

# Configure Firefox options
firefox_options = Options()
firefox_options.add_argument("--headless")  # Run in headless mode

# Set up WebDriver service
service = Service()
driver = webdriver.Firefox(service=service, options=firefox_options)

# Open the website
try:
    driver.get("https://bayanelislam.net/")
except Exception as e:
    print(f"Error loading page: {e}")
    driver.quit()
    exit()

driver.implicitly_wait(15)  # Wait for elements to load

# Remove iframe ad if it exists
try:
    iframe = driver.find_element(By.NAME, "_iframe-googlebox")
    driver.execute_script("arguments[0].remove();", iframe)  # Remove the iframe
    print("Removed ad iframe.")
    time.sleep(2)  # Allow page to refresh
except Exception:
    print("No ad iframe found, continuing...")

# Sections to extract: first, second, third, and fourth
all_categories = []

# --- First Section ---
try:
    print("Extracting from the first section...")

    section_1 = driver.find_element(By.ID, "ContentPlaceHolder1_TabContainer1_TabPanel27")
    category_links_1 = section_1.find_elements(By.CSS_SELECTOR, 'a[href*="SuspicionList.aspx?id="]')
    
    all_categories.extend(
        [{"text": c.text.strip(), "url": c.get_attribute("href")} for c in category_links_1 if c.text.strip() and c.text.strip() != "شـاهد واقرأ المزيد ..."]
    )
except Exception as e:
    print(f"Error extracting from the first section: {e}")

# --- Second Section ---
try:
    print("Extracting from the second section...")

    section_2 = driver.find_element(By.ID, "ContentPlaceHolder1_TabContainer2_body")
    buttons_2 = section_2.find_elements(By.CLASS_NAME, "ajax__tab_panel")
    
    for button in buttons_2:
        if button.value_of_css_property("display") != "none":  # Check if the panel is visible
            category_links_2 = button.find_elements(By.CSS_SELECTOR, 'a[href*="SuspicionList.aspx?id="]')
            all_categories.extend(
                [{"text": c.text.strip(), "url": c.get_attribute("href")} for c in category_links_2 if c.text.strip() and c.text.strip() != "شـاهد واقرأ المزيد ..."]
            )
except Exception as e:
    print(f"Error extracting from the second section: {e}")

# --- Third Section ---
try:
    print("Extracting from the third section...")

    # Click on the tab to show categories
    header_3 = driver.find_element(By.ID, "ContentPlaceHolder1_TabContainer3_TabPanel21_Label24")
    driver.execute_script("arguments[0].scrollIntoView();", header_3)
    header_3.click()
    time.sleep(2)  # Wait for categories to appear

    section_3 = driver.find_element(By.ID, "ContentPlaceHolder1_TabContainer3_TabPanel21")
    category_links_3 = section_3.find_elements(By.CSS_SELECTOR, 'a[href*="SuspicionList.aspx?id="]')
    
    all_categories.extend(
        [{"text": c.text.strip(), "url": c.get_attribute("href")} for c in category_links_3 if c.text.strip() and c.text.strip() != "شـاهد واقرأ المزيد ..."]
    )
except Exception as e:
    print(f"Error extracting from the third section: {e}")

# --- Manually Provided Links for Section 4 ---
print("Manually adding links for Section 4...")

manual_links = [
    {"text": "Link 1", "url": "https://bayanelislam.net/SuspicionList.aspx?id=88&show=1"},
    {"text": "Link 2", "url": "https://bayanelislam.net/SuspicionList.aspx?id=83&show=1"},
    {"text": "Link 3", "url": "https://bayanelislam.net/SuspicionList.aspx?id=82&show=1"},
    {"text": "Link 4", "url": "https://bayanelislam.net/SuspicionList.aspx?id=79&show=1"},
    {"text": "Link 5", "url": "https://bayanelislam.net/SuspicionList.aspx?id=78&show=1"}
]

# Add manual links to the list
all_categories.extend(manual_links)

# Save the extracted data into the JSON file
try:
    # Load existing data from the JSON file
    try:
        with open("E:/bacil/project25/scarp/bayanelislam/question_links.json", "r", encoding="utf-8") as file:
            existing_data = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        existing_data = []

    # Append the new data
    existing_data.extend(all_categories)

    # Save updated data to the JSON file
    with open("E:/bacil/project25/scarp/bayanelislam/question_links.json", "w", encoding="utf-8") as file:
        json.dump(existing_data, file, ensure_ascii=False, indent=4)

    print(f"Extracted {len(all_categories)} new links. Total: {len(existing_data)} links saved.")

except Exception as e:
    print(f"Error saving data to JSON file: {e}")

# Close the browser
driver.quit()
