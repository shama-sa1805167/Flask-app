import requests
from bs4 import BeautifulSoup
import json

def scrape_page(url, docno_start):
    response = requests.get(url)

    if response.status_code != 200:
        print(f"Failed to fetch {url}")
        return [], docno_start

    soup = BeautifulSoup(response.text, 'html.parser')
    data = []
    docno = docno_start 

    # Try finding <h2> elements first
    questions = soup.find_all('h2')
    print(f"Found {len(questions)} questions on {url}")

    if questions:
        for question in questions:
            main_question = question.get_text(strip=True)
            answer_detailed = ""

            # Find all <p> elements after the question until the next <h2> tag
            next_element = question.find_next_sibling()
            while next_element and next_element.name != "h2":
                if next_element.name == "p":
                    answer_detailed += next_element.get_text() + "\n"
                next_element = next_element.find_next_sibling()

            # Clean answer
            answer_detailed = answer_detailed.strip()

            data.append({
                "docno": docno,
                "main question": main_question,
                "similar question": "",
                "question": "",
                "answer detailed": answer_detailed,
                "answer summary": "",
                "final answer": "",
                "URL": url
            })
            docno += 1
    else:
        # If no <h2> found, use <h1> as the question
        main_question = soup.find('h1', class_='the_title mb-3')
        main_question = main_question.get_text(strip=True) if main_question else 'No title found'
        print(f"No <h2> questions found. Using title: {main_question}")

        answer_detailed = ""

        # Find the article body <div>
        article_body = soup.find('div', {'class': 'articleBody pt-2'})
        if article_body:
            paragraphs = article_body.find_all('p')
            print(f"Found {len(paragraphs)} <p> tags in article body.")
            for paragraph in paragraphs:
                answer_detailed += paragraph.get_text() + "\n"

        # If still no answer, provide a fallback
        if not answer_detailed.strip():
            answer_detailed = "No answer found in the article body."

        answer_detailed = answer_detailed.strip()

        data.append({
            "docno": docno,
            "main question": main_question,
            "similar question": "",
            "question": "",
            "answer detailed": answer_detailed,
            "answer summary": "",
            "final answer": "",
            "URL": url
        })
        docno += 1

    return data, docno

