import { useState } from 'react';
import { Row, Col, Card, Spin, Alert, Typography, Button, Skeleton } from 'antd';
import { ReloadOutlined, CloudSyncOutlined } from '@ant-design/icons';
import CitySelector from '../components/CitySelector';
import WeatherCard from '../components/WeatherCard';
import { useWeather } from '../hooks/useWeather';
import { getLiveWeather } from '../api/weather';

const { Title } = Typography;

export default function Dashboard() {
  const [city, setCity] = useState('广州');
  const [liveMode, setLiveMode] = useState(false);
  const [liveData, setLiveData] = useState<any>(null);
  const [liveLoading, setLiveLoading] = useState(false);
  const { current, forecast, loading, error, refetch } = useWeather(city);

  const handleLiveRefresh = async () => {
    setLiveLoading(true);
    setLiveMode(true);
    try {
      const data = await getLiveWeather(city);
      setLiveData(data);
    } catch {
      setLiveMode(false);
    } finally {
      setLiveLoading(false);
    }
  };

  const handleDbRefresh = () => {
    setLiveMode(false);
    setLiveData(null);
    refetch();
  };

  const displayCurrent = liveData?.current ?? current;
  const displayForecast = liveData?.forecast ?? forecast;

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
        <Title level={4} style={{ margin: 0 }}>🌤 天气总览</Title>
        <div>
          {liveMode ? (
            <>
              <Button
                type="primary"
                icon={<CloudSyncOutlined />}
                onClick={handleLiveRefresh}
                loading={liveLoading}
                style={{ marginRight: 8 }}
              >
                实时刷新
              </Button>
              <Button onClick={handleDbRefresh}>切换数据库</Button>
            </>
          ) : (
            <Button
              icon={<ReloadOutlined />}
              onClick={handleLiveRefresh}
              loading={liveLoading}
            >
              实时获取
            </Button>
          )}
        </div>
      </div>
      <CitySelector value={city} onChange={(v) => { setCity(v); setLiveMode(false); setLiveData(null); }} />

      {liveMode && (
        <Alert message="当前为实时数据模式（从 wttr.in 直接获取）" type="success" showIcon style={{ marginTop: 16 }} closable onClose={() => { setLiveMode(false); setLiveData(null); }} />
      )}

      {error && <Alert message={error} type="error" showIcon style={{ marginTop: 16 }} />}

      {(loading || liveLoading) ? (
        <Card style={{ marginTop: 20 }}>
          <Skeleton active paragraph={{ rows: 2 }} />
          <Skeleton active paragraph={{ rows: 2 }} style={{ marginTop: 16 }} />
        </Card>
      ) : (
        <>
          {displayCurrent && (
            <div style={{ marginTop: 20 }}>
              <Title level={5}>{city} 当前天气</Title>
              <Row gutter={16}>
                <Col span={8}>
                  <WeatherCard data={displayCurrent} title="今日天气" />
                </Col>
              </Row>
            </div>
          )}

          {displayForecast && displayForecast.length > 0 && (
            <div style={{ marginTop: 24 }}>
              <Title level={5}>天气预报</Title>
              <Row gutter={16}>
                {displayForecast.map((day: any) => (
                  <Col span={8} key={day.date}>
                    <WeatherCard data={day} />
                  </Col>
                ))}
              </Row>
            </div>
          )}

          {!loading && !liveLoading && !displayCurrent && !error && (
            <Alert message="暂无该城市天气数据" type="info" showIcon style={{ marginTop: 16 }} />
          )}
        </>
      )}
    </div>
  );
}
