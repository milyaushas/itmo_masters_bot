import requests
from bs4 import BeautifulSoup
import os
import pdfplumber
import json
from urllib.parse import urljoin

def download_pdf_from_page(url, save_path):
    print(f"Загружаем страницу: {url}")
    response = requests.get(url)
    response.encoding = 'utf-8'
    soup = BeautifulSoup(response.text, 'html.parser')

    pdf_link = None
    for a in soup.find_all('a', href=True):
        href = a['href']
        if 'pdf' in href.lower():
            pdf_link = urljoin(url, href)
            break

    if not pdf_link:
        raise Exception("PDF ссылка не найдена на странице")

    print(f"Скачиваем PDF: {pdf_link}")
    pdf_response = requests.get(pdf_link)
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    with open(save_path, 'wb') as f:
        f.write(pdf_response.content)
    print(f"PDF сохранён: {save_path}")

def extract_text_from_pdf(pdf_path):
    print(f"Извлечение текста из {pdf_path} ...")
    texts = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            page_text = page.extract_text()
            if page_text:
                texts.append(page_text)
    full_text = '\n'.join(texts)
    print(f"Извлечено {len(texts)} страниц текста")
    return full_text

def parse_pdf_text_to_corpus(text):
    # Очень простой разбор — можно улучшить под конкретный формат PDF.
    # Здесь просто разбиваем по строкам и формируем текстовые блоки
    corpus = []
    lines = text.split('\n')
    for line in lines:
        line = line.strip()
        if len(line) == 0:
            continue
        # Игнорируем служебные строки, если надо, можно добавить фильтры
        corpus.append({
            "text": line,
            "metadata": {}
        })
    print(f"Сформировано {len(corpus)} текстовых блоков")
    return corpus

def main():
    for program in ['ai', 'ai_product']:
        url = f'https://abit.itmo.ru/program/master/{program}'
        pdf_path = f'data/{program}_study_plan.pdf'
        json_path = f'data/{program}_plan.json'

        download_pdf_from_page(url, pdf_path)

        text = extract_text_from_pdf(pdf_path)

        corpus = parse_pdf_text_to_corpus(text)

        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(corpus, f, ensure_ascii=False, indent=2)
        print(f"Корпус для программы {program} сохранён в {json_path}")

if __name__ == '__main__':
    main()