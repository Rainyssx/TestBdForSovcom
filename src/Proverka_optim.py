import psycopg2
from psycopg2 import sql
import random
from faker import Faker
from datetime import datetime, timedelta

DB_CONFIG = {
    "host": "localhost",  # или имя сервиса в docker-compose
    "port": 5432,  # стандартный порт PostgreSQL
    "database": "postgres",
    "user": "postgres",
    "password": "yourpassword"
}


fake = Faker('ru_RU')

create_table = """
-- Таблица IZ_Customers
CREATE TABLE IF NOT EXISTS IZ_Customers (
    Id SERIAL NOT NULL,
    IdCrm INTEGER NULL,
    IdHd INTEGER NULL,
    IdRbs BIGINT NULL,
    LastName VARCHAR NULL,
    FirstName VARCHAR NULL,
    MiddleName VARCHAR NULL,
    BirthDate TIMESTAMP NULL,
    Passport VARCHAR NULL,
    LoadDate TIMESTAMP DEFAULT CURRENT_TIMESTAMP NULL
);

-- Таблица IZ_CustomerState
CREATE TABLE IF NOT EXISTS IZ_CustomerState (
    IdCustomer INTEGER NULL,
    ValidFromDate TIMESTAMP NULL,
    ValidToDate TIMESTAMP NULL,
    RequestId VARCHAR NULL,
    TaskId INTEGER NULL,
    RequestState INTEGER NULL,
    RequestStateDesc VARCHAR NULL,
    LoadDate TIMESTAMP DEFAULT CURRENT_TIMESTAMP NULL
);

-- Таблица IZ_CustomerAttributes
CREATE TABLE IF NOT EXISTS IZ_CustomerAttributes (
    Id SERIAL NOT NULL,
    IdCustomer INTEGER NULL,
    ValidFromDate TIMESTAMP NULL,
    ValidToDate TIMESTAMP NULL,
    AttributeId INTEGER NULL,
    AttributeName VARCHAR NULL,
    AttributeValue VARCHAR NULL,
    LoadDate TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""
query_one = """
EXPLAIN ANALYZE
WITH attr_list AS (
    SELECT 33 AS AttrId, 'date' AS AttrType UNION ALL
    SELECT 39, 'date' UNION ALL
    SELECT 74, 'date' UNION ALL
    SELECT 61, 'date' UNION ALL
    SELECT 34, 'time' UNION ALL
    SELECT 40, 'time' UNION ALL
    SELECT 75, 'time' UNION ALL
    SELECT 62, 'time'
)
SELECT
    ROW_NUMBER() OVER (PARTITION BY cst.IdCustomer ORDER BY cst.IdCustomer) AS rn,
    cst.IdCustomer,
    cst.RequestId,
    cst.TaskId,
    cst.RequestStateDesc,
    call_dt.AttributeValue AS datevalue,
    call_tm.AttributeValue AS timevalue
FROM IZ_CustomerState cst
JOIN IZ_CustomerAttributes call_dt ON cst.IdCustomer = call_dt.IdCustomer AND call_dt.ValidToDate = '2220-01-01'
JOIN IZ_CustomerAttributes call_tm ON cst.IdCustomer = call_tm.IdCustomer AND call_tm.ValidToDate = '2220-01-01'
WHERE cst.ValidToDate = '2220-01-01'
AND call_dt.AttributeId IN (SELECT AttrId FROM attr_list WHERE AttrType = 'date')
AND call_tm.AttributeId IN (SELECT AttrId FROM attr_list WHERE AttrType = 'time')
AND cst.RequestState IN (505,507,522,703)
AND call_dt.AttributeValue = CAST(CURRENT_DATE AS VARCHAR)
AND call_tm.AttributeValue IS NOT NULL
AND call_tm.AttributeValue != 'None';
"""

query_two = """
EXPLAIN ANALYZE
WITH attr_list(AttrId, AttrType) AS (
    SELECT * FROM (VALUES
        (33::SMALLINT, 'date'::VARCHAR), 
        (39, 'date'), 
        (74, 'date'), 
        (61, 'date'),
        (34, 'time'), 
        (40, 'time'), 
        (75, 'time'), 
        (62, 'time')
    ) AS v(AttrId, AttrType)
),
call_dt AS (
    SELECT IdCustomer, AttributeValue
    FROM IZ_CustomerAttributes
    WHERE ValidToDate = '2220-01-01'::TIMESTAMP
    AND AttributeId IN (33, 39, 74, 61)
),
call_tm AS (
    SELECT IdCustomer, AttributeValue
    FROM IZ_CustomerAttributes
    WHERE ValidToDate = '2220-01-01'::TIMESTAMP
    AND AttributeId IN (34, 40, 75, 62)
)
SELECT
    ROW_NUMBER() OVER (PARTITION BY cst.IdCustomer ORDER BY cst.IdCustomer) AS rn,
    cst.IdCustomer,
    cst.RequestId,
    cst.TaskId,
    cst.RequestStateDesc,
    call_dt.AttributeValue AS datevalue,
    call_tm.AttributeValue AS timevalue
