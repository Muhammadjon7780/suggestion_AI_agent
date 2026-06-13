import { useEffect, useState } from 'react';
import {
  Table, Button, Space, Modal, Form, Input, DatePicker, message, Popconfirm, Tag, Drawer, Descriptions,
} from 'antd';
import { PlusOutlined, ReloadOutlined, EyeOutlined, DeleteOutlined } from '@ant-design/icons';
import dayjs from 'dayjs';

import { zaproslarApi, takliflarApi } from '../api/endpoints';
import type { Zapros, AgentTaklif } from '../types';

export function ZaproslarPage() {
  const [data, setData] = useState<Zapros[]>([]);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [drawerZapros, setDrawerZapros] = useState<Zapros | null>(null);
  const [drawerTakliflar, setDrawerTakliflar] = useState<AgentTaklif[]>([]);
  const [form] = Form.useForm();

  const fetchData = async () => {
    setLoading(true);
    try {
      const r = await zaproslarApi.list(0, 200);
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

  const handleCreate = async () => {
    try {
      const values = await form.validateFields();
      await zaproslarApi.create({
        yuk_ortish_joyi: values.yuk_ortish_joyi,
        yuk_tushirish_joyi: values.yuk_tushirish_joyi,
        yuklash_sanasi: values.yuklash_sanasi.toISOString(),
      });
      message.success('Zapros yaratildi, agent ishga tushdi');
      form.resetFields();
      setModalOpen(false);
      fetchData();
    } catch (err: any) {
      if (err?.errorFields) return;
      message.error('Yaratishda xato');
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await zaproslarApi.remove(id);
      message.success("O'chirildi");
      fetchData();
    } catch {
      message.error("O'chirib bo'lmadi");
    }
  };

  const openDrawer = async (z: Zapros) => {
    setDrawerZapros(z);
    try {
      const t = await takliflarApi.list({ zapros_id: z.id });
      setDrawerTakliflar(t);
    } catch {
      setDrawerTakliflar([]);
    }
  };

  const columns = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 70 },
    { title: 'Yuk ortish', dataIndex: 'yuk_ortish_joyi', key: 'ortish' },
    { title: 'Yuk tushirish', dataIndex: 'yuk_tushirish_joyi', key: 'tushirish' },
    {
      title: 'Yuklash sanasi',
      dataIndex: 'yuklash_sanasi',
      key: 'sana',
      render: (v: string) => dayjs(v).format('YYYY-MM-DD'),
    },
    {
      title: 'Yaratilgan',
      dataIndex: 'created_at',
      key: 'created',
      render: (v: string) => dayjs(v).format('YYYY-MM-DD HH:mm:ss'),
    },
    {
      title: 'Amal',
      key: 'action',
      width: 180,
      render: (_: unknown, r: Zapros) => (
        <Space>
          <Button size="small" icon={<EyeOutlined />} onClick={() => openDrawer(r)}>
            Takliflar
          </Button>
          <Popconfirm title="O'chirilsinmi?" onConfirm={() => handleDelete(r.id)}>
            <Button size="small" danger icon={<DeleteOutlined />} />
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <>
      <Space style={{ marginBottom: 16 }}>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>
          Yangi zapros
        </Button>
        <Button icon={<ReloadOutlined />} onClick={fetchData}>
          Yangilash
        </Button>
      </Space>

      <Table
        rowKey="id"
        columns={columns}
        dataSource={data}
        loading={loading}
        pagination={{ pageSize: 20 }}
      />

      <Modal
        title="Yangi zapros yaratish"
        open={modalOpen}
        onOk={handleCreate}
        onCancel={() => setModalOpen(false)}
        okText="Yaratish"
        cancelText="Bekor qilish"
      >
        <Form form={form} layout="vertical" style={{ marginTop: 16 }}>
          <Form.Item
            label="Yuk ortish joyi"
            name="yuk_ortish_joyi"
            rules={[{ required: true, message: "Maydon to'ldirilishi shart" }]}
          >
            <Input placeholder="masalan: Toshkent" />
          </Form.Item>
          <Form.Item
            label="Yuk tushirish joyi"
            name="yuk_tushirish_joyi"
            rules={[{ required: true, message: "Maydon to'ldirilishi shart" }]}
          >
            <Input placeholder="masalan: Samarqand" />
          </Form.Item>
          <Form.Item
            label="Yuklash sanasi"
            name="yuklash_sanasi"
            rules={[{ required: true, message: 'Sana tanlang' }]}
          >
            <DatePicker style={{ width: '100%' }} />
          </Form.Item>
        </Form>
      </Modal>

      <Drawer
        title={drawerZapros ? `Zapros #${drawerZapros.id} — Agent takliflari` : ''}
        open={!!drawerZapros}
        onClose={() => setDrawerZapros(null)}
        width={520}
      >
        {drawerZapros && (
          <>
            <Descriptions column={1} bordered size="small" style={{ marginBottom: 16 }}>
              <Descriptions.Item label="Yuk ortish">{drawerZapros.yuk_ortish_joyi}</Descriptions.Item>
              <Descriptions.Item label="Yuk tushirish">{drawerZapros.yuk_tushirish_joyi}</Descriptions.Item>
              <Descriptions.Item label="Yaratilgan">
                {dayjs(drawerZapros.created_at).format('YYYY-MM-DD HH:mm:ss')}
              </Descriptions.Item>
            </Descriptions>

            {drawerTakliflar.length === 0 ? (
              <div style={{ color: '#8c8c8c' }}>Tavsiya yo'q (normalizatsiya yoki mashina topilmagan)</div>
            ) : (
              <Table
                size="small"
                rowKey="id"
                pagination={false}
                columns={[
                  { title: 'Rank', dataIndex: 'rank', key: 'rank', width: 60,
                    render: (v: number) => <Tag color="blue">#{v}</Tag> },
                  { title: 'Mashina ID', dataIndex: 'mashina_id', key: 'mid' },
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
                      return diff.toFixed(3);
                    },
                  },
                ]}
                dataSource={drawerTakliflar}
              />
            )}
          </>
        )}
      </Drawer>
    </>
  );
}