# links
urls = [
    "https://fiqh.islamonline.net/هل-التشريع-محصور-في-الحدود؟/",
    "https://fiqh.islamonline.net/الديمقراطية-في-ميزان-الإسلام/",
    "https://fiqh.islamonline.net/شبهات-حول-البنوك-الإسلامية/",
    "https://fiqh.islamonline.net/هل-بين-الإسلام-والعلمانية-نسب/",
    "https://fiqh.islamonline.net/موقف-الإسلام-من-الحرية-الفكرية-والد/",
    "https://fiqh.islamonline.net/لا-حلول-ولا-اتحاد-في-الإسلام/",
    "https://fiqh.islamonline.net/نقصان-عقل-المرأة-ودينها-شبهة-ورد/",
    "https://fiqh.islamonline.net/شبهة-نقصان-عقل-ودين-النساء/",
    "https://fiqh.islamonline.net/معرفة-الله-وأثرها-على-المدنية-والحضار/",
    "https://fiqh.islamonline.net/الإسلام-دين-عالمي/",
    "https://fiqh.islamonline.net/الرد-على-شبهة-حديث-غمس-الذباب-في-الإناء/",
    "https://fiqh.islamonline.net/المسكرات-الحديثة-وموقف-الشرع-منها/",
    "https://fiqh.islamonline.net/حكمة-وفاة-أبناء-الرسول-قبله/",
    "https://fiqh.islamonline.net/هل-بعث-الرسول-ـ-عليه-السلام-ـ-بالسيف-؟/",
    "https://fiqh.islamonline.net/ادعاء-شهوانية-الرسول-في-النساء/",
    "https://fiqh.islamonline.net/الرد-على-من-طعن-في-رواية-أبي-هريرة-رضي-ا/",
    "https://fiqh.islamonline.net/عمر-بن-الخطاب-وفرية-تعطيل-النصوص/",
    "https://fiqh.islamonline.net/الشبهات-حكمها-ومراتبها/",
    "https://fiqh.islamonline.net/الإمام-رشيد-رضا-وحديث-سحر-النبي/",
    "https://fiqh.islamonline.net/قرار-مجمع-الفقه-الإسلامي-في-الحداثة/",
    "https://fiqh.islamonline.net/الرد-على-شبهة-ميراث-المرأة/",
    "https://fiqh.islamonline.net/هل-نشرب-من-ماء-زمزم-إذا-كان-ملوثا-؟/",
    "https://fiqh.islamonline.net/شبهه-حول-خلق-الإنسان-بداية-من-النطفة/",
    "https://fiqh.islamonline.net/هل-تقبيل-الحجر-الأسود-شرك/",
    "https://fiqh.islamonline.net/المطر-الصناعي-ومفاتح-الغيب/",
    "https://fiqh.islamonline.net/سؤال-موسى-أن-يجعل-الله-له-وزيرا-من-أهله/",
    "https://fiqh.islamonline.net/شبهة-حول-تحريف-القرآن/",
    "https://fiqh.islamonline.net/موقف-الإسلام-من-نظرية-التطور/",
    "https://fiqh.islamonline.net/هل-تكفي-لا-إله-إلا-الله-وحدها/",
    "https://fiqh.islamonline.net/ناقصات-عقل-ودين-2/",
    "https://fiqh.islamonline.net/موقف-الإسلام-من-العلم-حقائق-وأباطيل/",
    "https://fiqh.islamonline.net/الصحابة-والكتاب-الذي-هم-به-النبي-في-مرض/",
    "https://fiqh.islamonline.net/غلمان-الجنة-للخدمة-لا-للشهوة/",
    "https://fiqh.islamonline.net/موقف-الإسلام-من-العصبية-والتعصب/",
    "https://fiqh.islamonline.net/شبهة-إيحاء-الشيطان-للنبي-ـ-صلى-الله-علي/",
    "https://fiqh.islamonline.net/دعوى-إعتراف-القرآن-بذنب-النبي/",
    "https://fiqh.islamonline.net/حديث-غمس-الذباب-في-الإناء-بين-العلم-وال/",
    "https://fiqh.islamonline.net/شك-الرسول-في-الوحي-بين-الظاهر-والتأويل/",
    "https://fiqh.islamonline.net/هل-حرّف-الحجَّاج-القرآن-الكريم/",
    "https://fiqh.islamonline.net/النهوض-الحضاري-للأمة-الإسلامية/",
    "https://fiqh.islamonline.net/الجبر-والاختيار/",
    "https://fiqh.islamonline.net/شبهة-شهوانية-الرسول-وتعدد-زوجاته/",
    "https://fiqh.islamonline.net/زواج-الرسول-من-عائشة-في-سن-مبكرة/",
    "https://fiqh.islamonline.net/النسخ-الأصلية-للقرآن-الكريم/",
    "https://fiqh.islamonline.net/للذكر-مثل-حظ-الأنثيين-الرد-على-الشبهات/",
    "https://fiqh.islamonline.net/عقاب-الناس-بانزالهم-الى-الأرض/",
    "https://fiqh.islamonline.net/حكم-اتخاذ-الإماء-في-الوقت-الحالي/",
    "https://fiqh.islamonline.net/الإسلام-والتحضروالتخلف/",
    "https://fiqh.islamonline.net/شبهة-انتشار-الإسلام-بحد-السيف/",
    "https://fiqh.islamonline.net/هل-المرأة-مظلومة-في-الميراث؟/",
    "https://fiqh.islamonline.net/صلاحية-الشريعة-لكل-زمان-ومكان/",
    "https://fiqh.islamonline.net/الرد-على-شبهة-شهادة-المرأة/",
    "https://fiqh.islamonline.net/دارون-و-خلق-الإنسان/",
    "https://fiqh.islamonline.net/حديث-الذبابة/",
    "https://fiqh.islamonline.net/صحة-كلام-موسى-للنبي-يوم-المعراج/",
    "https://fiqh.islamonline.net/الشمس-والأرض-ودورانهما/",
    "https://fiqh.islamonline.net/الرد-على-شبهة-عبس-وتولى/",
    "https://fiqh.islamonline.net/خصائص-الإسلام-الذي-ندعو-إليه/",
    "https://fiqh.islamonline.net/تعدد-زوجات-النبي-الحكمة-ورد-الشبهات/",
    "https://fiqh.islamonline.net/العدالة-الإلهية-والتفاضل-في-الأرزاق/"
]

all_data = []
docno_start = 1

for url in urls:
    page_data, docno_start = scrape_page(url, docno_start)
    all_data.extend(page_data)

# Save to JSON
output_path = r'E:/bacil/project25/scarp/islamOnline/scrapedd_data.json'
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(all_data, f, ensure_ascii=False, indent=4)

print("Scraping completed and data saved.")
