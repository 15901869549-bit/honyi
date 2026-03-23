import { createBrowserRouter, Outlet } from 'react-router-dom'
import { MainLayout } from './components/Layout/MainLayout'
import { Dashboard } from './pages/Dashboard'
import { DeviceList } from './pages/Devices/DeviceList'
import { DeviceDetail } from './pages/Devices/DeviceDetail'
import { MapMonitor } from './pages/Monitor/MapMonitor'
import { FleetManage } from './pages/Fleet/FleetManage'
import { AlertCenter } from './pages/Alerts/AlertCenter'

export const router = createBrowserRouter([
  {
    path: '/',
    element: <MainLayout />,
    children: [
      {
        index: true,
        element: <Dashboard />,
      },
      {
        path: 'devices',
        element: <Outlet />,
        children: [
          { index: true, element: <DeviceList /> },
          { path: ':sn', element: <DeviceDetail /> },
        ],
      },
      {
        path: 'monitor',
        element: <MapMonitor />,
      },
      {
        path: 'fleet',
        element: <FleetManage />,
      },
      {
        path: 'alerts',
        element: <AlertCenter />,
      },
    ],
  },
])
