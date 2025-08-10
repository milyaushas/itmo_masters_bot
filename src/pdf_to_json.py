import os
import json
import pdfplumber
import re

# Папка с PDF-файлами
PDF_DIR = "data/pdfs"
# Путь к JSON, куда сохраним учебные планы
JSON_PATH = "data/study_plans.json"

# Локальные имена файлов и читаемые названия программ
PDF_FILES = {
    "ai": {
        "name": "Искусственный интеллект",
        "file": "ai_study_plan.pdf"
    },
    "ai_product": {
        "name": "AI Product",
        "file": "ai_product_study_plan.pdf"
    }
}



def clean_text(text: str) -> str:
    """Делает текст более человекочитаемым."""
    # Убираем лишние пробелы по краям и двойные пробелы
    text = re.sub(r"[ \t]+", " ", text)
    # Убираем более двух пустых строк подряд
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def pdf_to_readable_text(path: str) -> str:
    """Извлекает текст и таблицы из PDF, делая их читаемыми."""
    print(f"Чтение {path}")
    parts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                # Склеиваем переносы строк внутри предложений
                text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)
                parts.append(clean_text(text))
            else:
                tables = page.extract_tables()
                for table in tables:
                    table_str = "\n".join(
                        " | ".join(cell.strip() if cell else "" for cell in row)
                        for row in table
                    )
                    parts.append(clean_text(table_str))
    return "\n\n".join(parts)

def main():
    os.makedirs(os.path.dirname(JSON_PATH), exist_ok=True)
    study_plans = {}
    for key, info in PDF_FILES.items():
        file_path = os.path.join(PDF_DIR, info["file"])
        if not os.path.exists(file_path):
            print(f"Файл {file_path} не найден, пропускаем.")
            continue
        study_plans[key] = {
            "name": info["name"],
            "content": pdf_to_readable_text(file_path)
        }
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(study_plans, f, ensure_ascii=False, indent=2)
    print(f"Сохранено в {JSON_PATH}")

if __name__ == "__main__":
    main()