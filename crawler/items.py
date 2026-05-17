import scrapy


class WeatherItem(scrapy.Item):
    """天气数据模型"""
    city = scrapy.Field()
    date = scrapy.Field()
    max_temp = scrapy.Field()
    min_temp = scrapy.Field()
    weather = scrapy.Field()
    wind_dir = scrapy.Field()
    wind_level = scrapy.Field()
    source_url = scrapy.Field()
    province = scrapy.Field()  # 新增：省份字段，在 pipeline 中自动匹配
