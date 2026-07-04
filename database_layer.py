import sqlite3

DB_NAME = "contracts.db"

def init_db():
    """Выполняет инициализацию базы данных SQLite с новым полем адреса."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS target_contracts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contract_number TEXT,
                contract_date TEXT,
                start_year INTEGER,
                specialty_code TEXT,
                specialty_name TEXT,
                university_name TEXT,
                last_name TEXT,
                first_name TEXT,
                patronymic TEXT,
                birth_date TEXT,
                passport_series TEXT,
                passport_number TEXT,
                phone TEXT,
                email TEXT,
                address_registration TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
    print("База данных SQLite успешно инициализирована.")

def save_contract_to_db(data_dict: dict):
    """Параметризированная запись сведений с учетом поля адреса регистрации."""
    query = '''
        INSERT INTO target_contracts (
            contract_number, contract_date, start_year, specialty_code, specialty_name,
            university_name, last_name, first_name, patronymic, birth_date,
            passport_series, passport_number, phone, email, address_registration
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    '''
    
    values = (
        data_dict.get("contract_number"),
        data_dict.get("contract_date"),
        data_dict.get("start_year"),
        data_dict.get("specialty_code"),
        data_dict.get("specialty_name"),
        data_dict.get("university_name"),
        data_dict.get("last_name"),
        data_dict.get("first_name"),
        data_dict.get("patronymic"),
        data_dict.get("birth_date"),
        data_dict.get("passport_series"),
        data_dict.get("passport_number"),
        data_dict.get("phone"),
        data_dict.get("email"),
        data_dict.get("address_registration")  # Новое поле успешно передается в БД
    )
    
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(query, values)
        conn.commit()
    print("Данные успешно сохранены в таблицу target_contracts.")
