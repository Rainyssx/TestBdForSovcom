from Generate_func import generate_random_vehicle , generate_random_log
from BD_scheme_for_Vehicle import VehicleSheme , VehicleShedule
from  BD_scheme_for_Logs import LogsScheme , LogSheduler
import psycopg2
from psycopg2 import sql



DB_CONFIG = {
    "host": "localhost",  # или имя сервиса в docker-compose
    "port": 5432,  # стандартный порт PostgreSQL
    "database": "postgres",
    "user": "postgres",
    "password": "yourpassword"
}


def create_tables(conn):
    with conn.cursor() as cur:
        # Таблица транспортных средств
        cur.execute(VehicleSheme)

        # Таблица логов процессов
        cur.execute(LogsScheme)

        conn.commit()
        print("Таблицы успешно созданы")


def setup_cron_jobs(conn):
    with conn.cursor() as cur:
        # Расширение pg_cron установлено
        cur.execute("CREATE EXTENSION IF NOT EXISTS pg_cron;")

        # Очистка старых транспортных средств
        cur.execute(VehicleShedule)
        # Очистка старых логов
        cur.execute(LogSheduler)

        conn.commit()

        print("Задания pg_cron успешно настроены")


def populate_vehicles_table(conn,count=10000):
    with conn.cursor() as cur:
        for i in range(count):
            vehicle = generate_random_vehicle(i)
            cur.execute("""
                   INSERT INTO vehicle_data ( car_brand, manufacture_year, vin, price,registration_region,client_id,color,created_at )
                    VALUES ( %(brand)s,%(year)s,%(vin)s,%(price)s,%(registration_region)s, %(client_id)s, %(color)s,%(created_at)s )
               """, vehicle)
            conn.commit()


def populate_log_table(conn,count = 10000):
    with conn.cursor() as cur:
        for _ in range(count):
            log_data = generate_random_log()
            cur.execute("""
                INSERT INTO process_logs (
                    process_name, event_time, event_type, 
                    log_text, arg1, arg2, arg3, arg4, arg5
                ) VALUES (
                    %(process_name)s, %(event_time)s, %(event_type)s,
                    %(log_text)s, %(arg1)s, %(arg2)s, %(arg3)s, %(arg4)s, %(arg5)s
                )
            """, log_data)
        conn.commit()

def main():
    try:
        # Подключение к базе данных
        with psycopg2.connect(**DB_CONFIG) as conn:
            print("Успешное подключение к базе данных")

            # Создание таблиц
            create_tables(conn)

            # Настройка заданий очистки
            setup_cron_jobs(conn)

            populate_vehicles_table(conn)

            populate_log_table(conn)


    except Exception as e:
        print(f"Ошибка: {e}")
    finally:
        print("Работа скрипта завершена")


if __name__ == "__main__":
    main()