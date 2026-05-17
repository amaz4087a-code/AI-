import ReactEChartsCore from 'echarts-for-react';

interface Props {
  records: Array<{ date: string; max_temp: string; min_temp: string }>;
  showLegend?: boolean;
  height?: number;
}

export default function TemperatureChart({ records, showLegend = false, height = 300 }: Props) {
  if (records.length === 0) {
    return <div style={{ textAlign: 'center', padding: 40, color: '#999' }}>暂无温度数据</div>;
  }

  const option = {
    tooltip: { trigger: 'axis' as const },
    legend: showLegend ? { data: ['最高温', '最低温'], bottom: 0 } : undefined,
    xAxis: { type: 'category' as const, data: records.map((d) => d.date.slice(5)) },
    yAxis: { type: 'value' as const, name: '温度 (°C)' },
    series: [
      {
        name: '最高温',
        type: 'line' as const,
        data: records.map((d) => Number(d.max_temp)),
        smooth: true,
        lineStyle: { color: '#ff4d4f', width: 3 },
        symbol: 'circle' as const,
        symbolSize: 8,
        areaStyle: { color: 'rgba(255,77,79,0.1)' },
      },
      {
        name: '最低温',
        type: 'line' as const,
        data: records.map((d) => Number(d.min_temp)),
        smooth: true,
        lineStyle: { color: '#1677ff', width: 3 },
        symbol: 'circle' as const,
        symbolSize: 8,
        areaStyle: { color: 'rgba(22,119,255,0.1)' },
      },
    ],
    grid: { top: 30, right: 20, bottom: showLegend ? 40 : 30, left: 50 },
  };

  return <ReactEChartsCore option={option} style={{ height }} />;
}
