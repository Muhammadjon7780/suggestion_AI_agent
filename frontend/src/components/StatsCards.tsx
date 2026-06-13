import { Card, Col, Row, Statistic } from 'antd';
import {
  FileTextOutlined,
  CarOutlined,
  CheckCircleOutlined,
  WarningOutlined,
  ThunderboltOutlined,
  AimOutlined,
} from '@ant-design/icons';
import type { Summary, Latency } from '../types';

interface Props {
  summary: Summary | null;
  latency: Latency | null;
  loading: boolean;
}

export function StatsCards({ summary, latency, loading }: Props) {
  return (
    <Row gutter={[16, 16]}>
      <Col xs={24} sm={12} md={8} lg={4}>
        <Card loading={loading}>
          <Statistic
            title="Jami zaproslar"
            value={summary?.zaproslar_jami ?? 0}
            prefix={<FileTextOutlined style={{ color: '#1677ff' }} />}
          />
        </Card>
      </Col>
      <Col xs={24} sm={12} md={8} lg={4}>
        <Card loading={loading}>
          <Statistic
            title="Jami mashinalar"
            value={summary?.mashinalar_jami ?? 0}
            prefix={<CarOutlined style={{ color: '#722ed1' }} />}
          />
        </Card>
      </Col>
      <Col xs={24} sm={12} md={8} lg={4}>
        <Card loading={loading}>
          <Statistic
            title="Bo'sh mashinalar"
            value={summary?.mashinalar_bosh ?? 0}
            valueStyle={{ color: '#52c41a' }}
            prefix={<CheckCircleOutlined />}
          />
        </Card>
      </Col>
      <Col xs={24} sm={12} md={8} lg={4}>
        <Card loading={loading}>
          <Statistic
            title="Matched zaproslar"
            value={summary?.matched_zaproslar ?? 0}
            valueStyle={{ color: '#13c2c2' }}
            prefix={<AimOutlined />}
          />
        </Card>
      </Col>
      <Col xs={24} sm={12} md={8} lg={4}>
        <Card loading={loading}>
          <Statistic
            title="Tavsiyasiz qolgan"
            value={summary?.unmatched_zaproslar ?? 0}
            valueStyle={{
              color: (summary?.unmatched_zaproslar ?? 0) > 0 ? '#fa541c' : '#8c8c8c',
            }}
            prefix={<WarningOutlined />}
          />
        </Card>
      </Col>
      <Col xs={24} sm={12} md={8} lg={4}>
        <Card loading={loading}>
          <Statistic
            title="O'rt. javob vaqti"
            value={latency?.avg_sec ?? 0}
            precision={3}
            suffix="s"
            valueStyle={{ color: '#fa8c16' }}
            prefix={<ThunderboltOutlined />}
          />
        </Card>
      </Col>
    </Row>
  );
}
