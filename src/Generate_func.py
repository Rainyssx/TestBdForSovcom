import random
from datetime import datetime, timedelta

def generate_random_vehicle(i):
    car_brands = [
        "Toyota", "Volkswagen", "Ford", "Honda", "Chevrolet",
        "Nissan", "BMW", "Mercedes-Benz", "Audi", "Hyundai",
        "Kia", "Volvo", "Subaru", "Mazda", "Lexus",
        "Jeep", "Tesla", "Porsche", "Ferrari", "Lamborghini",
        "Land Rover", "Jaguar", "Mitsubishi", "Buick", "Cadillac",
        "Chrysler", "Dodge", "Ram", "Alfa Romeo", "Mini"
    ]
    colors = ["White", "Black", "Silver", "Gray", "Blue", "Red", "Green", "Yellow", "Orange", "Brown",
              "Beige", "Purple", "Pink", "Gold", "Bronze", "Turquoise", "Navy", "Maroon", "Charcoal", "Pearl"]
    current_year = datetime.now().year
    start_date = datetime(current_year, 1, 1)
    end_date = datetime(current_year, 7, 31)
    delta = end_date - start_date
    random_days = random.randint(0, delta.days)
    random_date = start_date + timedelta(days=random_days)
    return {
        "brand": random.choice(car_brands),
        "year": random.randint(1970, 2025),
        "vin": "".join(random.choices("0123456789ABCDEFGHJKLMNPRSTUVWXYZ", k=17)),
        "price": round(random.uniform(50000, 1500000), 2),
        "registration_region" : "".join(random.choices("0123456789", k=2)),
        "client_id" : i,
        "color" : random.choice(colors),
        "created_at" : random_date.strftime("%Y-%m-%d %H:%M:%S")
    }

def generate_random_log():
    processes = [
        "data_import", "report_generation", "user_auth",
        "payment_processing", "vehicle_registration",
        "database_backup", "api_call", "email_service",
        "data_export", "system_maintenance"
    ]

    event_types = ['error', 'warning', 'info']

    log_texts = {
        'error': [
            "Failed to process request",
            "Database connection lost",
            "Invalid input data format",
            "External service timeout",
            "Permission denied"
        ],
        'warning': [
            "Slow response detected",
            "Disk space running low",
            "Unusual activity detected",
            "Deprecated API called",
            "Configuration value missing"
        ],
        'info': [
            "Process completed successfully",
            "New user registered",
            "Daily backup created",
            "System started normally",
            "Cache cleared"
        ]
    }

    process = random.choice(processes)
    event_type = random.choices(
        event_types,
        weights=[0.15, 0.25, 0.6]  # 15% errors, 25% warnings, 60% info
    )[0]
    current_time = datetime.now()
    random_days = random.randint(0, 20)
    random_hours = random.randint(0, 23)
    random_minutes = random.randint(0, 59)
    random_seconds = random.randint(0, 59)
    event_time = current_time - timedelta(
        days=random_days,
        hours=random_hours,
        minutes=random_minutes,
        seconds=random_seconds
    )

    return {
        "process_name": process,
        "event_time": event_time.strftime("%Y-%m-%d %H:%M:%S"),
        "event_type": event_type,
        "log_text": random.choice(log_texts[event_type]),
        "arg1": f"user_{random.randint(1, 1000)}" if random.random() > 0.3 else None,
        "arg2": f"session_{random.randint(10000, 99999)}" if random.random() > 0.5 else None,
        "arg3": f"transaction_{random.randint(100000, 999999)}" if random.random() > 0.7 else None,
        "arg4": f"http_status_{random.choice([200, 400, 401, 403, 404, 500])}" if event_type == 'error' else None,
        "arg5": f"duration_{round(random.uniform(0.1, 5.0), 2)}s" if random.random() > 0.8 else None
    }
