"""备用爬虫 — 当 wttr.in 主爬虫不可用时自动降级

当前预留接口，支持以下数据源：
1. 高德地图天气 API (需 API Key): https://restapi.amap.com/v3/weather/weatherInfo
2. 中国天气网公共接口

使用方式：在 settings.py 中切换 SPIDER_MODULES 或通过配置动态选择。
"""

import scrapy
from crawler.items import WeatherItem


class FallbackSpider(scrapy.Spider):
    """备用天气爬虫 — 当 wttr.in 不可用时切换到此源

    待实现：接入高德天气 API / 中国天气网，需要先获取 API Key 并完善解析逻辑。
    """

    name = "weather_fallback"
    allowed_domains = ["restapi.amap.com"]

    def start_requests(self):
        self.logger.warning("备用爬虫尚未实现，请先配置数据源并完善解析逻辑")
        return
