import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import SmartDressing from './pages/SmartDressing';
import WeatherQA from './pages/WeatherQA';
import TrendInsight from './pages/TrendInsight';
import DataAnalysis from './pages/DataAnalysis';

const theme = {
  token: {
    colorPrimary: '#1677ff',
    borderRadius: 8,
  },
};

export default function App() {
  return (
    <ConfigProvider theme={theme}>
      <BrowserRouter>
        <Layout>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/dressing" element={<SmartDressing />} />
            <Route path="/qa" element={<WeatherQA />} />
            <Route path="/insight" element={<TrendInsight />} />
            <Route path="/analysis" element={<DataAnalysis />} />
          </Routes>
        </Layout>
      </BrowserRouter>
    </ConfigProvider>
  );
}
