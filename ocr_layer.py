import fitz  # PyMuPDF
import easyocr
import os

print("Инициализация компонента EasyOCR с использованием аппаратного ускорения CUDA.")
# Конфигурация распознавания для русского и английского языков с активацией GPU
ocr_engine = easyocr.Reader(['ru', 'en'], gpu=True)
print("Инициализация EasyOCR завершена успешно.")

def extract_text_from_pdf_digital(pdf_path: str) -> str:
    """
    Выполняет чтение текстового слоя электронного документа PDF без использования OCR.
    """
    text = ""
    with fitz.open(pdf_path) as doc:
        for page in doc:
            text += page.get_text() + "\n"
    return text.strip()

def extract_text_from_scanned_pdf(pdf_path: str) -> str:
    """
    Выполняет постраничный рендеринг графического PDF-документа 
    и последующее оптическое распознавание символов через EasyOCR.
    """
    print("Обнаружен графический PDF-документ. Запуск процесса оптического распознавания.")
    text_lines = []
    
    with fitz.open(pdf_path) as doc:
        for page_num, page in enumerate(doc):
            print(f"Обработка страницы {page_num + 1} из {len(doc)}.")
            
            # Рендеринг страницы в растровое изображение с разрешением 200 DPI для повышения точности OCR
            pix = page.get_pixmap(dpi=200)
            img_data = pix.tobytes("png")
            
            # Извлечение текстовых строк без возврата координат ограничивающих рамок
            result = ocr_engine.readtext(img_data, detail=0)
            
            if result:
                text_lines.extend(result)
                    
    return " ".join(text_lines)

def extract_text_from_image(image_path: str) -> str:
    """
    Выполняет оптическое распознавание символов напрямую из графического файла (JPG, PNG).
    """
    print("Файл идентифицирован как растровое изображение. Запуск EasyOCR.")
    result = ocr_engine.readtext(image_path, detail=0)
    return " ".join(result) if result else ""

def get_document_text(file_path: str) -> str:
    """
    Выполняет функции диспетчеризации входных файлов.
    Определяет тип документа и вызывает соответствующий метод извлечения текста.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Файл не обнаружен по указанному пути: {file_path}")
        
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == '.pdf':
        # Первичная попытка извлечения программного текстового слоя
        text = extract_text_from_pdf_digital(file_path)
        
        # Переключение на OCR-движок при объеме текстового слоя менее 100 символов
        if len(text) < 100:
            return extract_text_from_scanned_pdf(file_path)
        else:
            print("Текстовый слой успешно извлечен напрямую из структуры электронного PDF.")
            return text
            
    elif ext in ['.jpg', '.jpeg', '.png']:
        return extract_text_from_image(file_path)
    else:
        raise ValueError(f"Неподдерживаемый формат файла: {ext}")