FROM IZ_CustomerState cst
JOIN call_dt ON cst.IdCustomer = call_dt.IdCustomer
JOIN call_tm ON cst.IdCustomer = call_tm.IdCustomer
WHERE cst.ValidToDate = '2220-01-01'::TIMESTAMP
AND cst.RequestState IN (505,507,522,703)
AND call_dt.AttributeValue = CAST(CURRENT_DATE AS VARCHAR)
AND call_tm.AttributeValue IS NOT NULL
AND call_tm.AttributeValue != 'None';
"""






def create_table_and_fill(num_customers = 10000 ,num_attributes_per_customer=10000 ,num_states_per_customer=10000):
    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute(create_table)

# Генерируем данные клиента
            for _ in range(num_customers):

                last_name = fake.last_name()
                first_name = fake.first_name()
                middle_name = fake.middle_name()
                birth_date = fake.date_of_birth(minimum_age=18, maximum_age=90)
                passport = fake.random_number(digits=10)

                cur.execute(
                    "INSERT INTO IZ_Customers (IdCrm, IdHd, IdRbs, LastName, FirstName, MiddleName, BirthDate, Passport) VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id",
                    (random.randint(1000, 9999), random.randint(1000, 9999), random.randint(1000000000, 9999999999),
                     last_name, first_name, middle_name, birth_date, passport))
                customer_id = cur.fetchone()[0]


# Генерация состояний клиента
            for state_num in range(num_states_per_customer):
                valid_from = fake.date_time_between(start_date='-5y', end_date='now')
                valid_to = fake.date_time_between(start_date=valid_from,
                                                  end_date='+5y') if random.random() > 0.3 else None

                cur.execute(
                    "INSERT INTO IZ_CustomerState (IdCustomer, ValidFromDate, ValidToDate, RequestId, TaskId, RequestState, RequestStateDesc) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (customer_id, valid_from, valid_to, str(fake.uuid4()), random.randint(1, 10000),
                     random.randint(0, 5),
                     fake.word(ext_word_list=['Новый', 'В обработке', 'Выполнен', 'Отклонен', 'Отменен'])))


        # Генерация атрибутов клиента
            for attr_num in range(num_attributes_per_customer):
                valid_from = fake.date_time_between(start_date='-5y', end_date='now')
                valid_to = fake.date_time_between(start_date=valid_from,
                                                  end_date='+5y') if random.random() > 0.3 else None

                attr_types = [
                    (1, 'Email', fake.email()),
                    (2, 'Телефон', fake.phone_number()),
                    (3, 'Адрес', fake.address()),
                    (4, 'Работа', fake.job()),
                    (5, 'Компания', fake.company()),
                    (6, 'Доход', str(random.randint(10000, 500000))),
                    (7, 'Категория', fake.word(ext_word_list=['VIP', 'Стандарт', 'Проблемный']))
                ]

                attr = random.choice(attr_types)

                cur.execute(
                    "INSERT INTO IZ_CustomerAttributes (IdCustomer, ValidFromDate, ValidToDate, AttributeId, AttributeName, AttributeValue) VALUES (%s, %s, %s, %s, %s, %s)",
                    (customer_id, valid_from, valid_to, attr[0], attr[1], attr[2]))

            conn.commit()
            print(f"Успешно добавлено {num_customers} клиентов с их состояниями и атрибутами.")



def create_query( ):
    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute(query_one)
            result1 = cur.fetchall()
            cur.execute(query_two)
            result2 = cur.fetchall()
            print("Результат первого запроса:")
            print("\n".join([r[0] for r in result1]))
            print("\nРезультат второго запроса:")
            print("\n".join([r[0] for r in result2]))

def create_indexes():
    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute(
"""
    CREATE  INDEX CustomerState_Active
    ON IZ_CustomerState(IdCustomer, TaskId)
    INCLUDE(ValidFromDate, RequestId, RequestState, RequestStateDesc)
    WHERE ValidToDate = '22200101';

    CREATE 
    INDEX Customers_IdCrm
    ON IZ_Customers(IdCrm)
    INCLUDE(Id);

    CREATE  INDEX
    CustomerAttributes_IdCustomer_AttributeId_ValidToDate
    ON IZ_CustomerAttributes(IdCustomer, AttributeId, ValidToDate)
    INCLUDE(AttributeValue);
    """
        )

create_query()