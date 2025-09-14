import requests
from bs4 import BeautifulSoup
import time
import pandas as pd
import os
import csv

# Base URL and output file path
base_url = "https://bayenat.net"
output_file = r"E:/bacil/project25/scarp/bayenat/data_baynet.csv"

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
            return None, None, None, None, None, None, None, None

        soup = BeautifulSoup(response.text, 'html.parser')

        # Extract the main question from the <h1> tag
        main_question_section = soup.find('h1', class_='page-title')
        main_question = main_question_section.get_text(strip=True) if main_question_section else "No main question found"

        # Extract the question from the card section
        question_section = soup.find('div', class_='card question-card shadow-sm')
        question = question_section.find('p').get_text(strip=True) if question_section and question_section.find('p') else "No question found"

        # Extract similar question
        similar_question_section = soup.find('div', class_='card question-card second shadow-sm')
        similar_question = similar_question_section.find('p').get_text(strip=True) if similar_question_section and similar_question_section.find('p') else "No similar question found"

        # Extract detailed answer
        answer_section = soup.find('div', class_='item-main-description card')
        if answer_section:
            detailed_answer_div = answer_section.find('div', class_='article-typo islamic-typography')
            if detailed_answer_div:
                paragraphs = detailed_answer_div.find_all('p')
                detailed_answer = " ".join([p.get_text(strip=True) for p in paragraphs])
            else:
                detailed_answer = "No detailed answer found"
        else:
            detailed_answer = "No answer section found"

        # Extract summarized answer
        answer_summary = "No summary section found"
        answer_sections = soup.find_all('div', class_='item-main-description card')
        for section in answer_sections:
            summary_header = section.find('h3', class_='desc-heading')
            if summary_header and 'مختصر الجواب' in summary_header.get_text(strip=True):
                summary_div = summary_header.find_next('div', class_='article-typo islamic-typography')
                if summary_div:
                    paragraphs = [p.get_text(strip=True) for p in summary_div.find_all('p')]
                    answer_summary = " ".join(paragraphs) if paragraphs else "No paragraphs found after 'مختصر الجواب'"
                break

        # Extract final answer
        final_answer = "No final answer found"
        for section in answer_sections:
            final_header = section.find('h3', class_='desc-heading')
            if final_header and 'خاتمة الجواب' in final_header.get_text(strip=True):
                final_div = final_header.find_next('div', class_='article-typo islamic-typography')
                if final_div:
                    paragraphs = final_div.find_all('p')[1:]
                    final_answer = " ".join([p.get_text(strip=True) for p in paragraphs]) if paragraphs else "No content after 'خاتمة الجواب'"
                break

        # Handle new lines for CSV
        main_question = main_question.replace("\n", " ").replace("\r", " ")
        question = question.replace("\n", " ").replace("\r", " ")
        similar_question = similar_question.replace("\n", " ").replace("\r", " ")
        detailed_answer = detailed_answer.replace("\n", " ").replace("\r", " ")
        answer_summary = answer_summary.replace("\n", " ").replace("\r", " ")
        final_answer = final_answer.replace("\n", " ").replace("\r", " ")

        # Find next page
        next_button = soup.find('a', class_='btn btn-dark')
        next_page_url = next_button['href'] if next_button and 'href' in next_button.attrs else None

        if next_page_url and not next_page_url.startswith('http'):
            next_page_url = base_url + next_page_url

        return main_question, similar_question, question, detailed_answer, answer_summary, final_answer, url, next_page_url

    except Exception as e:
        print(f"Error extracting data from {url}: {e}")
        return None, None, None, None, None, None, None, None


if os.path.exists(output_file):
    try:
        existing_df = pd.read_csv(output_file, on_bad_lines='skip')
        last_docno = existing_df['docno'].max() if 'docno' in existing_df.columns else 0
    except pd.errors.EmptyDataError:
        last_docno = 0
else:
    last_docno = 0

data = []

# Loop through URLs
for start_url in start_urls:
    current_url = start_url
    while current_url:
        print(f"Scraping page: {current_url}")
        main_q, sim_q, q, ans_detailed, ans_summary, final_ans, url, next_url = extract_qa(current_url)

        if not main_q or not ans_detailed:
            print(f"Skipping page due to missing data: {current_url}")
            current_url = next_url
            continue

        last_docno += 1
        data.append({
            "docno": last_docno,
            "main question": main_q,
            "similar question": sim_q,
            "question": q,
            "answer detailed": ans_detailed,
            "answer summary": ans_summary,
            "final answer": final_ans,
            "URL": url
        })

        if next_url:
            current_url = next_url
            time.sleep(2)
        else:
            print(f"Finished scraping section: {start_url}")
            break

# Save to CSV
if data:
    df = pd.DataFrame(data, columns=['docno', 'main question', 'similar question', 'question', 'answer detailed', 'answer summary', 'final answer', 'URL'])
    write_mode = 'a' if os.path.exists(output_file) else 'w'
    df.to_csv(output_file, mode=write_mode, header=not os.path.exists(output_file), index=False, encoding='utf-8', quoting=csv.QUOTE_NONNUMERIC)
    print(f"Data saved to {output_file}")
else:
    print("No data scraped")
