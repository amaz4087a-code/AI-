import { useState } from 'react';
import {
  Card, Form, Select, Radio, Button, Row, Col, Descriptions, Tag, Alert, Spin, Typography, Space, Skeleton,
} from 'antd';
import { RobotOutlined } from '@ant-design/icons';
import CitySelector from '../components/CitySelector';
import { getDressingAdvise } from '../api/dressing';
import type { DressingResponse } from '../types';

const { Title, Text } = Typography;

export default function SmartDressing() {
  const [city, setCity] = useState('广州');
  const [sensitivity, setSensitivity] = useState('正常');
  const [activity, setActivity] = useState('通勤');
  const [gender, setGender] = useState('');
  const [result, setResult] = useState<DressingResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const handleAdvise = async () => {
    setLoading(true);
    try {
      const res = await getDressingAdvise({ city, sensitivity, activity, gender });
      setResult(res);
    } catch {
      setResult({
        upper: '', outer: '', lower: '', shoes: '', accessory: '',
        summary: '获取建议失败，请稍后重试', tips: [],
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <Title level={4} style={{ marginBottom: 16 }}>👔 智能穿衣助手</Title>

      <Row gutter={24}>
        <Col span={10}>
          <Card title="选择条件">
            <Space direction="vertical" style={{ width: '100%' }} size="middle">
              <div>
                <Text>选择城市</Text>
                <CitySelector value={city} onChange={setCity} showHot={false} style={{ width: '100%' }} />
              </div>
              <div>
                <Text>体质</Text>
                <Radio.Group
                  value={sensitivity}
                  onChange={(e) => setSensitivity(e.target.value)}
                  style={{ marginTop: 4, width: '100%' }}
                >
                  <Radio.Button value="怕冷">怕冷</Radio.Button>
                  <Radio.Button value="正常">正常</Radio.Button>
                  <Radio.Button value="怕热">怕热</Radio.Button>
                </Radio.Group>
              </div>
              <div>
                <Text>活动类型</Text>
                <Select
                  value={activity}
                  onChange={setActivity}
                  style={{ width: '100%', marginTop: 4 }}
                  options={[
                    { value: '通勤', label: '日常通勤' },
                    { value: '户外', label: '户外活动' },
                    { value: '运动', label: '运动健身' },
                    { value: '商务', label: '商务办公' },
                  ]}
                />
              </div>
              <div>
                <Text>性别（可选）</Text>
                <Radio.Group
                  value={gender}
                  onChange={(e) => setGender(e.target.value)}
                  style={{ marginTop: 4, width: '100%' }}
                >
                  <Radio.Button value="">不限</Radio.Button>
                  <Radio.Button value="男">男</Radio.Button>
                  <Radio.Button value="女">女</Radio.Button>
                </Radio.Group>
              </div>
              <Button
                type="primary"
                icon={<RobotOutlined />}
                onClick={handleAdvise}
                loading={loading}
                block
                size="large"
              >
                获取穿衣建议
              </Button>
            </Space>
          </Card>
        </Col>

        <Col span={14}>
          {loading && (
            <Card>
              <Skeleton active paragraph={{ rows: 4 }} />
            </Card>
          )}

          {result && !loading && (
            <Card title={<><RobotOutlined /> AI 穿衣建议</>}>
              <Alert
                type="info"
                message={result.summary}
                style={{ marginBottom: 16 }}
              />

              <Descriptions column={2} bordered size="small">
                <Descriptions.Item label="上衣">{result.upper || '—'}</Descriptions.Item>
                <Descriptions.Item label="外套">{result.outer || '—'}</Descriptions.Item>
                <Descriptions.Item label="下装">{result.lower || '—'}</Descriptions.Item>
                <Descriptions.Item label="鞋子">{result.shoes || '—'}</Descriptions.Item>
                <Descriptions.Item label="配饰" span={2}>{result.accessory || '—'}</Descriptions.Item>
              </Descriptions>

              {result.tips.length > 0 && (
                <div style={{ marginTop: 16 }}>
                  <Text strong>💡 小贴士</Text>
                  <ul style={{ marginTop: 8, paddingLeft: 20 }}>
                    {result.tips.map((tip, i) => (
                      <li key={i}><Text type="secondary">{tip}</Text></li>
                    ))}
                  </ul>
                </div>
              )}
            </Card>
          )}

          {!result && !loading && (
            <Card>
              <div style={{ textAlign: 'center', padding: 40, color: '#999' }}>
                <RobotOutlined style={{ fontSize: 48, marginBottom: 16 }} />
                <p>选择城市和偏好，点击获取 AI 穿衣建议</p>
              </div>
            </Card>
          )}
        </Col>
      </Row>
    </div>
  );
}
