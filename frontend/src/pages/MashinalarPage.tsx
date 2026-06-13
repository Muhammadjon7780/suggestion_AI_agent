import { useEffect, useState } from 'react';
import {
  Table, Button, Space, Modal, Form, Input, InputNumber, Select, message, Popconfirm, Tag,
} from 'antd';
import { PlusOutlined, ReloadOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons';

import { mashinalarApi } from '../api/endpoints';
import type { Mashina } from '../types';

export function MashinalarPage() {
  const [data, setData] = useState<Mashina[]>([]);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Mashina | null>(null);
  const [statusFilter, setStatusFilter] = useState<'bosh' | 'band' | undefined>(undefined);
  const [form] = Form.useForm();

  const fetchData = async () => {
    setLoading(true);
    try {
      const r = await mashinalarApi.list(statusFilter, 0, 500);
      setData(r);
    } catch {
      message.error('Yuklab bo\'lmadi');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [statusFilter]);

  const openCreate = () => {
    setEditing(null);
    form.resetFields();
    form.setFieldsValue({ status: 'bosh' });
    setModalOpen(true);
  };

  const openEdit = (m: Mashina) => {
    setEditing(m);
    form.setFieldsValue(m);
    setModalOpen(true);
  };

  const handleSave = async () => {
    try {
      const values = await form.validateFields();
      if (editing) {
        await mashinalarApi.update(editing.id, values);
        message.success('Yangilandi');
      } else {
        await mashinalarApi.create(values);
        message.success('Mashina qo\'shildi');
      }
      setModalOpen(false);
      fetchData();
    } catch (err: any) {
      if (err?.errorFields) return;
      message.error(err?.response?.data?.detail || 'Saqlanmadi');
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await mashinalarApi.remove(id);
      message.success("O'chirildi");
      fetchData();
    } catch {
      message.error("O'chirib bo'lmadi");
    }
  };

  const columns = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 60 },
    { title: 'Raqami', dataIndex: 'mashina_raqami', key: 'raqami', width: 130 },
    { title: 'Lokatsiya', dataIndex: 'joriy_lokatsiya', key: 'lok' },
    {
      title: 'Koordinata',
      key: 'coord',
      render: (_: unknown, r: Mashina) =>
        r.latitude != null && r.longitude != null
          ? `${r.latitude.toFixed(4)}, ${r.longitude.toFixed(4)}`
          : <span style={{ color: '#bfbfbf' }}>—</span>,
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (v: string) => (
        <Tag color={v === 'bosh' ? 'green' : 'orange'}>
          {v === 'bosh' ? "Bo'sh" : 'Band'}
        </Tag>
      ),
    },
    {
      title: 'Amal',
      key: 'action',
      width: 130,
      render: (_: unknown, r: Mashina) => (
        <Space>
          <Button size="small" icon={<EditOutlined />} onClick={() => openEdit(r)} />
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
        <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>
          Yangi mashina
        </Button>
        <Button icon={<ReloadOutlined />} onClick={fetchData}>
          Yangilash
        </Button>
        <Select
          placeholder="Status filter"
          style={{ width: 160 }}
          allowClear
          value={statusFilter}
          onChange={setStatusFilter}
          options={[
            { value: 'bosh', label: "Bo'sh" },
            { value: 'band', label: 'Band' },
          ]}
        />
      </Space>

      <Table
        rowKey="id"
        columns={columns}
        dataSource={data}
        loading={loading}
        pagination={{ pageSize: 20 }}
      />

      <Modal
        title={editing ? `Mashina #${editing.id} ni tahrirlash` : 'Yangi mashina'}
        open={modalOpen}
        onOk={handleSave}
        onCancel={() => setModalOpen(false)}
        okText="Saqlash"
        cancelText="Bekor qilish"
      >
        <Form form={form} layout="vertical" style={{ marginTop: 16 }}>
          <Form.Item
            label="Mashina raqami"
            name="mashina_raqami"
            rules={[{ required: true, message: "Maydon to'ldirilishi shart" }]}
          >
            <Input placeholder="01A123BC" />
          </Form.Item>
          <Form.Item
            label="Joriy lokatsiya (matn)"
            name="joriy_lokatsiya"
            rules={[{ required: true, message: "Maydon to'ldirilishi shart" }]}
            extra="Koordinata kiritilmasa, lug'atdan avtomatik aniqlanadi"
          >
            <Input placeholder="masalan: Toshkent yoki '41.31, 69.24'" />
          </Form.Item>
          <Space style={{ width: '100%' }} size="middle">
            <Form.Item label="Latitude" name="latitude" style={{ flex: 1 }}>
              <InputNumber style={{ width: '100%' }} step={0.0001} placeholder="ixtiyoriy" />
            </Form.Item>
            <Form.Item label="Longitude" name="longitude" style={{ flex: 1 }}>
              <InputNumber style={{ width: '100%' }} step={0.0001} placeholder="ixtiyoriy" />
            </Form.Item>
          </Space>
          <Form.Item label="Status" name="status" initialValue="bosh">
            <Select
              options={[
                { value: 'bosh', label: "Bo'sh" },
                { value: 'band', label: 'Band' },
              ]}
            />
          </Form.Item>
        </Form>
      </Modal>
    </>
  );
}
