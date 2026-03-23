import React from 'react'
import { Card, Table, Tag, Button, Space, Progress, Row, Col, Statistic } from 'antd'
import { TeamOutlined, PlusOutlined, ThunderboltOutlined } from '@ant-design/icons'

interface Fleet {
  id: string
  name: string
  leader: string
  members: number
  status: string
  healthScore: number
  currentTask?: string
  location: string
}

const mockFleets: Fleet[] = [
  {
    id: 'fleet_001',
    name: '运输编队-A',
    leader: 'NAV001',
    members: 3,
    status: 'ACTIVE',
    healthScore: 95,
    currentTask: 'TASK-20240323-001',
    location: 'A区仓库',
  },
  {
    id: 'fleet_002',
    name: '运输编队-B',
    leader: 'NAV002',
    members: 5,
    status: 'IDLE',
    healthScore: 88,
    location: 'B区停车场',
  },
]

export const FleetManage: React.FC = () => {
  const columns = [
    {
      title: '编队名称',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '领队',
      dataIndex: 'leader',
      key: 'leader',
    },
    {
      title: '成员数',
      dataIndex: 'members',
      key: 'members',
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => (
        <Tag color={status === 'ACTIVE' ? 'blue' : 'default'}>
          {status === 'ACTIVE' ? '执行中' : '空闲'}
        </Tag>
      ),
    },
    {
      title: '健康度',
      dataIndex: 'healthScore',
      key: 'healthScore',
      render: (score: number) => (
        <Progress
          percent={score}
          size="small"
          status={score > 80 ? 'success' : score > 60 ? 'normal' : 'exception'}
        />
      ),
    },
    {
      title: '当前任务',
      dataIndex: 'currentTask',
      key: 'currentTask',
      render: (task?: string) => task || '-',
    },
    {
      title: '位置',
      dataIndex: 'location',
      key: 'location',
    },
    {
      title: '操作',
      key: 'action',
      render: () => (
        <Space>
          <Button type="link">详情</Button>
          <Button type="link">解散</Button>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <h2>编队管理</h2>

      <Row gutter={16} style={{ marginTop: 16, marginBottom: 16 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="编队总数"
              value={12}
              prefix={<TeamOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="执行中"
              value={8}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="空闲"
              value={4}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="平均健康度"
              value={91}
              suffix="%"
              prefix={<ThunderboltOutlined />}
            />
          </Card>
        </Col>
      </Row>

      <Card
        extra={
          <Button type="primary" icon={<PlusOutlined />}>
            新建编队
          </Button>
        }
      >
        <Table dataSource={mockFleets} columns={columns} rowKey="id" />
      </Card>
    </div>
  )
}
