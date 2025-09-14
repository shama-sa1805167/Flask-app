import requests
from bs4 import BeautifulSoup
import time
import pandas as pd
import os
import json

# Base URL and output file path
base_url = "https://bayenat.net"
output_file = r"E:/bacil/project25/scarp/bayenat/data_baynett.json"

# List of URLs
start_urls = [
    "https://bayenat.net/ar/category/143/999",
    "https://bayenat.net/ar/category/144/53",
    "https://bayenat.net/ar/category/145/50",
    "https://bayenat.net/ar/category/146/166",
    "https://bayenat.net/ar/category/147/21",
    "https://bayenat.net/ar/category/149/55",
    "https://bayenat.net/ar/category/150/74",
    "https://bayenat.net/ar/category/151/984",
    "https://bayenat.net/ar/category/152/40",
    "https://bayenat.net/ar/category/153/152",
    "https://bayenat.net/ar/category/154/60",
    "https://bayenat.net/ar/category/164/58",
    "https://bayenat.net/ar/category/167/107"
]

# Function to extract main question, similar question, answer details, summary, and final answer
def extract_qa(url):
    try:
        response = requests.get(url)
        if response.status_code != 200:
            print(f"Failed to retrieve {url}")
            return [""] * 8

        soup = BeautifulSoup(response.text, 'html.parser')

        # Extract the main question from the <h1> tag
        main_question_section = soup.find('h1', class_='page-title')
        main_question = main_question_section.get_text(strip=True) if main_question_section else ""

        # Extract the question from the card section
        question_section = soup.find('div', class_='card question-card shadow-sm')
        question = question_section.find('p').get_text(strip=True) if question_section and question_section.find('p') else ""

        # Extract similar question
        similar_question_section = soup.find('div', class_='card question-card second shadow-sm')
        similar_question = similar_question_section.find('p').get_text(strip=True) if similar_question_section and similar_question_section.find('p') else ""

        # Extract detailed answer
        answer_section = soup.find('div', class_='item-main-description card')
        if answer_section:
            detailed_answer_div = answer_section.find('div', class_='article-typo islamic-typography')
            if detailed_answer_div:
                paragraphs = detailed_answer_div.find_all('p')
                detailed_answer = "\n".join([p.get_text(strip=True) for p in paragraphs])
            else:
                detailed_answer = ""
        else:
            detailed_answer = ""

        # Extract summarized answer
        answer_summary = ""
        answer_sections = soup.find_all('div', class_='item-main-description card')
        for section in answer_sections:
            summary_header = section.find('h3', class_='desc-heading')
            if summary_header and 'مختصر الجواب' in summary_header.get_text(strip=True):
                summary_div = summary_header.find_next('div', class_='article-typo islamic-typography')
                if summary_div:
                    paragraphs = [p.get_text(strip=True) for p in summary_div.find_all('p')]
                    answer_summary = "\n".join(paragraphs) if paragraphs else ""
                break

        # Extract final answer
        final_answer = ""
        for section in answer_sections:
            final_header = section.find('h3', class_='desc-heading')
            if final_header and 'خاتمة الجواب' in final_header.get_text(strip=True):
                final_div = final_header.find_next('div', class_='article-typo islamic-typography')
                if final_div:
                    paragraphs = final_div.find_all('p')[1:]
                    final_answer = "\n".join([p.get_text(strip=True) for p in paragraphs]) if paragraphs else ""
                break

        # Find next page
        next_button = soup.find('a', class_='btn btn-dark')
        next_page_url = next_button['href'] if next_button and 'href' in next_button.attrs else None

        if next_page_url and not next_page_url.startswith('http'):
            next_page_url = base_url + next_page_url

        return [main_question, similar_question, question, detailed_answer, answer_summary, final_answer, url, next_page_url]

    except Exception as e:
        print(f"Error extracting data from {url}: {e}")
        return [""] * 8


if os.path.exists(output_file):
    try:
        with open(output_file, 'r', encoding='utf-8') as f:
            existing_data = json.load(f)
            last_docno = existing_data[-1]["docno"] if existing_data else 0
    except (json.JSONDecodeError, FileNotFoundError):
        last_docno = 0
else:
    last_docno = 0

data = []

# Loop through URLs
for start_url in start_urls:
    current_url = start_url
    while current_url:
        print(f"Scraping page: {current_url}")
        extracted_data = extract_qa(current_url)
        if not extracted_data[0] or not extracted_data[3]:
            print(f"Skipping page due to missing data: {current_url}")
            current_url = extracted_data[-1]
            continue

        last_docno += 1
        data.append({
            "docno": last_docno,
            "main question": extracted_data[0],
            "similar question": extracted_data[1],
            "question": extracted_data[2],
            "answer detailed": extracted_data[3],
            "answer summary": extracted_data[4],
            "final answer": extracted_data[5],
            "URL": extracted_data[6]
        })

        if extracted_data[-1]:
            current_url = extracted_data[-1]
            time.sleep(2)
        else:
            print(f"Finished scraping section: {start_url}")
            break

# Save to JSON
if data:
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print(f"Data saved to {output_file}")
else:
    print("No data scraped")
