"""API 路由测试"""


class TestHealth:
    """健康检查"""

    def test_health_check(self, client):
        resp = client.get("/api/v1/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


class TestWeatherRoutes:
    """天气查询 API"""

    def test_current_weather_missing_city(self, client):
        resp = client.get("/api/v1/weather/current")
        assert resp.status_code == 422  # 缺少参数

    def test_cities_endpoint(self, client):
        resp = client.get("/api/v1/weather/cities?keyword=广州")
        assert resp.status_code == 200
        assert "cities" in resp.json()


class TestDressingRoutes:
    """穿衣助手 API"""

    def test_dressing_endpoint(self, client):
        resp = client.post("/api/v1/dressing/advise", json={
            "city": "广州",
            "sensitivity": "正常",
            "activity": "通勤",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "summary" in data


class TestQARoutes:
    """问答 API"""

    def test_qa_endpoint(self, client):
        resp = client.post("/api/v1/qa/ask", json={
            "question": "广州明天天气怎么样？",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "answer" in data


class TestInsightRoutes:
    """趋势洞察 API"""

    def test_insight_endpoint(self, client):
        resp = client.post("/api/v1/insight/report", json={
            "city": "广州",
            "period": "week",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "report" in data
