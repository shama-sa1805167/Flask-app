import requests
from bs4 import BeautifulSoup
import json

def extract_questions_and_answers(url, docno):
    # Request to the main page
    response = requests.get(url)
    response.raise_for_status()
  
    soup = BeautifulSoup(response.text, 'html.parser')
    
    qa_data = []
    for a_tag in soup.find_all('a', href=True):
        text = a_tag.get_text(strip=True)
        if "شبهة" in text:  
            # Remove the unwanted phrases if they exist
            main_question = text.replace("تابع قراءة“ ", "").replace(":", "").replace("”","").replace("“تابع قراءة”","").replace("تابع قراءة","").strip()
            
            more_link = a_tag.find_next('a', class_='more-link')  
            if more_link:
                answer_url = more_link['href']
                answer_detailed = extract_answer(answer_url) 
                qa_data.append({
                    "docno": docno,
                    "main question": main_question,
                    "similar question": "",
                    "question": "",
                    "answer detailed": answer_detailed,
                    "answer summary": "",
                    "final answer": "",
                    "URL": answer_url
                })
                docno += 1
    
    return qa_data, docno

def extract_answer(answer_url):
    response = requests.get(answer_url)
    response.raise_for_status()
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    answer_div = soup.find('div', class_='entry-content')  
    return answer_div.get_text(strip=True) if answer_div else "Answer not found"

# Loop through pages
base_url = "https://hosenalislam.com/page/{}/?s=+%D8%A7%D9%84%D8%B4%D8%A8%D9%87%D8%A7%D8%AA"
docno = 1
all_qa_data = []

for page in range(1, 21):
    url = base_url.format(page)
    qa_data, docno = extract_questions_and_answers(url, docno)
    all_qa_data.extend(qa_data)
    
    print(f"Done extracting page {page}")

# Save data as JSON file
with open("E:/bacil/project25/scarp/hosenalislam/qa_data.json", "a", encoding="utf-8") as f:
    json.dump(all_qa_data, f, ensure_ascii=False, indent=4)

print("File saved as qa_dataa.json")
print(f"Total number of questions extracted: {len(all_qa_data)}")
