import { useState, useRef, useEffect } from 'react';
import { Card, Input, Button, Typography, Spin, Alert } from 'antd';
import { SendOutlined, RobotOutlined, UserOutlined, StopOutlined } from '@ant-design/icons';
import { useSSE } from '../hooks/useSSE';

const { Title, Text } = Typography;

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

export default function WeatherQA() {
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', content: '你好！我是天气助手，你可以问我天气相关的问题，例如："广州明天适合跑步吗？"、"北京这周气温趋势如何？"' },
  ]);
  const [input, setInput] = useState('');
  const bottomRef = useRef<HTMLDivElement>(null);
  const { answer, loading, ask, cancel } = useSSE();

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, answer]);

  // 当 answer 变化时实时更新最后一条消息（流式逐字效果）
  useEffect(() => {
    if (!answer) return;
    setMessages((prev) => {
      const next = [...prev];
      if (next.length > 0 && next[next.length - 1].role === 'assistant') {
        next[next.length - 1] = { role: 'assistant', content: answer };
      } else {
        next.push({ role: 'assistant', content: answer });
      }
      return next;
    });
  }, [answer]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const question = input.trim();
    setInput('');
    setMessages((m) => [...m, { role: 'user', content: question }]);

    await ask(question);
  };

  return (
    <div style={{ maxWidth: 800, margin: '0 auto' }}>
      <Title level={4} style={{ marginBottom: 16 }}>💬 天气问答</Title>
      <Alert
        message="输入自然语言问题，AI 将查询天气数据后回答"
        type="info"
        showIcon
        style={{ marginBottom: 16 }}
      />

      <Card style={{ minHeight: 400, display: 'flex', flexDirection: 'column' }}>
        <div style={{ flex: 1, overflowY: 'auto', marginBottom: 16, maxHeight: 480 }}>
          {messages.map((msg, idx) => (
            <div
              key={idx}
              style={{
                display: 'flex',
                justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
                marginBottom: 16,
              }}
            >
              <div
                style={{
                  maxWidth: '75%',
                  padding: '10px 16px',
                  borderRadius: 12,
                  background: msg.role === 'user' ? '#1677ff' : '#f0f0f0',
                  color: msg.role === 'user' ? '#fff' : '#333',
                }}
              >
                <div style={{ marginBottom: 4 }}>
                  {msg.role === 'user' ? <UserOutlined /> : <RobotOutlined />}
                  <Text style={{ marginLeft: 6, fontSize: 12, color: msg.role === 'user' ? '#fff' : '#999' }}>
                    {msg.role === 'user' ? '你' : 'AI'}
                  </Text>
                </div>
                <div style={{ whiteSpace: 'pre-wrap', lineHeight: 1.6 }}>{msg.content}</div>
              </div>
            </div>
          ))}

          {loading && !answer && (
            <div style={{ display: 'flex', justifyContent: 'flex-start', marginBottom: 16 }}>
              <div style={{ background: '#f0f0f0', borderRadius: 12, padding: '10px 16px' }}>
                <Spin size="small" /> <Text style={{ marginLeft: 8 }}>思考中...</Text>
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <div style={{ display: 'flex', gap: 8 }}>
          <Input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onPressEnter={handleSend}
            placeholder="例如：广州明天适合爬山吗？"
            disabled={loading}
            size="large"
          />
          {loading ? (
            <Button
              danger
              icon={<StopOutlined />}
              onClick={cancel}
              size="large"
            >
              停止
            </Button>
          ) : (
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={handleSend}
              size="large"
            >
              发送
            </Button>
          )}
        </div>
      </Card>
    </div>
  );
}
