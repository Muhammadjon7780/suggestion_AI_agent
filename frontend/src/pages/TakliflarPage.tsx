import { useEffect, useState } from 'react';
import { Table, Button, Space, Tag, message, InputNumber, Form } from 'antd';
import { ReloadOutlined } from '@ant-design/icons';
import dayjs from 'dayjs';

import { takliflarApi } from '../api/endpoints';
import type { AgentTaklif } from '../types';

export function TakliflarPage() {
  const [data, setData] = useState<AgentTaklif[]>([]);
  const [loading, setLoading] = useState(false);
  const [filter, setFilter] = useState<{ zapros_id?: number; mashina_id?: number }>({});

  const fetchData = async () => {
    setLoading(true);
    try {
      const r = await takliflarApi.list({ ...filter, limit: 500 });
      setData(r);
    } catch {
      message.error('Yuklab bo\'lmadi');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const columns = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 70 },
    { title: 'Zapros ID', dataIndex: 'zapros_id', key: 'zid', width: 100 },
    { title: 'Mashina ID', dataIndex: 'mashina_id', key: 'mid', width: 110 },
    {
      title: 'Rank',
      dataIndex: 'rank',
      key: 'rank',
      width: 80,
      render: (v: number) => (
        <Tag color={v === 1 ? 'gold' : v === 2 ? 'blue' : 'default'}>#{v}</Tag>
      ),
    },
    {
      title: 'Masofa (km)',
      dataIndex: 'masofa_km',
      key: 'd',
      render: (v: number | null) => (v == null ? '—' : v.toFixed(2)),
    },
    {
      title: 'Javob vaqti (s)',
      key: 'lat',
      render: (_: unknown, t: AgentTaklif) => {
        const diff = (new Date(t.agent_taklif_bergan_vaqti).getTime()
          - new Date(t.zapros_yaratilgan_vaqti).getTime()) / 1000;
        const color = diff < 1 ? '#52c41a' : diff < 5 ? '#fa8c16' : '#fa541c';
        return <span style={{ color, fontWeight: 500 }}>{diff.toFixed(3)}</span>;
      },
    },
    {
      title: 'Yaratilgan',
      dataIndex: 'created_at',
      key: 'created',
      render: (v: string) => dayjs(v).format('YYYY-MM-DD HH:mm:ss'),
    },
  ];

  return (
    <>
      <Space style={{ marginBottom: 16 }} wrap>
        <Form layout="inline">
          <Form.Item label="Zapros ID">
            <InputNumber
              placeholder="filter"
              value={filter.zapros_id}
              onChange={(v) => setFilter({ ...filter, zapros_id: v ?? undefined })}
            />
          </Form.Item>
          <Form.Item label="Mashina ID">
            <InputNumber
              placeholder="filter"
              value={filter.mashina_id}
              onChange={(v) => setFilter({ ...filter, mashina_id: v ?? undefined })}
            />
          </Form.Item>
        </Form>
        <Button type="primary" icon={<ReloadOutlined />} onClick={fetchData}>
          Qidirish
        </Button>
        <Button onClick={() => { setFilter({}); setTimeout(fetchData, 0); }}>
          Tozalash
        </Button>
      </Space>

      <Table
        rowKey="id"
        columns={columns}
        dataSource={data}
        loading={loading}
        pagination={{ pageSize: 30 }}
      />
    </>
  );
}
