import requests
from bs4 import BeautifulSoup
#caterory extraction
url = 'https://fiqh.islamonline.net/category/%D8%A7%D9%84%D8%B9%D9%84%D9%85-%D9%88%D8%A7%D9%84%D8%AF%D9%91%D8%B9%D9%88%D8%A9/%D8%B4%D8%A8%D9%87%D8%A7%D8%AA-%D8%AD%D9%88%D9%84-%D8%A7%D9%84%D8%A5%D8%B3%D9%84%D8%A7%D9%85/'

response = requests.get(url)
soup = BeautifulSoup(response.text, 'html.parser')

categories = soup.find_all('div', class_='col-lg-6 col-md-6 col-12 section-post-no-img-2 py-5')

links = []

for category in categories:
    link = category.find('a', class_='post-link')
    if link:
        links.append(link.get('href'))


with open('E:/bacil/project25/scarp/islamOnline/extracted_links.txt', 'w', encoding='utf-8') as file:
    for link in links:
        file.write(link + '\n')

print("saved to extracted_links.txt")
