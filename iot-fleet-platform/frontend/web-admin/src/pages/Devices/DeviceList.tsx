import React from 'react'
import { Table, Tag, Button, Space } from 'antd'
import { useNavigate } from 'react-router-dom'

interface Device {
  sn: string
  name: string
  type: string
  status: string
  battery?: number
  location?: string
  lastOnline: string
}

const mockDevices: Device[] = [
  {
    sn: 'FCU001',
    name: '跟随机器人-001',
    type: 'FCU',
    status: 'ONLINE',
    battery: 85,
    location: 'A区-1号仓库',
    lastOnline: '2026-03-23 10:00:00',
  },
  {
    sn: 'FCU002',
    name: '跟随机器人-002',
    type: 'FCU',
    status: 'ONLINE',
    battery: 72,
    location: 'A区-2号仓库',
    lastOnline: '2026-03-23 09:55:00',
  },
  {
    sn: 'NAV001',
    name: '领航器-001',
    type: 'NAV_MASTER',
    status: 'ONLINE',
    battery: 90,
    location: 'B区-装卸区',
    lastOnline: '2026-03-23 10:02:00',
  },
]

const statusMap: Record<string, { color: string; text: string }> = {
  ONLINE: { color: 'green', text: '在线' },
  OFFLINE: { color: 'default', text: '离线' },
  FAULT: { color: 'red', text: '故障' },
  MAINTENANCE: { color: 'orange', text: '维护中' },
}

export const DeviceList: React.FC = () => {
  const navigate = useNavigate()

  const columns = [
    {
      title: '序列号',
      dataIndex: 'sn',
      key: 'sn',
    },
    {
      title: '名称',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '类型',
      dataIndex: 'type',
      key: 'type',
      render: (type: string) => type === 'FCU' ? '跟随机器人' : '领航器',
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        const { color, text } = statusMap[status] || { color: 'default', text: status }
        return <Tag color={color}>{text}</Tag>
      },
    },
    {
      title: '电量',
      dataIndex: 'battery',
      key: 'battery',
      render: (battery?: number) => battery ? `${battery}%` : '-',
    },
    {
      title: '位置',
      dataIndex: 'location',
      key: 'location',
    },
    {
      title: '最后在线',
      dataIndex: 'lastOnline',
      key: 'lastOnline',
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: Device) => (
        <Space>
          <Button type="link" onClick={() => navigate(`/devices/${record.sn}`)}>
            详情
          </Button>
          <Button type="link">远程控制</Button>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <h2>设备管理</h2>
      <Table
        dataSource={mockDevices}
        columns={columns}
        rowKey="sn"
        style={{ marginTop: 16 }}
      />
    </div>
  )
}
