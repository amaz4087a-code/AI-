import { Card, Descriptions, Tag } from 'antd';
import type { WeatherData } from '../types';

interface Props {
  data: WeatherData;
  title?: string;
}

const weatherColors: Record<string, string> = {
  '晴': '#faad14',
  '多云': '#1677ff',
  '阴': '#999',
  '雨': '#1677ff',
  '雪': '#bae7ff',
};

function getWeatherColor(weather: string): string {
  for (const [key, color] of Object.entries(weatherColors)) {
    if (weather.includes(key)) return color;
  }
  return '#666';
}

export default function WeatherCard({ data, title }: Props) {
  return (
    <Card
      title={
        title || (
          <span>
            ☁️ {data.date}
          </span>
        )
      }
      size="small"
      style={{ minWidth: 240 }}
    >
      <div style={{ textAlign: 'center', marginBottom: 12 }}>
        <Tag color={getWeatherColor(data.weather)} style={{ fontSize: 14, padding: '2px 12px' }}>
          {data.weather}
        </Tag>
      </div>
      <Descriptions column={1} size="small">
        <Descriptions.Item label="🌡️ 最高温">
          <span style={{ color: '#ff4d4f', fontWeight: 600, fontSize: 18 }}>
            {data.max_temp}°C
          </span>
        </Descriptions.Item>
        <Descriptions.Item label="🌡️ 最低温">
          <span style={{ color: '#1677ff', fontWeight: 600, fontSize: 18 }}>
            {data.min_temp}°C
          </span>
        </Descriptions.Item>
        <Descriptions.Item label="🧭 风向">
          {data.wind_dir}
        </Descriptions.Item>
        <Descriptions.Item label="💨 风力">
          {data.wind_level} km/h
        </Descriptions.Item>
      </Descriptions>
    </Card>
  );
}
