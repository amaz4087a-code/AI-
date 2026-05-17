import { useState, useEffect, useCallback } from 'react';
import { searchCities } from '../api/weather';

export function useCityList() {
  const [cities, setCities] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);

  const search = useCallback(async (keyword: string) => {
    setLoading(true);
    try {
      const res = await searchCities(keyword);
      setCities(res.cities);
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    search('');
  }, [search]);

  return { cities, loading, search };
}

/** 热门城市列表 */
export const HOT_CITIES = [
  '北京', '上海', '广州', '深圳', '杭州', '成都', '武汉', '西安',
  '南京', '重庆', '长沙', '青岛', '厦门', '昆明', '哈尔滨', '乌鲁木齐',
];
