import { Card, Empty } from 'antd';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import type { TopMashina } from '../types';

interface Props {
  data: TopMashina[];
  loading: boolean;
}

export function TopMashinalarChart({ data, loading }: Props) {
  return (
    <Card title="Eng ko'p tavsiya qilingan mashinalar" loading={loading}>
      {data.length === 0 ? (
        <Empty description="Hozircha ma'lumot yo'q" />
      ) : (
        <ResponsiveContainer width="100%" height={320}>
          <BarChart data={data} margin={{ top: 10, right: 20, left: 0, bottom: 50 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
            <XAxis
              dataKey="mashina_raqami"
              angle={-30}
              textAnchor="end"
              interval={0}
              height={60}
              tick={{ fontSize: 12 }}
            />
            <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
            <Tooltip
              contentStyle={{ borderRadius: 8, border: '1px solid #d9d9d9' }}
              labelStyle={{ fontWeight: 500 }}
            />
            <Bar dataKey="taklif_soni" fill="#1677ff" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      )}
    </Card>
  );
}
