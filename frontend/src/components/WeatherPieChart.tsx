import ReactEChartsCore from 'echarts-for-react';

interface Props {
  data: Record<string, number>;
  height?: number;
}

export default function WeatherPieChart({ data, height = 300 }: Props) {
  const entries = Object.entries(data);
  if (entries.length === 0) {
    return <div style={{ textAlign: 'center', padding: 40, color: '#999' }}>暂无天气数据</div>;
  }

  const option = {
    tooltip: { trigger: 'item' as const, formatter: '{b}: {c} 天 ({d}%)' },
    series: [{
      type: 'pie' as const,
      radius: ['40%', '70%'],
      data: entries.map(([name, value]) => ({ name, value })),
      label: { show: true, formatter: '{b}\n{d}%' },
      emphasis: {
        label: { show: true, fontSize: 14, fontWeight: 'bold' as const },
      },
    }],
  };

  return <ReactEChartsCore option={option} style={{ height }} />;
}
