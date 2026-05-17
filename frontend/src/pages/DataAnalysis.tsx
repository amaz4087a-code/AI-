import { useState, useEffect } from 'react';
import { Card, Row, Col, Typography, Spin, Table, Alert, Skeleton } from 'antd';
import TemperatureChart from '../components/TemperatureChart';
import WeatherPieChart from '../components/WeatherPieChart';
import CitySelector from '../components/CitySelector';
import { getCurrentWeather, getForecast } from '../api/weather';
import type { WeatherData } from '../types';

const { Title, Text } = Typography;

export default function DataAnalysis() {
  const [city, setCity] = useState('广州');
  const [forecast, setForecast] = useState<WeatherData[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!city) return;
    setLoading(true);
    setError(null);
    Promise.all([getForecast(city, 7), getCurrentWeather(city)])
      .then(([f]) => setForecast(f.data))
      .catch(() => setError('获取预报数据失败，请检查城市名称或网络连接'))
      .finally(() => setLoading(false));
  }, [city]);

  // 天气分布统计
  const weatherCount: Record<string, number> = {};
  forecast.forEach((d) => {
    const w = d.weather;
    weatherCount[w] = (weatherCount[w] || 0) + 1;
  });

  const columns = [
    { title: '日期', dataIndex: 'date', key: 'date' },
    { title: '天气', dataIndex: 'weather', key: 'weather' },
    { title: '最高温 (°C)', dataIndex: 'max_temp', key: 'max_temp', sorter: (a: any, b: any) => Number(a.max_temp) - Number(b.max_temp) },
    { title: '最低温 (°C)', dataIndex: 'min_temp', key: 'min_temp' },
    { title: '风向', dataIndex: 'wind_dir', key: 'wind_dir' },
    { title: '风力 (km/h)', dataIndex: 'wind_level', key: 'wind_level' },
  ];

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <Title level={4} style={{ margin: 0 }}>📈 数据分析</Title>
        <Text type="secondary">展示城市未来 7 天预报的温度趋势、天气分布和详细数据</Text>
      </div>
      <CitySelector value={city} onChange={setCity} />

      {error && <Alert message={error} type="error" showIcon style={{ marginTop: 16 }} closable onClose={() => setError(null)} />}

      {loading ? (
        <Card style={{ marginTop: 20 }}>
          <Skeleton active paragraph={{ rows: 1 }} />
          <Row gutter={16} style={{ marginTop: 16 }}>
            <Col span={14}><Skeleton active paragraph={{ rows: 6 }} /></Col>
            <Col span={10}><Skeleton active paragraph={{ rows: 6 }} /></Col>
          </Row>
        </Card>
      ) : (
        <>
        {!error && forecast.length > 0 && (
          <>
            <Row gutter={16} style={{ marginTop: 20 }}>
              <Col span={14}>
                <Card title="🌡️ 温度趋势">
                  <TemperatureChart records={forecast} height={300} />
                </Card>
              </Col>
              <Col span={10}>
                <Card title="☁️ 天气分布">
                  <WeatherPieChart data={weatherCount} height={300} />
                </Card>
              </Col>
            </Row>

            <Card title="📋 详细数据" style={{ marginTop: 20 }}>
              <Table
                dataSource={forecast.map((d, i) => ({ ...d, key: i }))}
                columns={columns}
                pagination={false}
                size="small"
              />
            </Card>
          </>
        )}
      </>
      )}
    </div>
  );
}
