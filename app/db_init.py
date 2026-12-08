import psycopg2
from app.config import DB_CONFIG, SCHEMA_FILE
from app.db_pars import run_import_from_excel


def init_if_needed():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = None
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables
                    WHERE table_schema = 'public' AND table_name = 'users'
                );
            """)
            schema_exists = cursor.fetchone()[0]

            has_data = False
            if schema_exists:
                cursor.execute("""
                    SELECT
                        EXISTS (SELECT 1 FROM users)
                        OR EXISTS (SELECT 1 FROM products)
                        OR EXISTS (SELECT 1 FROM pickup_points)
                        OR EXISTS (SELECT 1 FROM orders)
                        OR EXISTS (SELECT 1 FROM order_items);
                """)
                has_data = cursor.fetchone()[0]
        finally:
            if cursor is not None:
                cursor.close()
            conn.close()

        if not schema_exists:
            init_database()

        if not has_data:
            run_import_from_excel()

    except Exception as e:
        print("Ошибка подключения:", e)
        return False


def init_database():
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    with open(SCHEMA_FILE, "r", encoding="utf-8") as file:
        sql_script = file.read()

    cursor.execute(sql_script)

    conn.commit()
    cursor.close()
    conn.close()
