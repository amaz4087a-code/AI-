"""主爬虫：wttr.in 全国天气数据采集"""

import scrapy
from datetime import datetime, timedelta
from crawler.items import WeatherItem

# ── 全国 34 省/直辖市/自治区/特别行政区 350+ 城市 ──
PROVINCE_CITIES = {
    "北京市": ["北京"],
    "天津市": ["天津"],
    "上海市": ["上海"],
    "重庆市": ["重庆"],
    # 河北省
    "河北省": ["石家庄", "唐山", "秦皇岛", "邯郸", "邢台", "保定", "张家口", "承德", "沧州", "廊坊", "衡水", "雄安"],
    # 山西省
    "山西省": ["太原", "大同", "阳泉", "长治", "晋城", "朔州", "晋中", "运城", "忻州", "临汾", "吕梁"],
    # 内蒙古自治区
    "内蒙古自治区": ["呼和浩特", "包头", "乌海", "赤峰", "通辽", "鄂尔多斯", "呼伦贝尔", "巴彦淖尔", "乌兰察布", "兴安盟", "锡林郭勒盟", "阿拉善盟"],
    # 辽宁省
    "辽宁省": ["沈阳", "大连", "鞍山", "抚顺", "本溪", "丹东", "锦州", "营口", "阜新", "辽阳", "盘锦", "铁岭", "朝阳", "葫芦岛"],
    # 吉林省
    "吉林省": ["长春", "吉林", "四平", "辽源", "通化", "白山", "松原", "白城", "延边"],
    # 黑龙江省
    "黑龙江省": ["哈尔滨", "齐齐哈尔", "鸡西", "鹤岗", "双鸭山", "大庆", "伊春", "佳木斯", "七台河", "牡丹江", "黑河", "绥化", "大兴安岭"],
    # 江苏省
    "江苏省": ["南京", "无锡", "徐州", "常州", "苏州", "南通", "连云港", "淮安", "盐城", "扬州", "镇江", "泰州", "宿迁"],
    # 浙江省
    "浙江省": ["杭州", "宁波", "温州", "嘉兴", "湖州", "绍兴", "金华", "衢州", "舟山", "台州", "丽水"],
    # 安徽省
    "安徽省": ["合肥", "芜湖", "蚌埠", "淮南", "马鞍山", "淮北", "铜陵", "安庆", "黄山", "滁州", "阜阳", "宿州", "六安", "亳州", "池州", "宣城"],
    # 福建省
    "福建省": ["福州", "厦门", "莆田", "三明", "泉州", "漳州", "南平", "龙岩", "宁德"],
    # 江西省
    "江西省": ["南昌", "景德镇", "萍乡", "九江", "新余", "鹰潭", "赣州", "吉安", "宜春", "抚州", "上饶"],
    # 山东省
    "山东省": ["济南", "青岛", "淄博", "枣庄", "东营", "烟台", "潍坊", "济宁", "泰安", "威海", "日照", "临沂", "德州", "聊城", "滨州", "菏泽"],
    # 河南省
    "河南省": ["郑州", "开封", "洛阳", "平顶山", "安阳", "鹤壁", "新乡", "焦作", "濮阳", "许昌", "漯河", "三门峡", "南阳", "商丘", "信阳", "周口", "驻马店", "济源"],
    # 湖北省
    "湖北省": ["武汉", "黄石", "十堰", "宜昌", "襄阳", "鄂州", "荆门", "孝感", "荆州", "黄冈", "咸宁", "随州", "恩施", "仙桃", "潜江", "天门", "神农架"],
    # 湖南省
    "湖南省": ["长沙", "株洲", "湘潭", "衡阳", "邵阳", "岳阳", "常德", "张家界", "益阳", "郴州", "永州", "怀化", "娄底", "湘西"],
    # 广东省
    "广东省": ["广州", "深圳", "珠海", "汕头", "佛山", "韶关", "湛江", "肇庆", "江门", "茂名", "惠州", "梅州", "汕尾", "阳江", "清远", "东莞", "中山", "潮州", "揭阳", "云浮"],
    # 广西壮族自治区
    "广西壮族自治区": ["南宁", "柳州", "桂林", "梧州", "北海", "防城港", "钦州", "贵港", "玉林", "百色", "贺州", "河池", "来宾", "崇左"],
    # 海南省
    "海南省": ["海口", "三亚", "三沙", "儋州", "五指山", "琼海", "文昌", "万宁", "东方", "定安", "屯昌", "澄迈", "临高", "陵水", "保亭", "琼中"],
    # 四川省
    "四川省": ["成都", "自贡", "攀枝花", "泸州", "德阳", "绵阳", "广元", "遂宁", "内江", "乐山", "南充", "眉山", "宜宾", "广安", "达州", "雅安", "巴中", "资阳", "阿坝", "甘孜", "凉山"],
    # 贵州省
    "贵州省": ["贵阳", "六盘水", "遵义", "安顺", "毕节", "铜仁", "黔西南", "黔东南", "黔南"],
    # 云南省
    "云南省": ["昆明", "曲靖", "玉溪", "保山", "昭通", "丽江", "普洱", "临沧", "楚雄", "红河", "文山", "西双版纳", "大理", "德宏", "怒江", "迪庆"],
    # 西藏自治区
    "西藏自治区": ["拉萨", "日喀则", "昌都", "林芝", "山南", "那曲", "阿里"],
    # 陕西省
    "陕西省": ["西安", "铜川", "宝鸡", "咸阳", "渭南", "延安", "汉中", "榆林", "安康", "商洛"],
    # 甘肃省
    "甘肃省": ["兰州", "嘉峪关", "金昌", "白银", "天水", "武威", "张掖", "平凉", "酒泉", "庆阳", "定西", "陇南", "临夏", "甘南"],
    # 青海省
    "青海省": ["西宁", "海东", "海北", "黄南", "海南州", "果洛", "玉树", "海西"],
    # 宁夏回族自治区
    "宁夏回族自治区": ["银川", "石嘴山", "吴忠", "固原", "中卫"],
    # 新疆维吾尔自治区
    "新疆维吾尔自治区": ["乌鲁木齐", "克拉玛依", "吐鲁番", "哈密", "昌吉", "博尔塔拉", "巴音郭楞", "阿克苏", "克孜勒苏", "喀什", "和田", "伊犁", "塔城", "阿勒泰", "石河子", "阿拉尔", "图木舒克", "五家渠", "北屯", "铁门关", "双河", "可克达拉", "昆玉", "胡杨河"],
    # 香港特别行政区
    "香港特别行政区": ["香港"],
    # 澳门特别行政区
    "澳门特别行政区": ["澳门"],
    # 台湾省
    "台湾省": ["台北", "高雄", "台中", "台南", "基隆", "新竹", "嘉义", "桃园", "新北", "宜兰", "花莲", "台东", "澎湖"],
}


