-- 数据库初始化 SQL
CREATE DATABASE IF NOT EXISTS weather_db DEFAULT CHARSET utf8mb4;

USE weather_db;

CREATE TABLE IF NOT EXISTS weather_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    city VARCHAR(50) NOT NULL,
    province VARCHAR(50) DEFAULT '',
    date VARCHAR(20) NOT NULL,
    max_temp VARCHAR(10),
    min_temp VARCHAR(10),
    weather VARCHAR(50),
    wind_dir VARCHAR(20),
    wind_level VARCHAR(10),
    source_url VARCHAR(200),
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_city (city),
    INDEX idx_date (date),
    INDEX idx_province (province),
    UNIQUE INDEX uq_city_date (city, date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
