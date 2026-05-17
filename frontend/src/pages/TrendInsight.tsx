import { useState, useEffect } from 'react';
import { Card, Row, Col, Button, Radio, Typography, Spin, Alert, Tag, Skeleton } from 'antd';
import { RobotOutlined, ThunderboltOutlined } from '@ant-design/icons';
import CitySelector from '../components/CitySelector';
import TemperatureChart from '../components/TemperatureChart';
import WeatherPieChart from '../components/WeatherPieChart';
import { getInsightStats, getInsightReport } from '../api/insight';
import type { InsightStatsResponse, InsightResponse } from '../types';

const { Title, Text } = Typography;

export default function TrendInsight() {
  const [city, setCity] = useState('广州');
  const [period, setPeriod] = useState('week');
  const [statsData, setStatsData] = useState<InsightStatsResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [reportResult, setReportResult] = useState<InsightResponse | null>(null);
  const [reportLoading, setReportLoading] = useState(false);

  useEffect(() => {
    if (!city) return;
    let cancelled = false;
    setLoading(true);
    setReportResult(null);
    getInsightStats(city, period)
      .then((res) => { if (!cancelled) setStatsData(res); })
      .catch(() => { if (!cancelled) setStatsData(null); })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [city, period]);

  const stats = statsData?.stats;
  const records = statsData?.records ?? [];

  const weatherDist = stats?.weather_distribution ?? {};

  const handleGenerateReport = async () => {
    setReportLoading(true);
    try {
      const res = await getInsightReport({ city, period });
      setReportResult(res);
    } catch {
      setReportResult({
        city, period,
        report: '生成报告失败，请稍后重试',
        stats: {},
      });
    } finally {
      setReportLoading(false);
    }
  };

  const trendColor = stats?.temp_trend === '上升' ? '#ff4d4f'
    : stats?.temp_trend === '下降' ? '#1677ff'
    : '#52c41a';

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <Title level={4} style={{ margin: 0 }}>📊 趋势洞察</Title>
        <Text type="secondary">分析城市历史天气数据（7天/30天）的温度变化趋势、天气分布和异常情况</Text>
      </div>

      <Card style={{ marginBottom: 20 }}>
        <Row gutter={16} align="middle">
          <Col>
            <Text strong>城市:</Text>
            <CitySelector value={city} onChange={setCity} showHot={false} style={{ width: 200 }} />
          </Col>
          <Col>
            <Text strong>时间段:</Text>
            <Radio.Group
              value={period}
              onChange={(e) => setPeriod(e.target.value)}
              style={{ marginLeft: 8 }}
            >
              <Radio.Button value="week">近7天</Radio.Button>
              <Radio.Button value="month">近30天</Radio.Button>
            </Radio.Group>
          </Col>
          <Col>
            <Button
              icon={<RobotOutlined />}
              onClick={handleGenerateReport}
              loading={reportLoading}
            >
              生成 AI 报告
            </Button>
          </Col>
        </Row>
      </Card>

      {loading ? (
        <Card style={{ marginTop: 20 }}>
          <Row gutter={16}>
            {[1,2,3,4,5].map(i => <Col span={4} key={i}><Skeleton active paragraph={{ rows: 2 }} /></Col>)}
          </Row>
          <Row gutter={16} style={{ marginTop: 20 }}>
            <Col span={14}><Skeleton active paragraph={{ rows: 6 }} /></Col>
            <Col span={10}><Skeleton active paragraph={{ rows: 6 }} /></Col>
          </Row>
        </Card>
      ) : (
        <>
        {stats && Object.keys(stats).length > 0 && (
          <>
            {/* 统计卡片 */}
            <Row gutter={16} style={{ marginBottom: 20 }}>
              <Col span={4}>
                <Card size="small" style={{ textAlign: 'center' }}>
                  <Text type="secondary">数据天数</Text>
                  <div style={{ fontSize: 24, fontWeight: 700 }}>{stats.days_count ?? '—'}</div>
                </Card>
              </Col>
              <Col span={5}>
                <Card size="small" style={{ textAlign: 'center' }}>
                  <Text type="secondary">平均最高温</Text>
                  <div style={{ fontSize: 24, fontWeight: 700, color: '#ff4d4f' }}>
                    {stats.avg_max_temp ?? '—'}°C
                  </div>
                </Card>
              </Col>
              <Col span={5}>
                <Card size="small" style={{ textAlign: 'center' }}>
                  <Text type="secondary">平均最低温</Text>
                  <div style={{ fontSize: 24, fontWeight: 700, color: '#1677ff' }}>
                    {stats.avg_min_temp ?? '—'}°C
                  </div>
                </Card>
              </Col>
              <Col span={5}>
                <Card size="small" style={{ textAlign: 'center' }}>
                  <Text type="secondary">最高温记录</Text>
                  <div style={{ fontSize: 24, fontWeight: 700, color: '#ff4d4f' }}>
                    {stats.max_temp_record?.value ?? '—'}°C
                  </div>
                  <Text type="secondary" style={{ fontSize: 12 }}>
                    {stats.max_temp_record?.date ?? ''}
                  </Text>
                </Card>
              </Col>
              <Col span={5}>
                <Card size="small" style={{ textAlign: 'center' }}>
                  <Text type="secondary">温度趋势</Text>
                  <div style={{ fontSize: 24, fontWeight: 700, color: trendColor }}>
                    {stats.temp_trend ?? '—'}
                  </div>
                  <Text type="secondary" style={{ fontSize: 12 }}>
                    常见天气: {stats.dominant_weather ?? '—'}
                  </Text>
                </Card>
              </Col>
            </Row>

            {/* 异常天气预警 */}
            {stats.abnormal_days?.length > 0 && (
              <Alert
                type="warning"
                showIcon
                icon={<ThunderboltOutlined />}
                message="异常天气预警"
                description={stats.abnormal_days.map((d) => `${d.date}: ${d.reason}`).join('; ')}
                style={{ marginBottom: 20 }}
                closable
              />
            )}

            {/* 图表 */}
            <Row gutter={16} style={{ marginBottom: 20 }}>
              <Col span={14}>
                <Card title="🌡️ 温度趋势">
                  <TemperatureChart records={records} showLegend height={320} />
                </Card>
              </Col>
              <Col span={10}>
                <Card title="☁️ 天气分布">
                  <WeatherPieChart data={weatherDist} height={320} />
                </Card>
              </Col>
            </Row>
          </>
        )}

        {!loading && !statsData && (
          <Alert message="暂无该城市天气数据" type="info" showIcon style={{ marginTop: 16 }} />
        )}

        {statsData?.message && (
          <Alert message={statsData.message} type="info" showIcon style={{ marginTop: 16 }} />
        )}
      </>
      )}

      {/* AI 报告区域 */}
      {reportResult && !loading && (
        <Card
          title={
            <span>
              <RobotOutlined style={{ marginRight: 8 }} />
              AI 趋势报告
            </span>
          }
          style={{ marginTop: 20 }}
          extra={
            <Tag color="purple">由 AI 生成</Tag>
          }
        >
          <div
            style={{ lineHeight: 1.8, fontSize: 15 }}
            dangerouslySetInnerHTML={{ __html: reportResult.report.replace(/\n/g, '<br/>') }}
          />
        </Card>
      )}
    </div>
  );
}