def build_city_list() -> list[str]:
    """展开省份-城市字典为扁平城市列表"""
    cities = []
    for province, city_list in PROVINCE_CITIES.items():
        for city in city_list:
            cities.append(city)
    return cities


def build_city_province_map() -> dict[str, str]:
    """构建城市→省份映射字典"""
    mapping = {}
    for province, city_list in PROVINCE_CITIES.items():
        for city in city_list:
            mapping[city] = province
    return mapping


# 导出省份映射供其他模块使用
CITY_PROVINCE_MAP = build_city_province_map()


class WeatherSpider(scrapy.Spider):
    """全国天气爬虫 — 数据源: wttr.in"""

    name = "weather"
    allowed_domains = ["wttr.in"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.all_cities = build_city_list()
        self.stats = {"total": len(self.all_cities), "success": 0, "failed": 0}
        self.logger.info(f"爬虫初始化完成，共 {self.stats['total']} 个城市")

    def start_requests(self):
        """生成所有城市的请求"""
        for city in self.all_cities:
            url = f"https://wttr.in/{city}?format=j1&lang=zh"
            yield scrapy.Request(
                url=url,
                callback=self.parse,
                meta={"city": city, "retry_count": 0},
                errback=self.errback_handler,
                dont_filter=False,
            )

    def errback_handler(self, failure):
        """请求失败处理 — 仅记录日志，重试由 RetryMiddleware 处理"""
        city = failure.request.meta["city"]
        self.logger.warning(f"{city} 请求失败: {failure.value}")
        self.stats["failed"] += 1

    def parse(self, response):
        """解析 wttr.in 返回的 JSON 天气数据"""
        city = response.meta["city"]
        self.logger.info(f"正在解析 {city}")

        try:
            data = response.json()
        except Exception as e:
            self.logger.warning(f"{city} JSON解析失败: {e}")
            self.stats["failed"] += 1
            return

        weather_days = data.get("weather", [])
        current_condition = data.get("current_condition", [{}])[0]

        for day_idx, day_data in enumerate(weather_days):
            item = WeatherItem()
            item["city"] = city
            item["date"] = (datetime.now() + timedelta(days=day_idx)).strftime("%Y-%m-%d")
            item["source_url"] = response.url
            # 自动匹配省份
            item["province"] = CITY_PROVINCE_MAP.get(city, "")

            # 1. 温度
            item["max_temp"] = day_data.get("maxtempC", current_condition.get("temp_C", ""))
            item["min_temp"] = day_data.get("mintempC", current_condition.get("temp_C", ""))

            # 2. 天气状况（多路径适配）
            weather_desc = (
                day_data.get("weatherDesc", [{}])[0].get("value", "")
                or day_data.get("hourly", [{}])[0].get("weatherDesc", [{}])[0].get("value", "")
                or current_condition.get("weatherDesc", [{}])[0].get("value", "")
            )
            item["weather"] = weather_desc.strip() if weather_desc else ""

            # 3. 风向
            wind_dir = (
                day_data.get("winddir16Point", current_condition.get("winddir16Point", ""))
                or day_data.get("winddir", current_condition.get("winddir", ""))
            )
            item["wind_dir"] = wind_dir

            # 4. 风力（风速 km/h）
            wind_level = (
                day_data.get("windspeedKmph", current_condition.get("windspeedKmph", ""))
                or day_data.get("windspeed", current_condition.get("windspeed", ""))
            )
            item["wind_level"] = wind_level

            if item["weather"] and item["max_temp"]:
                self.logger.info(f"{city} 第{day_idx+1}天: {item['weather']} {item['max_temp']}/{item['min_temp']}℃")
                self.stats["success"] += 1
                yield item
            else:
                self.logger.warning(f"{city} 第{day_idx+1}天无有效数据，跳过")

    def closed(self, reason):
        """爬虫关闭时输出统计信息"""
        self.logger.info(
            f"爬虫结束: 总计请求 {self.stats['total']} 城市, "
            f"成功 {self.stats['success']} 条记录, "
            f"失败 {self.stats['failed']} 城市"
        )
