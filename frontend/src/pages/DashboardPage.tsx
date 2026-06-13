import { useEffect, useState } from 'react';
import { Col, Row, Space, Button, message } from 'antd';
import { ReloadOutlined } from '@ant-design/icons';

import { StatsCards } from '../components/StatsCards';
import { LatencyCard } from '../components/LatencyCard';
import { TopMashinalarChart } from '../components/TopMashinalarChart';
import { UzbekistanMap } from '../components/UzbekistanMap';

import { monitoringApi, mashinalarApi } from '../api/endpoints';
import type { Summary, Latency, TopMashina, Mashina } from '../types';

export function DashboardPage() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [latency, setLatency] = useState<Latency | null>(null);
  const [top, setTop] = useState<TopMashina[]>([]);
  const [mashinalar, setMashinalar] = useState<Mashina[]>([]);
  const [loading, setLoading] = useState(true);
  const [autoRefresh, setAutoRefresh] = useState(true);

  const fetchAll = async () => {
    try {
      const [s, l, t, m] = await Promise.all([
        monitoringApi.summary(),
        monitoringApi.latency(),
        monitoringApi.topMashinalar(10),
        mashinalarApi.list(undefined, 0, 500),
      ]);
      setSummary(s);
      setLatency(l);
      setTop(t);
      setMashinalar(m);
    } catch (err) {
      message.error('Ma\'lumotlarni yuklashda xato');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAll();
  }, []);

  useEffect(() => {
    if (!autoRefresh) return;
    const id = setInterval(fetchAll, 10000); // har 10 soniyada
    return () => clearInterval(id);
  }, [autoRefresh]);

  return (
    <Space direction="vertical" size="large" style={{ width: '100%' }}>
      <Row justify="end">
        <Space>
          <Button
            type={autoRefresh ? 'primary' : 'default'}
            onClick={() => setAutoRefresh(!autoRefresh)}
          >
            Auto-yangilash: {autoRefresh ? 'YOQILGAN' : "O'CHIQ"}
          </Button>
          <Button icon={<ReloadOutlined />} onClick={fetchAll} loading={loading}>
            Yangilash
          </Button>
        </Space>
      </Row>

      <StatsCards summary={summary} latency={latency} loading={loading} />

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={8}>
          <LatencyCard latency={latency} loading={loading} />
        </Col>
        <Col xs={24} lg={16}>
          <TopMashinalarChart data={top} loading={loading} />
        </Col>
      </Row>

      <UzbekistanMap mashinalar={mashinalar} loading={loading} />
    </Space>
  );
}
