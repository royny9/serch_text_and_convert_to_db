import time
import json
import re
from pathlib import Path
import shutil
from ocr_layer import get_document_text
from parser_layer import parse_contract_text
from database_layer import init_db, save_contract_to_db

# Конфигурация директорий для пакетной обработки
INPUT_DIR = Path("input_documents")
PROCESSED_DIR = Path("processed_documents")

def clean_and_format_phone(contacts_str: str) -> str:
    """
    Выполняет синтаксический анализ и стандартизацию номера мобильного телефона.
    Приводит строку к единому формату +7 (ХХХ) ХХХ-ХХ-ХХ.
    """
    if not contacts_str:
        return None
    
    digits = re.sub(r'\D', '', contacts_str)
    match = re.search(r'(9[0-9]+)', digits)
    if match:
        num = match.group(0)
        if len(num) == 10:
            return f"+7 ({num[:3]}) {num[3:6]}-{num[6:8]}-{num[8:10]}"
        elif len(num) == 9:
            return f"+7 ({num[:3]}) {num[3:6]}-{num[6:8]}-{num[8:]}?"
            
    if digits:
        clean_digits = digits[1:] if digits in ['7', '8'] and len(digits) > 10 else digits
        return f"+7 {clean_digits}"
        
    return None

def extract_passport_data(passport_raw: str) -> tuple:
    """
    Выделяет серию (4 цифры) и номер (6 цифр) паспорта РФ.
    Игнорирует коды подразделений и сопутствующие даты.
    """
    if not passport_raw:
        return None, None
        
    clean_str = re.sub(r'[^0-9\s]', ' ', passport_raw)
    match = re.search(r'(\b\d{4}\b)\s*(\b\d{6}\b)', clean_str)
    if match:
        return match.group(1), match.group(2)
        
    all_digits = re.sub(r'\D', '', passport_raw)
    if len(all_digits) >= 10:
        return all_digits[:4], all_digits[4:10]
        
    return None, None

def extract_email(contacts_str: str) -> str:
    """Извлекает адрес электронной почты на основе регулярного выражения."""
    if not contacts_str:
        return None
    match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', contacts_str)
    return match.group(0) if match else None

def extract_year_from_date(date_str: str) -> int:
    """Извлекает четырехзначный год из текстовой строки даты."""
    if not date_str:
        return None
    match = re.search(r'(20[2-3][0-9])', date_str)
    return int(match.group(1)) if match else None

def validate_and_filter_data(data: dict) -> dict:
    """
    Выполняет верификацию извлеченных сущностей на соответствие структурным маскам.
    Аномальные или ошибочные значения принудительно заменяются на None (null).
    """
    # Валидация серии паспорта РФ (строго 4 цифры)
    if data.get("passport_series"):
        if not re.match(r'^\d{4}$', str(data["passport_series"])):
            data["passport_series"] = None

    # Валидация номера паспорта РФ (строго 6 цифр)
    if data.get("passport_number"):
        if not re.match(r'^\d{6}$', str(data["passport_number"])):
            data["passport_number"] = None

    # Валидация кода специальности/направления подготовки (формат ХХ.ХХ.ХХ)
    if data.get("specialty_code"):
        clean_code = str(data["specialty_code"]).strip()
        if not re.match(r'^\d{2}\.\d{2}\.\d{2}$', clean_code):
            data["specialty_code"] = None
        else:
            data["specialty_code"] = clean_code

    # Валидация года начала обучения (число в диапазоне текущего десятилетия)
    if data.get("start_year"):
        try:
            year = int(data["start_year"])
            if not (2020 <= year <= 2035):
                data["start_year"] = None
        except (ValueError, TypeError):
            data["start_year"] = None

    # Валидация номера телефона (блокировка склеенных банковских реквизитов)
    if data.get("phone"):
        phone_str = str(data["phone"])
        digits_count = len(re.sub(r'\D', '', phone_str))
        # Фильтрация аномальной длины цифровой последовательности
        if digits_count > 11 or len(phone_str) > 22:
            data["phone"] = None

    # Валидация текстовых полей ФИО на присутствие недопустимых символов
    fio_fields = ["last_name", "first_name", "patronymic"]
    for field in fio_fields:
        if data.get(field):
            if re.search(r'[0-9\[\]\{\}\<\>\/\\_\+\=\*\&\^\%\$\#\@]', str(data[field])):
                data[field] = None

    return data

def process_single_file(file_path: Path):
    """
    Выполняет полный цикл обработки одного документа.
    Включает OCR-распознавание, извлечение сущностей, валидацию, фильтрацию аномалий и запись в БД.
    """
    print(f"Обработка файла: {file_path.name}")
    
    raw_text = get_document_text(str(file_path))
    if not raw_text or len(raw_text.strip()) == 0:
        raise ValueError("Не удалось извлечь текстовый слой или файл пуст.")
        
    print(f"Текстовый слой получен. Объем: {len(raw_text)} символов.")
    
    raw_json_string = parse_contract_text(raw_text)
    contract_data = json.loads(raw_json_string)
    
    # Первичная декомпозиция и нормализация данных
    contacts_raw = contract_data.pop("contacts_raw", None)
    contract_data["phone"] = clean_and_format_phone(contacts_raw)
    contract_data["email"] = extract_email(contacts_raw)
        
    if not contract_data.get("start_year") or contract_data["start_year"] == "null":
        contract_data["start_year"] = extract_year_from_date(contract_data.get("contract_date"))
        
    passport_raw = contract_data.pop("passport_raw", None)
    series, number = extract_passport_data(passport_raw)
    contract_data["passport_series"] = series
    contract_data["passport_number"] = number
    
    # Вторичная валидация и фильтрация деструктивных данных/аномалий распознавания
    verified_data = validate_and_filter_data(contract_data)
    
    # Запись верифицированных данных в базу данных
    save_contract_to_db(verified_data)
    print(f"Данные файла {file_path.name} успешно верифицированы и внесены в базу данных.")

def main():
    print("Запуск конвейера пакетной обработки документов.")
    
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    init_db()
    
    valid_extensions = {'.pdf', '.jpg', '.jpeg', '.png'}
    files_to_process = [
        file for file in INPUT_DIR.iterdir() 
        if file.is_file() and file.suffix.lower() in valid_extensions
    ]
    
    if not files_to_process:
        print(f"Директория '{INPUT_DIR}' не содержит файлов для обработки.")
        return
        
    print(f"Количество обнаруженных файлов: {len(files_to_process)}")
    
    success_count = 0
    error_count = 0
    start_time = time.time()
    
    for file_path in files_to_process:
        archive_path = PROCESSED_DIR / file_path.name
        
        try:
            print("-" * 50)
            process_single_file(file_path)
            shutil.move(str(file_path), str(archive_path))
            success_count += 1
            
        except Exception as e:
            print(f"Ошибка при обработке файла {file_path.name}: {e}")
            error_count += 1
            continue
            
    print("\n" + "="*50)
    print("ПАКЕТНАЯ ОБРАБОТКА ЗАВЕРШЕНА")
    print("="*50)
    print(f"Успешно обработано файлов: {success_count}")
    print(f"Пропущено с ошибками: {error_count}")
    print(f"Время выполнения: {time.time() - start_time:.2f} сек.")

if __name__ == "__main__":
    main()
