"""爬虫解析逻辑测试"""

import json
import pytest
from crawler.spiders.weather import WeatherSpider, build_city_list, CITY_PROVINCE_MAP


class TestCityList:
    """验证城市列表完整性"""

    def test_city_count(self):
        """确保覆盖全国主要城市"""
        cities = build_city_list()
        assert len(cities) > 300, f"城市数量不足: {len(cities)}"

    def test_provinces_count(self):
        """确保覆盖 34 个省级行政区"""
        from crawler.spiders.weather import PROVINCE_CITIES
        assert len(PROVINCE_CITIES) == 34, f"省份数量不足: {len(PROVINCE_CITIES)}"

    def test_major_cities_exist(self):
        """确保主要城市在列表中"""
        cities = build_city_list()
        for major in ["北京", "上海", "广州", "深圳", "杭州", "成都", "武汉", "西安"]:
            assert major in cities, f"缺少主要城市: {major}"

    def test_province_mapping(self):
        """省份映射验证"""
        assert CITY_PROVINCE_MAP.get("北京") == "北京市"
        assert CITY_PROVINCE_MAP.get("广州") == "广东省"
        assert CITY_PROVINCE_MAP.get("台北") == "台湾省"
        assert CITY_PROVINCE_MAP.get("香港") == "香港特别行政区"


class TestSpiderParse:
    """爬虫解析逻辑测试"""

    def setup_method(self):
        self.spider = WeatherSpider()

    def test_start_requests(self):
        """验证 start_requests 产生正确数量的请求"""
        requests = list(self.spider.start_requests())
        assert len(requests) > 300
        for req in requests[:5]:
            assert "wttr.in" in req.url
            assert "format=j1" in req.url

    def test_item_fields(self):
        """验证 item 字段完整性"""
        from crawler.items import WeatherItem

        item = WeatherItem(
            city="广州",
            date="2026-05-17",
            max_temp="28",
            min_temp="22",
            weather="多云",
            wind_dir="东南",
            wind_level="15",
            source_url="https://wttr.in/广州?format=j1",
            province="广东省",
        )
        assert item["city"] == "广州"
        assert item["province"] == "广东省"
        assert item["max_temp"] == "28"
