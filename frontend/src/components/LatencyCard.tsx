import { Card, Col, Empty, Row, Statistic } from 'antd';
import type { Latency } from '../types';

interface Props {
  latency: Latency | null;
  loading: boolean;
}

export function LatencyCard({ latency, loading }: Props) {
  const hasData = latency && latency.count > 0;

  return (
    <Card title="Agent javob vaqti (latency)" loading={loading}>
      {!hasData ? (
        <Empty description="Hozircha o'lchanmagan" />
      ) : (
        <Row gutter={16}>
          <Col span={8}>
            <Statistic
              title="Min"
              value={latency.min_sec ?? 0}
              precision={3}
              suffix="s"
              valueStyle={{ color: '#52c41a' }}
            />
          </Col>
          <Col span={8}>
            <Statistic
              title="O'rtacha"
              value={latency.avg_sec ?? 0}
              precision={3}
              suffix="s"
              valueStyle={{ color: '#1677ff' }}
            />
          </Col>
          <Col span={8}>
            <Statistic
              title="Max"
              value={latency.max_sec ?? 0}
              precision={3}
              suffix="s"
              valueStyle={{ color: '#fa541c' }}
            />
          </Col>
          <Col span={24} style={{ marginTop: 16, color: '#8c8c8c', fontSize: 13 }}>
            Jami o'lchovlar: <strong>{latency.count}</strong>
          </Col>
        </Row>
      )}
    </Card>
  );
}
