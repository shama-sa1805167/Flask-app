import json
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
import time
import re  # For regex matching

# Configure headless Firefox browser
options = Options()
options.add_argument("--headless")
service = Service()
driver = webdriver.Firefox(service=service, options=options)

# Load section links from question_links.json
with open("E:/bacil/project25/scarp/bayanelislam/question_links.json", "r", encoding="utf-8") as f:
    section_links = json.load(f)

# To store all valid question links
all_question_links = []

# Define a function to check if the URL matches the expected format
def is_valid_question_url(url):
    # Check if the URL matches the expected pattern for question links
    print(f"Checking URL: {url}")  # Debug log to inspect the URL
    return bool(re.match(r"^https://bayanelislam\.net/Suspicion\.aspx\?id=\d{2}-\d{2}-\d{4}", url))

# Loop through each section link
for i, section in enumerate(section_links, start=1):
    section_url = section["url"]
    section_name = section["text"]
    print(f"🔍 Processing section {i}/{len(section_links)}: {section_name}")

    try:
        driver.get(section_url)
        time.sleep(3)

        # Find all links under the column "عنوان الشبهة"
        question_elements = driver.find_elements(By.XPATH, "//table//th[contains(text(),'عنوان الشبهة')]/ancestor::table//a")

        print(f"✅ Found {len(question_elements)} questions in this section.")

        for el in question_elements:
            question_text = el.text.strip()
            question_href = el.get_attribute("href")

            # Log the extracted href to check if they are correct
            print(f"Extracted question URL: {question_href}")  # Debug log to inspect the href

            # Only add the question link if it's a valid URL (matches the new pattern)
            if question_href and is_valid_question_url(question_href):
                print(f"📌 Adding valid question: {question_text} ({question_href})")  # Debug log
                all_question_links.append({
                    "section": section_name,
                    "text": question_text,
                    "url": question_href
                })

        print(f"✅ Found and added {len(all_question_links)} valid questions in total so far.\n")
    
    except Exception as e:
        print(f"❌ Failed to process {section_name}: {e}")

# Save to Questions.json
with open("E:/bacil/project25/scarp/bayanelislam/Questions.json", "w", encoding="utf-8") as f:
    json.dump(all_question_links, f, ensure_ascii=False, indent=4)

print(f"✅ Done! Total valid questions extracted: {len(all_question_links)}")

driver.quit()
