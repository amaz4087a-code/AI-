import { Layout as AntLayout, Menu } from 'antd';
import {
  DashboardOutlined,
  SkinOutlined,
  MessageOutlined,
  BarChartOutlined,
  FundOutlined,
} from '@ant-design/icons';
import { useNavigate, useLocation } from 'react-router-dom';
import type { ReactNode } from 'react';

const { Header, Sider, Content } = AntLayout;

const menuItems = [
  { key: '/', icon: <DashboardOutlined />, label: '天气总览' },
  { key: '/dressing', icon: <SkinOutlined />, label: '智能穿衣' },
  { key: '/qa', icon: <MessageOutlined />, label: '天气问答' },
  { key: '/insight', icon: <FundOutlined />, label: '趋势洞察' },
  { key: '/analysis', icon: <BarChartOutlined />, label: '数据分析' },
];

export default function Layout({ children }: { children: ReactNode }) {
  const navigate = useNavigate();
  const location = useLocation();

  return (
    <AntLayout style={{ minHeight: '100vh' }}>
      <Sider
        theme="light"
        width={200}
        collapsible
        breakpoint="lg"
        collapsedWidth={80}
        style={{
          borderRight: '1px solid #e8e8e8',
          boxShadow: '2px 0 8px rgba(0,0,0,0.06)',
        }}
      >
        <div
          style={{
            height: 64,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: 18,
            fontWeight: 700,
            color: '#1677ff',
            borderBottom: '1px solid #e8e8e8',
            cursor: 'pointer',
          }}
          onClick={() => navigate('/')}
        >
          ☁️ 天气智能
        </div>
        <Menu
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
          style={{ borderRight: 0, marginTop: 8 }}
        />
      </Sider>
      <AntLayout>
        <Header
          style={{
            background: '#fff',
            padding: '0 24px',
            borderBottom: '1px solid #e8e8e8',
            display: 'flex',
            alignItems: 'center',
            fontSize: 16,
            fontWeight: 600,
          }}
        >
          AI 智能天气服务平台
        </Header>
        <Content style={{ margin: 20, minHeight: 'calc(100vh - 104px)' }}>
          {children}
        </Content>
      </AntLayout>
    </AntLayout>
  );
}
