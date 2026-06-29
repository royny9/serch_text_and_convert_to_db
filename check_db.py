import sqlite3

DB_NAME = "contracts.db"

def check_database():
    print(f"🔍 Подключение к базе данных {DB_NAME}...")
    
    try:
        # Подключаемся к файлу БД
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        
        # Проверяем, существует ли таблица вообще
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='target_contracts';")
        if not cursor.fetchone():
            print("❌ Ошибка: Таблица 'target_contracts' еще не создана. Сначала запустите main.py!")
            conn.close()
            return
            
        # Запрашиваем все записи из таблицы
        cursor.execute("SELECT * FROM target_contracts")
        rows = cursor.fetchall()
        
        # Получаем названия колонок таблицы
        columns = [description[0] for description in cursor.description]
        
        if not rows:
            print("⚠️ База данных создана, но в таблице 'target_contracts' пока еще нет ни одной записи.")
            conn.close()
            return
            
        print(f"📊 Всего найдено договоров в базе: {len(rows)}\n")
        
        # Построчно выводим каждую запись из базы
        for index, row in enumerate(rows, start=1):
            print(f"=== ДОГОВОР № {index} (ID в базе: {row[0]}) ===")
            
            # Склеиваем название колонки и её значение для наглядности
            for col_name, value in zip(columns[1:-1], row[1:-1]):
                # Заменяем None на пустую строку, чтобы вывод выглядел аккуратнее
                display_value = value if value is not None else "---"
                print(f"  🔹 {col_name:<16}: {display_value}")
                
            print(f"  📅 Дата внесения: {row[-1]}")
            print("=" * 50 + "\n")
            
        conn.close()
        
    except Exception as e:
        print(f"❌ Произошла ошибка при чтении базы данных: {e}")

if __name__ == "__main__":
    check_database()

'''DROP DB'''
# import sqlite3

# DB_NAME = "contracts.db"

# def clear_database():
#     print(f"🔍 Подключение к базе данных {DB_NAME}...")
    
#     try:
#         conn = sqlite3.connect(DB_NAME)
#         cursor = conn.cursor()
        
#         # 1. Проверяем, существует ли таблица вообще
#         cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='target_contracts';")
#         if not cursor.fetchone():
#             print("❌ Ошибка: Таблица 'target_contracts' не найдена. Нечего очищать!")
#             conn.close()
#             return
            
#         # 2. Узнаем, сколько записей было перед удалением (для отчета)
#         cursor.execute("SELECT COUNT(*) FROM target_contracts")
#         count_before = cursor.fetchone()[0]
        
#         if count_before == 0:
#             print("⚠️ Таблица 'target_contracts' уже пуста. Очистка не требуется.")
#             conn.close()
#             return

#         # 3. Удаляем все записи из таблицы
#         cursor.execute("DELETE FROM target_contracts;")
        
#         # 4. Сбрасываем счетчик автоинкремента (чтобы ID новых записей начинался с 1)
#         cursor.execute("DELETE FROM sqlite_sequence WHERE name='target_contracts';")
        
#         # 5. Сохраняем изменения в файле базы данных
#         conn.commit()
        
#         print(f"✅ Успешно! Таблица 'target_contracts' очищена. Удалено записей: {count_before}")
#         conn.close()
        
#     except Exception as e:
#         print(f"❌ Произошла ошибка при очистке базы данных: {e}")

# if __name__ == "__main__":
#     clear_database()
