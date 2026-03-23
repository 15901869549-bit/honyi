import React from 'react'
import { Card, Table, Tag, Button, Badge, Tabs, Row, Col, Statistic } from 'antd'
import { BellOutlined, CheckCircleOutlined, WarningOutlined, CloseCircleOutlined } from '@ant-design/icons'

interface Alert {
  id: string
  deviceSn: string
  deviceName: string
  level: 'CRITICAL' | 'ERROR' | 'WARNING' | 'INFO'
  code: string
  message: string
  status: 'active' | 'acknowledged' | 'resolved'
  createdAt: string
  duration?: string
}

const mockAlerts: Alert[] = [
  {
    id: 'ALT001',
    deviceSn: 'FCU003',
    deviceName: '跟随机器人-003',
    level: 'WARNING',
    code: 'LOW_BATTERY',
    message: '设备电量低于20%',
    status: 'active',
    createdAt: '2026-03-23 10:05:23',
    duration: '15分钟',
  },
  {
    id: 'ALT002',
    deviceSn: 'FCU002',
    deviceName: '跟随机器人-002',
    level: 'ERROR',
    code: 'MOTOR_OVERHEAT',
    message: '电机温度超过80°C',
    status: 'acknowledged',
    createdAt: '2026-03-23 09:30:15',
    duration: '50分钟',
  },
  {
    id: 'ALT003',
    deviceSn: 'FCU001',
    deviceName: '跟随机器人-001',
    level: 'INFO',
    code: 'FORMATION_DEVIATION',
    message: '队形偏差超过阈值',
    status: 'resolved',
    createdAt: '2026-03-23 08:15:00',
  },
]

const levelColors: Record<string, string> = {
  CRITICAL: 'red',
  ERROR: 'orange',
  WARNING: 'gold',
  INFO: 'blue',
}

const levelLabels: Record<string, string> = {
  CRITICAL: '严重',
  ERROR: '错误',
  WARNING: '警告',
  INFO: '提示',
}

const statusLabels: Record<string, { text: string; color: string }> = {
  active: { text: '未处理', color: 'red' },
  acknowledged: { text: '已确认', color: 'orange' },
  resolved: { text: '已解决', color: 'green' },
}

export const AlertCenter: React.FC = () => {
  const columns = [
    {
      title: '告警ID',
      dataIndex: 'id',
      key: 'id',
      width: 100,
    },
    {
      title: '设备',
      key: 'device',
      render: (_: any, record: Alert) => (
        <div>
          <div>{record.deviceName}</div>
          <div style={{ fontSize: 12, color: '#999' }}>{record.deviceSn}</div>
        </div>
      ),
    },
    {
      title: '级别',
      dataIndex: 'level',
      key: 'level',
      width: 100,
      render: (level: string) => (
        <Tag color={levelColors[level]}>{levelLabels[level]}</Tag>
      ),
    },
    {
      title: '告警内容',
      key: 'content',
      render: (_: any, record: Alert) => (
        <div>
          <div style={{ fontWeight: 500 }}>{record.message}</div>
          <div style={{ fontSize: 12, color: '#999' }}>代码: {record.code}</div>
        </div>
      ),
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: string) => (
        <Badge
          status={status === 'active' ? 'error' : status === 'acknowledged' ? 'warning' : 'success'}
          text={statusLabels[status].text}
        />
      ),
    },
    {
      title: '时间',
      key: 'time',
      render: (_: any, record: Alert) => (
        <div>
          <div>{record.createdAt}</div>
          {record.duration && (
            <div style={{ fontSize: 12, color: '#999' }}>持续: {record.duration}</div>
          )}
        </div>
      ),
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      render: (_: any, record: Alert) => (
        <Button.Group size="small">
          {record.status === 'active' && (
            <Button>确认</Button>
          )}
          {record.status !== 'resolved' && (
            <Button type="primary">解决</Button>
          )}
        </Button.Group>
      ),
    },
  ]

  return (
    <div>
      <h2>告警中心</h2>

      <Row gutter={16} style={{ marginTop: 16, marginBottom: 16 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="未处理告警"
              value={5}
              valueStyle={{ color: '#cf1322' }}
              prefix={<BellOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="严重告警"
              value={0}
              valueStyle={{ color: '#cf1322' }}
              prefix={<CloseCircleOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="错误告警"
              value={2}
              valueStyle={{ color: '#fa8c16' }}
              prefix={<WarningOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="今日已解决"
              value={12}
              valueStyle={{ color: '#52c41a' }}
              prefix={<CheckCircleOutlined />}
            />
          </Card>
        </Col>
      </Row>

      <Card>
        <Tabs
          items={[
            {
              key: 'active',
              label: '未处理',
              children: (
                <Table
                  dataSource={mockAlerts.filter(a => a.status === 'active')}
                  columns={columns}
                  rowKey="id"
                />
              ),
            },
            {
              key: 'all',
              label: '全部告警',
              children: (
                <Table
                  dataSource={mockAlerts}
                  columns={columns}
                  rowKey="id"
                />
              ),
            },
            {
              key: 'rules',
              label: '告警规则',
              children: (
                <div style={{ padding: 40, textAlign: 'center', color: '#999' }}>
                  告警规则配置占位
                </div>
              ),
            },
          ]}
        />
      </Card>
    </div>
  )
}
