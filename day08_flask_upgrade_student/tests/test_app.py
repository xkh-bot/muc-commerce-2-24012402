import pytest
from app import app


@pytest.fixture
def client():
    """创建测试客户端"""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_health_api_no_login(client):
    """测试 /health 不需要登录"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["ok"] is True
    assert data["service"] == "day08-flask-upgrade"


def test_login_success(client):
    """测试登录成功"""
    response = client.post("/login", data={
        "username": "student",
        "password": "day07"
    }, follow_redirects=True)
    assert "登录成功" in response.get_data(as_text=True)


def test_metrics_api_requires_login(client):
    """测试未登录访问 /api/metrics 被重定向到登录"""
    response = client.get("/api/metrics")
    assert response.status_code == 302


def test_metrics_api_logged_in(client):
    """测试登录后访问 /api/metrics 返回正确的指标数据"""
    client.post("/login", data={
        "username": "student",
        "password": "day07"
    })

    response = client.get("/api/metrics")
    assert response.status_code == 200

    data = response.get_json()
    assert data["ok"] is True
    assert "metrics" in data
    assert len(data["metrics"]) == 4

    expected_labels = ["总用户数", "流失用户", "总体流失率", "平均订单数"]
    for metric in data["metrics"]:
        assert "label" in metric
        assert "value" in metric
        assert "note" in metric
        assert metric["label"] in expected_labels


def test_categories_api_all(client):
    """测试 /api/categories 返回全部数据"""
    client.post("/login", data={
        "username": "student",
        "password": "day07"
    })

    response = client.get("/api/categories")
    assert response.status_code == 200

    data = response.get_json()
    assert data["ok"] is True
    assert data["category"] == "全部"
    assert "rows" in data
    assert len(data["rows"]) == 5
    for row in data["rows"]:
        assert "偏好品类" in row
        assert "用户数" in row
        assert "流失率" in row
        assert "平均订单数" in row


def test_categories_api_filter(client):
    """测试 /api/categories?category=Fashion 返回筛选结果"""
    client.post("/login", data={
        "username": "student",
        "password": "day07"
    })

    response = client.get("/api/categories?category=Fashion")
    assert response.status_code == 200

    data = response.get_json()
    assert data["ok"] is True
    assert data["category"] == "Fashion"
    assert "rows" in data
    for row in data["rows"]:
        assert row["偏好品类"] == "Fashion"


def test_dashboard_page_logged_in(client):
    """测试登录后访问 /dashboard 页面"""
    client.post("/login", data={
        "username": "student",
        "password": "day07"
    })

    response = client.get("/dashboard")
    assert response.status_code == 200
    content = response.get_data(as_text=True)
    assert "电商用户行为数据看板" in content
    assert "总用户数" in content


def test_ask_api_logged_in(client):
    """测试登录后访问 /api/ask 问答接口"""
    client.post("/login", data={
        "username": "student",
        "password": "day07"
    })

    response = client.post("/api/ask", json={
        "question": "总用户数是多少？"
    })
    assert response.status_code == 200

    data = response.get_json()
    assert data["ok"] is True
    assert "answer" in data
    assert "5,630" in data["answer"] or "用户" in data["answer"]


def test_ask_api_no_question(client):
    """测试 /api/ask 不传问题返回 400 错误"""
    client.post("/login", data={
        "username": "student",
        "password": "day07"
    })

    response = client.post("/api/ask", json={})
    assert response.status_code == 400

    data = response.get_json()
    assert data["ok"] is False
    # ✅ 修复：检查 "answer" 字段（因为 app.py 返回的是 "answer"）
    assert "answer" in data
    assert "请输入一个与项目数据有关的问题。" in data["answer"]