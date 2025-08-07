import psycopg2
from psycopg2 import sql
import matplotlib.pyplot as plt
from collections import defaultdict
import numpy as np

DB_CONFIG = {
    "host": "localhost",  # или имя сервиса в docker-compose
    "port": 5432,  # стандартный порт PostgreSQL
    "database": "postgres",
    "user": "postgres",
    "password": "yourpassword"
}

query_one = """
SELECT registration_region, 
       ROUND(SUM(CASE WHEN color = 'Black' THEN 1 ELSE 0 END) * 100.0 / COUNT(vin),2) as black_percentage
FROM vehicle_data
GROUP BY registration_region
ORDER BY black_percentage DESC
LIMIT 5;
"""

query_two = """
SELECT car_brand, 
     ROUND(AVG( price ),2) AS avg_price
FROM vehicle_data
GROUP BY car_brand 
ORDER BY avg_price DESC
LIMIT 5;
"""

query_three = """
SELECT process_name, EXTRACT(HOUR FROM event_time) AS hour , count (log_id) as count
FROM process_logs
WHERE event_type = 'error'
GROUP BY process_name, EXTRACT(HOUR FROM event_time);
"""

try:
    with psycopg2.connect(**DB_CONFIG) as conn:
        print("Успешное подключение к базе данных")


        with conn.cursor() as cur:
            colors = ['#4E79A7', '#F28E2B', '#E15759', '#76B7B2', '#59A14F']


            cur.execute( query_one )
            data = cur.fetchall()
            region = [elem[0] for elem in data]
            value  = [float(elem[1])for elem in data]
            bars = plt.bar(region, value,color = colors)

            for bar in bars:
                width = bar.get_height() # Получаем длину бара
                plt.text(
                    bar.get_x() + 0.1,  # x-позиция (значение цены)
                    bar.get_height() / 1.1,  # y-позиция (центр бара)
                    f' {width:,.2f}%',  # Форматирование с разделителями тысяч
                    va='center',  # Вертикальное выравнивание по центру
                    ha='left',  # Горизонтальное выравнивание слева от точки
                    fontsize=10
                )
            plt.title('Топ-5 регионов по доле (%) черных машин')
            plt.xlabel('Регионы')
            plt.ylabel('Доля (%)')
            plt.savefig('query_one.png')




            cur.execute(query_two)
            data = cur.fetchall()
            machine = [elem[0] for elem in data]
            value = [float(elem[1]) for elem in data]
            plt.figure(figsize=(10, 6))
            bars = plt.barh(machine, value,color = colors)  # Горизонтальная гистограмма
            plt.title('Топ-5 марок автомобиля с самой высокой средней стоимостью')
            plt.xlabel('Средняя цена')
            plt.ylabel('Марка машины')
            for bar in bars:
                width = bar.get_width()  # Получаем длину бара
                plt.text(
                    width,  # x-позиция (значение цены)
                    bar.get_y() + bar.get_height() / 2,  # y-позиция (центр бара)
                    f' {width:,.0f} ₽',  # Форматирование с разделителями тысяч
                    va='center',  # Вертикальное выравнивание по центру
                    ha='left',  # Горизонтальное выравнивание слева от точки
                    fontsize=10
                )
            # Правильная настройка осей:
            plt.ticklabel_format(axis='x', style='plain')
            plt.yticks(ticks=range(len(machine)), labels=machine)  # Явное задание меток на оси Y
            plt.tight_layout()
            plt.savefig('query_two.png', bbox_inches='tight')



            cur.execute(query_three)
            data = cur.fetchall()
            d = {}
            for process, hour, count in data:
                hour = int(hour)
                if process in d:
                    d[process][hour] = count
                else:
                    d[process] = [0] * 24
                    d[process][hour] = count

            processes = list(d.keys())
            hours =  [f"{hour}-{(hour+1)%24}" for hour in range(24)]
            n_processes = len(processes)
            width = 0.9 / n_processes  # Ширина одного столбца (с отступами)
            x = np.arange(24)  # Позиции групп (по часам)

            fig, ax = plt.subplots(figsize=(15, 7))

            for i, process in enumerate(processes):
                counts = d[process]  # Данные для текущего процесса
                # Позиции столбцов со смещением для группировки
                bars = ax.bar(
                    x + i * width,  # Смещение по X
                    counts,  # Высота столбцов (количество ошибок)
                    width,  # Ширина столбца
                    label=process  # Подпись в легенде
                )

                # Опционально: подписи значений на столбцах
                for bar in bars:
                    if bar.get_height() > 0:  # Подписываем только ненулевые значения
                        ax.text(
                            bar.get_x() + bar.get_width() / 2,
                            bar.get_height(),
                            f'{int(bar.get_height())}',
                            ha='center',
                            va='bottom',
                            fontsize=8
                        )

            # Настройка осей
            ax.set_xticks(x + width * (n_processes - 1) / 2)  # Центрируем подписи групп
            ax.set_xticklabels(hours)
            ax.set_xlabel('Час дня')
            ax.set_ylabel('Количество ошибок')
            ax.set_title('Ошибки по процессам в разрезе часов')
            ax.legend(title='Процессы')
            ax.grid(axis='y', linestyle='--', alpha=0.7)

            plt.tight_layout()
            plt.savefig('query_three.png')

            conn.commit()









except Exception as e:
    print(f"Ошибка: {e}")