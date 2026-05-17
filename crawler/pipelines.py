"""数据管道 — MySQL 存储 + CSV 备份"""

import csv
import pymysql
from scrapy.utils.project import get_project_settings


class WeatherMySQLPipeline:
    """MySQL 存储管道 — 自动建库建表，参数化查询防注入"""

    def __init__(self):
        settings = get_project_settings()
        self.host = settings.get("MYSQL_HOST")
        self.port = settings.get("MYSQL_PORT")
        self.user = settings.get("MYSQL_USER")
        self.password = settings.get("MYSQL_PASSWORD")
        self.db = settings.get("MYSQL_DB")
        self.charset = settings.get("MYSQL_CHARSET", "utf8mb4")
        self.conn = None
        self.cursor = None

    def open_spider(self, spider):
        try:
            self.conn = pymysql.connect(
                host=self.host, port=self.port, user=self.user,
                password=self.password, charset=self.charset,
            )
            self.cursor = self.conn.cursor()
            # 自动建库
            self.cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{self.db}` DEFAULT CHARSET {self.charset}")
            self.conn.commit()
            self.cursor.execute(f"USE `{self.db}`")
            # 自动建表（含 province 字段）
            create_table_sql = """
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
                    INDEX idx_province (province)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
            self.cursor.execute(create_table_sql)
            self.conn.commit()
            spider.logger.info(f"MySQL 连接成功: {self.host}:{self.port}/{self.db}")
        except Exception as e:
            spider.logger.error(f"MySQL 初始化失败: {e}")
            raise

    def _ensure_conn(self, spider):
        """检查连接活性，断开时自动重连"""
        try:
            self.cursor.execute("SELECT 1")
        except Exception:
            spider.logger.warning("MySQL 连接断开，正在重连...")
            try:
                self.conn = pymysql.connect(
                    host=self.host, port=self.port, user=self.user,
                    password=self.password, charset=self.charset, database=self.db,
                )
                self.cursor = self.conn.cursor()
                spider.logger.info("MySQL 重连成功")
            except Exception as e:
                spider.logger.error(f"MySQL 重连失败: {e}")
                raise

    def process_item(self, item, spider):
        try:
            self._ensure_conn(spider)
            sql = """
                INSERT INTO weather_data (city, province, date, max_temp, min_temp, weather, wind_dir, wind_level, source_url)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    max_temp = VALUES(max_temp),
                    min_temp = VALUES(min_temp),
                    weather = VALUES(weather),
                    wind_dir = VALUES(wind_dir),
                    wind_level = VALUES(wind_level),
                    source_url = VALUES(source_url)
            """
            data = (
                item.get("city", ""), item.get("province", ""), item.get("date", ""),
                item.get("max_temp", ""), item.get("min_temp", ""), item.get("weather", ""),
                item.get("wind_dir", ""), item.get("wind_level", ""), item.get("source_url", ""),
            )
            self.cursor.execute(sql, data)
            self.conn.commit()
            return item
        except Exception as e:
            if self.conn:
                self.conn.rollback()
            spider.logger.error(f"MySQL 入库失败: {item.get('city', '')} -> {e}")
            return item

    def close_spider(self, spider):
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        spider.logger.info("MySQL 连接已关闭")


class WeatherCSVPipeline:
    """CSV 文件备份管道"""

    def __init__(self):
        self.file = None
        self.writer = None
        self.count = 0

    def open_spider(self, spider):
        self.file = open("weather_data.csv", "w", newline="", encoding="utf-8-sig")
        fieldnames = ["city", "province", "date", "max_temp", "min_temp", "weather", "wind_dir", "wind_level", "source_url"]
        self.writer = csv.DictWriter(self.file, fieldnames=fieldnames)
        self.writer.writeheader()

    def process_item(self, item, spider):
        try:
            # 确保天气字段无尾随空格
            if "weather" in item and item["weather"]:
                item["weather"] = item["weather"].strip()
            self.writer.writerow(dict(item))
            self.count += 1
            return item
        except Exception as e:
            spider.logger.error(f"CSV 写入失败: {e}")
            return item

    def close_spider(self, spider):
        self.file.close()
        spider.logger.info(f"CSV 写入完成，共 {self.count} 条")
