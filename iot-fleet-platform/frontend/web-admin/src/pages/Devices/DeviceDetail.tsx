import React from 'react'
import { useParams } from 'react-router-dom'
import { Card, Descriptions, Tag, Button, Row, Col, Statistic } from 'antd'
import { RobotOutlined, EnvironmentOutlined, ThunderboltOutlined } from '@ant-design/icons'

export const DeviceDetail: React.FC = () => {
  const { sn } = useParams<{ sn: string }>()

  return (
    <div>
      <h2>设备详情 - {sn}</h2>

      <Row gutter={16} style={{ marginTop: 16 }}>
        <Col span={8}>
          <Card>
            <Statistic
              title="当前状态"
              value="在线"
              valueStyle={{ color: '#3f8600' }}
              prefix={<RobotOutlined />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="剩余电量"
              value={85}
              suffix="%"
              prefix={<ThunderboltOutlined />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="当前速度"
              value={1.5}
              suffix="m/s"
              prefix={<EnvironmentOutlined />}
            />
          </Card>
        </Col>
      </Row>

      <Card title="基本信息" style={{ marginTop: 16 }}>
        <Descriptions bordered>
          <Descriptions.Item label="序列号">{sn}</Descriptions.Item>
          <Descriptions.Item label="设备名称">跟随机器人-001</Descriptions.Item>
          <Descriptions.Item label="设备类型">FCU</Descriptions.Item>
          <Descriptions.Item label="硬件版本">v1.0</Descriptions.Item>
          <Descriptions.Item label="固件版本">v1.1</Descriptions.Item>
          <Descriptions.Item label="所属客户">示例科技有限公司</Descriptions.Item>
          <Descriptions.Item label="所属园区">上海园区-A区</Descriptions.Item>
          <Descriptions.Item label="绑定领航器">NAV001</Descriptions.Item>
          <Descriptions.Item label="激活时间">2026-03-20</Descriptions.Item>
        </Descriptions>
      </Card>

      <Card title="远程控制" style={{ marginTop: 16 }}>
        <Button type="primary" style={{ marginRight: 8 }}>锁定设备</Button>
        <Button style={{ marginRight: 8 }}>切换模式</Button>
        <Button danger>紧急停止</Button>
      </Card>
    </div>
  )
}
