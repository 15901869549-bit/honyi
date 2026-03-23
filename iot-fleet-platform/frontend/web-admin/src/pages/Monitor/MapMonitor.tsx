import React, { useEffect, useRef, useState } from 'react'
import { Card, Switch, Button, Badge, List, Tag } from 'antd'
import { AimOutlined, ClusterOutlined, BellOutlined } from '@ant-design/icons'

// 模拟高德地图组件
const AMapContainer: React.FC = () => {
  const mapRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    // TODO: 集成高德地图 JS API
    // const initMap = async () => {
    //   const AMapLoader = await import('@amap/amap-jsapi-loader')
    //   const AMap = await AMapLoader.load({
    //     key: 'your_gaode_key',
    //     version: '2.0',
    //   })
    //   const map = new AMap.Map(mapRef.current, {
    //     zoom: 14,
    //     center: [121.4737, 31.2304],
    //   })
    // }
    // initMap()
  }, [])

  return (
    <div
      ref={mapRef}
      style={{
        width: '100%',
        height: '100%',
        background: '#f0f2f5',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <div style={{ textAlign: 'center', color: '#999' }}>
        <div style={{ fontSize: 48, marginBottom: 16 }}>🗺️</div>
        <div>高德地图组件占位</div>
        <div style={{ fontSize: 12, marginTop: 8 }}>
          中心位置: 121.4737, 31.2304 (上海)
        </div>
      </div>
    </div>
  )
}

const mockDevices = [
  { sn: 'FCU001', name: '机器人-001', status: 'online', battery: 85, lat: 31.2304, lng: 121.4737 },
  { sn: 'FCU002', name: '机器人-002', status: 'online', battery: 72, lat: 31.2314, lng: 121.4747 },
  { sn: 'FCU003', name: '机器人-003', status: 'warning', battery: 15, lat: 31.2294, lng: 121.4727 },
  { sn: 'NAV001', name: '领航器-001', status: 'online', battery: 90, lat: 31.2309, lng: 121.4742 },
]

const mockAlerts = [
  { id: '1', device: 'FCU003', message: '电量低于20%', level: 'warning', time: '10:05:23' },
  { id: '2', device: 'FCU001', message: '队形偏差过大', level: 'info', time: '09:58:12' },
]

export const MapMonitor: React.FC = () => {
  const [showFleets, setShowFleets] = useState(true)
  const [showHeatmap, setShowHeatmap] = useState(false)
  const [selectedDevice, setSelectedDevice] = useState<string | null>(null)

  return (
    <div style={{ height: 'calc(100vh - 140px)', display: 'flex', gap: 16 }}>
      {/* 左侧控制面板 */}
      <div style={{ width: 320, display: 'flex', flexDirection: 'column', gap: 16 }}>
        {/* 图层控制 */}
        <Card size="small" title="图层控制">
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
            <span>显示编队</span>
            <Switch checked={showFleets} onChange={setShowFleets} />
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
            <span>热力图</span>
            <Switch checked={showHeatmap} onChange={setShowHeatmap} />
          </div>
        </Card>

        {/* 设备列表 */}
        <Card
          size="small"
          title={
            <span>
              <AimOutlined /> 在线设备
            </span>
          }
          style={{ flex: 1, overflow: 'auto' }}
        >
          <List
            dataSource={mockDevices}
            renderItem={(device) => (
              <List.Item
                style={{
                  cursor: 'pointer',
                  background: selectedDevice === device.sn ? '#e6f7ff' : 'transparent',
                  padding: '8px',
                  borderRadius: '4px',
                }}
                onClick={() => setSelectedDevice(device.sn)}
              >
                <List.Item.Meta
                  title={
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <span>{device.name}</span>
                      <Badge
                        status={device.status === 'online' ? 'success' : 'warning'}
                        text={`${device.battery}%`}
                      />
                    </div>
                  }
                  description={
                    <div>
                      <Tag size="small">{device.sn}</Tag>
                      <span style={{ fontSize: 12, color: '#999' }}>
                        {device.lat.toFixed(4)}, {device.lng.toFixed(4)}
                      </span>
                    </div>
                  }
                />
              </List.Item>
            )}
          />
        </Card>

        {/* 实时告警 */}
        <Card
          size="small"
          title={
            <span>
              <BellOutlined /> 实时告警
            </span>
          }
        >
          <List
            dataSource={mockAlerts}
            renderItem={(alert) => (
              <List.Item style={{ padding: '8px 0' }}>
                <div>
                  <div style={{ fontSize: 12 }}>
                    <Tag color={alert.level === 'warning' ? 'orange' : 'blue'}>{alert.device}</Tag>
                    <span style={{ color: '#666' }}>{alert.message}</span>
                  </div>
                  <div style={{ fontSize: 11, color: '#999', marginTop: 4 }}>{alert.time}</div>
                </div>
              </List.Item>
            )}
          />
        </Card>
      </div>

      {/* 地图区域 */}
      <Card style={{ flex: 1, padding: 0 }} bodyStyle={{ padding: 0, height: '100%' }}>
        <AMapContainer />
      </Card>

      {/* 右侧编队信息 */}
      {showFleets && (
        <div style={{ width: 280 }}>
          <Card
            title={
              <span>
                <ClusterOutlined /> 编队信息
              </span>
            }
          >
            <div style={{ marginBottom: 16 }}>
              <h4 style={{ margin: '0 0 8px' }}>编队-A001</h4>
              <Tag color="green">健康</Tag>
              <div style={{ marginTop: 8, fontSize: 12, color: '#666' }}>
                领队: NAV001
                <br />
                成员: 3台
                <br />
                队形: 一字纵队
              </div>
            </div>
            <Button type="primary" block size="small">
              查看详情
            </Button>
          </Card>
        </div>
      )}
    </div>
  )
}
