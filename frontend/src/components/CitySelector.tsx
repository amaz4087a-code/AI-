import { useState, useRef } from 'react';
import { Select, Space, Tag } from 'antd';
import { HOT_CITIES } from '../hooks/useCityList';

interface Props {
  value?: string;
  onChange?: (city: string) => void;
  placeholder?: string;
  style?: React.CSSProperties;
  showHot?: boolean;
}

export default function CitySelector({ value, onChange, placeholder = '搜索城市...', style, showHot = true }: Props) {
  const [options, setOptions] = useState<{ value: string; label: string }[]>([]);
  const debounceRef = useRef<ReturnType<typeof setTimeout>>();

  const handleSearch = (keyword: string) => {
    if (debounceRef.current) clearTimeout(debounceRef.current);
    if (!keyword) {
      setOptions([]);
      return;
    }
    debounceRef.current = setTimeout(async () => {
      try {
        const { searchCities } = await import('../api/weather');
        const res = await searchCities(keyword);
        setOptions(res.cities.map((c: string) => ({ value: c, label: c })));
      } catch {
        setOptions([]);
      }
    }, 300);
  };

  return (
    <div>
      <Select
        showSearch
        value={value}
        placeholder={placeholder}
        style={{ width: 240, ...style }}
        onChange={onChange}
        onSearch={handleSearch}
        filterOption={false}
        options={options}
        allowClear
      />
      {showHot && (
        <div style={{ marginTop: 8 }}>
          <span style={{ fontSize: 12, color: '#999', marginRight: 8 }}>热门:</span>
          <Space size={4} wrap>
            {HOT_CITIES.map((city) => (
              <Tag
                key={city}
                style={{ cursor: 'pointer' }}
                color={value === city ? 'blue' : 'default'}
                onClick={() => onChange?.(city)}
              >
                {city}
              </Tag>
            ))}
          </Space>
        </div>
      )}
    </div>
  );
}
