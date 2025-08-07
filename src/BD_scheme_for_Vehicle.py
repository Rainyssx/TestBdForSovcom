VehicleSheme = """
DROP TABLE IF EXISTS vehicle_data;
CREATE TABLE vehicle_data (
    client_id INT NOT NULL,
    car_brand VARCHAR(100) NOT NULL,
    manufacture_year INT NOT NULL,
    registration_region VARCHAR(4) NOT NULL,
    vin VARCHAR(17),
    color VARCHAR(50) NOT NULL,
    price DECIMAL(12, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
); 
 CREATE INDEX IF NOT EXISTS idx_vehicles_vin ON vehicle_data(vin);
"""

VehicleShedule = """
SELECT cron.schedule(
    'clean-old-vehicles',
    '0 1 * * *', -- Каждый день в 01:00
    $$DELETE FROM vehicle_data WHERE created_at < NOW() - INTERVAL '3 months'$$
);
"""

