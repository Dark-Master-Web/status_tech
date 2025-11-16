import os
import sqlite3
import json
from datetime import datetime


def backup_data():
    """Создает резервную копию данных"""
    print("Создание резервной копии...")

    if not os.path.exists('db.sqlite3'):
        print("База данных не найдена")
        return None

    # Подключаемся к базе
    conn = sqlite3.connect('db.sqlite3')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Получаем все таблицы
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall()]

    backup_data = {}

    for table in tables:
        if table.startswith('portal_'):
            cursor.execute(f"SELECT * FROM {table}")
            rows = cursor.fetchall()
            backup_data[table] = [dict(row) for row in rows]
            print(f"Таблица {table}: {len(rows)} записей")

    conn.close()

    # Сохраняем в файл
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = f'backup_{timestamp}.json'

    with open(backup_file, 'w', encoding='utf-8') as f:
        json.dump(backup_data, f, ensure_ascii=False, indent=2)

    print(f"Резервная копия сохранена в {backup_file}")
    return backup_file


def restore_data(backup_file):
    """Восстанавливает данные из резервной копии"""
    print(f"Восстановление из {backup_file}...")

    with open(backup_file, 'r', encoding='utf-8') as f:
        backup_data = json.load(f)

    conn = sqlite3.connect('db.sqlite3')
    cursor = conn.cursor()

    for table, records in backup_data.items():
        if records:
            # Получаем названия колонок
            cursor.execute(f"PRAGMA table_info({table})")
            columns = [row[1] for row in cursor.fetchall()]

            # Вставляем данные
            for record in records:
                placeholders = ', '.join(['?' for _ in columns])
                column_names = ', '.join(columns)
                values = [record.get(col) for col in columns]

                cursor.execute(f"INSERT INTO {table} ({column_names}) VALUES ({placeholders})", values)

            print(f"Восстановлено {len(records)} записей в {table}")

    conn.commit()
    conn.close()
    print("Восстановление завершено")


if __name__ == "__main__":
    print("=== Резервное копирование и сброс базы данных ===")

    # Создаем резервную копию
    backup_file = backup_data()

    if backup_file:
        input("Нажмите Enter для пересоздания базы данных...")

        # Удаляем старую базу
        if os.path.exists('db.sqlite3'):
            os.remove('db.sqlite3')
            print("Старая база данных удалена")

        # Создаем новую базу через Django
        os.system('python manage.py makemigrations')
        os.system('python manage.py migrate')

        # Восстанавливаем данные
        restore_data(backup_file)

        print("✅ База данных успешно пересоздана!")