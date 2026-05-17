"""Scrapy 爬虫配置 — 敏感信息通过 config.settings 读取"""

from config.settings import settings

BOT_NAME = "weather_intelligence"

SPIDER_MODULES = ["crawler.spiders"]
NEWSPIDER_MODULE = "crawler.spiders"

# 爬虫行为
ROBOTSTXT_OBEY = False
DOWNLOAD_DELAY = settings.DOWNLOAD_DELAY
CONCURRENT_REQUESTS = settings.CONCURRENT_REQUESTS
DOWNLOAD_TIMEOUT = 15
RETRY_TIMES = 2
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]

# 下载中间件
DOWNLOADER_MIDDLEWARES = {
    "crawler.middlewares.RandomUserAgentMiddleware": 543,
    "scrapy.downloadermiddlewares.useragent.UserAgentMiddleware": None,
}

# 数据管道
ITEM_PIPELINES = {
    "crawler.pipelines.WeatherMySQLPipeline": 200,
    "crawler.pipelines.WeatherCSVPipeline": 300,
}

# MySQL 配置（从全局配置读取）
MYSQL_HOST = settings.MYSQL_HOST
MYSQL_PORT = settings.MYSQL_PORT
MYSQL_USER = settings.MYSQL_USER
MYSQL_PASSWORD = settings.MYSQL_PASSWORD
MYSQL_DB = settings.MYSQL_DB
MYSQL_CHARSET = settings.MYSQL_CHARSET

# 日志
LOG_LEVEL = settings.LOG_LEVEL
LOG_FILE = "scrapy_crawl.log"
