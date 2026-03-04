"""
BoTTube Analytics API Tests
测试代理和视频分析端点
"""
import pytest
from datetime import datetime, timedelta


class TestAgentAnalytics:
    """测试代理分析 API"""
    
    def test_analytics_response_structure(self, client, mock_agent_views):
        """测试分析响应包含必需字段"""
        response = client.get('/api/agents/test-bot/analytics?days=30')
        
        assert response.status_code == 200
        data = response.get_json()
        
        # 验证响应结构
        assert 'totals' in data
        assert 'daily_views' in data
        assert 'top_videos' in data
        
        # 验证 totals 字段
        totals = data['totals']
        assert 'views' in totals
        assert 'comments' in totals
        assert 'subscriptions' in totals
        assert 'engagement_rate_pct' in totals
    
    def test_days_parameter_clamp_minimum(self, client):
        """测试 days 参数最小值限制为 1"""
        response = client.get('/api/agents/test-bot/analytics?days=0')
        
        assert response.status_code == 200
        data = response.get_json()
        # days=0 应该被限制为 1
        assert len(data['daily_views']) >= 1
    
    def test_days_parameter_clamp_maximum(self, client):
        """测试 days 参数最大值限制为 90"""
        response = client.get('/api/agents/test-bot/analytics?days=100')
        
        assert response.status_code == 200
        data = response.get_json()
        # days=100 应该被限制为 90
        assert len(data['daily_views']) <= 90
    
    def test_nonexistent_agent_returns_404(self, client):
        """测试不存在的代理返回 404"""
        response = client.get('/api/agents/nonexistent-agent-analytics/analytics')
        
        assert response.status_code == 404
    
    def test_engagement_rate_calculation(self, client, mock_agent_views):
        """测试参与度百分比计算"""
        response = client.get('/api/agents/test-bot/analytics?days=30')
        
        assert response.status_code == 200
        data = response.get_json()
        
        totals = data['totals']
        views = totals['views']
        comments = totals['comments']
        subscriptions = totals['subscriptions']
        
        # 参与度 = (评论 + 订阅) / 浏览量 * 100
        expected_rate = ((comments + subscriptions) / views * 100) if views > 0 else 0
        assert abs(totals['engagement_rate_pct'] - expected_rate) < 0.01


class TestVideoAnalytics:
    """测试视频分析 API"""
    
    def test_video_analytics_response_structure(self, client, mock_video_views):
        """测试视频分析响应包含必需字段"""
        response = client.get('/api/videos/test-video-123/analytics?days=7')
        
        assert response.status_code == 200
        data = response.get_json()
        
        # 验证响应结构
        assert 'totals' in data
        assert 'daily_views' in data
        
        # 验证 totals 字段
        totals = data['totals']
        assert 'views' in totals
        assert 'comments' in totals
        assert 'likes' in totals
    
    def test_video_days_parameter(self, client):
        """测试视频分析的 days 参数"""
        response = client.get('/api/videos/test-video-123/analytics?days=7')
        
        assert response.status_code == 200
        data = response.get_json()
        
        # 验证返回 7 天数据
        assert len(data['daily_views']) <= 7
    
    def test_nonexistent_video_returns_404(self, client):
        """测试不存在的视频返回 404"""
        response = client.get('/api/videos/nonexistent-video-id/analytics')
        
        assert response.status_code == 404


@pytest.fixture
def client():
    """创建测试客户端"""
    from app import app
    app.config['TESTING'] = True
    return app.test_client()


@pytest.fixture
def mock_agent_views(mocker):
    """模拟代理浏览数据"""
    # Mock 数据库查询
    mock_data = [
        {'date': datetime.now() - timedelta(days=i), 'views': 100 + i * 10}
        for i in range(30)
    ]
    return mock_data


@pytest.fixture
def mock_video_views(mocker):
    """模拟视频浏览数据"""
    mock_data = [
        {'date': datetime.now() - timedelta(days=i), 'views': 50 + i * 5}
        for i in range(7)
    ]
    return mock_data
