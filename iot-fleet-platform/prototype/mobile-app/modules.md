# IoT Fleet APP - 详细模块结构设计

## 目录
1. [页面结构总览](#页面结构总览)
2. [页面详细设计](#页面详细设计)
3. [组件库设计](#组件库设计)
4. [数据模型](#数据模型)
5. [状态管理](#状态管理)
6. [API 接口](#api-接口)
7. [交互流程](#交互流程)

---

## 页面结构总览

### 页面层级结构

```
APP
├── SplashScreen (启动页)
├── LoginPage (登录页)
├── MainLayout (主布局)
│   ├── HomeTab (工作台首页)
│   ├── TaskTab (任务中心)
│   ├── MapTab (地图导航)
│   ├── FleetTab (编队管理)
│   └── ProfileTab (我的)
│
├── 工作台子页面
│   ├── TaskDetailPage (任务详情)
│   ├── QuickAlertPage (快速告警)
│   └── FleetQuickView (编队快览)
│
├── 任务子页面
│   ├── TaskDetailPage (任务详情)
│   ├── TaskAcceptPage (任务接受)
│   ├── TaskReportPage (任务上报)
│   ├── CargoPhotoPage (货物拍照)
│   ├── TaskHistoryPage (历史任务)
│   └── TaskFilterPage (任务筛选)
│
├── 地图子页面
│   ├── NavigationPage (导航模式)
│   ├── LocationSearchPage (位置搜索)
│   ├── SavedLocationsPage (收藏位置)
│   └── MemberLocationPage (成员位置)
│
├── 编队子页面
│   ├── FleetDetailPage (编队详情)
│   ├── MemberDetailPage (成员详情)
│   ├── FormationSelectPage (队形选择)
│   ├── FleetSettingsPage (编队设置)
│   ├── MemberTracePage (成员轨迹)
│   └── BroadcastPage (广播消息)
│
├── 告警子页面
│   ├── AlertDetailPage (告警详情)
│   ├── AlertHistoryPage (告警历史)
│   ├── AlertSettingsPage (告警设置)
│   └── AlertHandlePage (告警处理)
│
├── 消息子页面
│   ├── MessageListPage (消息列表)
│   ├── ChatPage (聊天页面)
│   ├── SystemNoticePage (系统公告)
│   └── MessageSettingsPage (消息设置)
│
└── 个人中心子页面
    ├── ProfileEditPage (编辑资料)
    ├── WorkStatsPage (工作统计)
    ├── WorkRecordPage (工作记录)
    ├── SettingsPage (系统设置)
    ├── AccountSecurityPage (账号安全)
    ├── NotificationSettingsPage (通知设置)
    ├── MapSettingsPage (地图设置)
    ├── OfflineDataPage (离线数据)
    ├── HelpFeedbackPage (帮助反馈)
    └── AboutPage (关于)
```

---

## 页面详细设计

### 1. 工作台模块 (Dashboard)

#### 1.1 HomePage - 工作台首页

**页面路由**: `/home`

**布局结构**:
```dart
Scaffold(
  body: CustomScrollView(
    slivers: [
      SliverAppBar(),              // 顶部栏
      SliverToBoxAdapter(
        child: CurrentTaskCard(),  // 当前任务卡片
      ),
      SliverToBoxAdapter(
        child: TodayStatsRow(),    // 今日统计
      ),
      SliverToBoxAdapter(
        child: QuickActionsGrid(), // 快捷操作
      ),
      SliverToBoxAdapter(
        child: MyFleetCard(),      // 我的编队
      ),
    ],
  ),
)
```

**组件清单**:

| 组件名 | 类型 | 说明 | 尺寸 |
|-------|------|------|------|
| `CurrentTaskCard` | Widget | 当前任务状态卡片 | 全宽, 高度自适应 |
| `TodayStatsRow` | Widget | 今日统计横向滚动 | 高度 100dp |
| `QuickActionsGrid` | Widget | 快捷操作网格 (3列) | 高度 120dp |
| `MyFleetCard` | Widget | 编队信息概览 | 全宽, 高度自适应 |
| `NotificationBadge` | Widget | 消息角标 | 24x24dp |

**数据依赖**:
- `currentTask`: TaskModel | null
- `todayStats`: TodayStatsModel
- `fleetInfo`: FleetSummaryModel
- `unreadAlerts`: int

---

#### 1.2 CurrentTaskCard - 当前任务卡片

**状态定义**:
```dart
enum TaskCardState {
  noTask,      // 无任务
  pending,     // 待开始
  inProgress,  // 进行中
  paused,      // 已暂停
}
```

**UI 状态**:

| 状态 | 背景色 | 按钮 | 显示内容 |
|------|--------|------|----------|
| noTask | #f0f2f5 | [去领任务] | "今日暂无进行中的任务" |
| pending | #e6f7ff | [开始任务] | 任务信息 + 倒计时 |
| inProgress | #f6ffed | [查看导航] | 实时进度 + 剩余时间 |
| paused | #fff7e6 | [继续任务] | 暂停原因 + 已用时间 |

**交互**:
- 点击卡片 → 跳转到 TaskDetailPage
- 点击按钮 → 执行对应操作
- 左滑 → 显示快捷操作菜单

---

### 2. 任务中心模块 (Tasks)

#### 2.1 TaskListPage - 任务列表页

**页面路由**: `/tasks`

**Tab 结构**:
```dart
DefaultTabController(
  length: 4,
  child: Column(
    children: [
      TabBar(
        tabs: [
          Tab(text: '全部(12)'),
          Tab(text: '待接取(3)'),
          Tab(text: '执行中(2)'),
          Tab(text: '已完成(7)'),
        ],
      ),
      Expanded(
        child: TabBarView(
          children: [
            TaskListView(filter: 'all'),
            TaskListView(filter: 'pending'),
            TaskListView(filter: 'in_progress'),
            TaskListView(filter: 'completed'),
          ],
        ),
      ),
    ],
  ),
)
```

**TaskCard 组件**:

```dart
class TaskCard extends StatelessWidget {
  final TaskModel task;
  final VoidCallback? onAccept;    // 接受回调
  final VoidCallback? onReject;    // 拒绝回调
  final VoidCallback? onDetail;    // 详情回调

  // 根据状态显示不同按钮组合
  List<Widget> buildActions() {
    switch (task.status) {
      case TaskStatus.pending:
        return [RejectButton(), AcceptButton()];
      case TaskStatus.inProgress:
        return [ViewDetailButton()];
      case TaskStatus.completed:
        return [ViewReportButton()];
    }
  }
}
```

**卡片状态样式**:

| 状态 | 左侧标识 | 右上角标签 | 按钮 |
|------|----------|------------|------|
| 待接取 | 🔴 红点 | "新任务" | [拒绝] [接受] |
| 执行中 | 🟢 绿点 | "进行中" | [查看详情] |
| 已完成 | ⚫ 灰点 | "已完成" | [查看报告] |
| 已取消 | ⬜ 白点 | "已取消" | [查看原因] |

---

#### 2.2 TaskDetailPage - 任务详情页

**页面路由**: `/tasks/:id`

**页面分区**:

```
┌─────────────────────────────┐
│ ← 任务详情           [更多] │  ← AppBar
├─────────────────────────────┤
│ 状态进度条                   │  ← ProgressSection
│ ████████░░░░ 80%            │
├─────────────────────────────┤
│ 任务编号: TASK-20240323-001  │  ← InfoSection
│ 创建时间: 2024-03-23 08:00   │
├─────────────────────────────┤
│ 🗺️ 路线地图 (简化)           │  ← MapPreview
│ A区仓库 → B区车间            │
│ 距离: 2.5km                 │
├─────────────────────────────┤
│ 📦 货物信息                  │  ← CargoSection
│ 类型: 零部件                 │
│ 重量: 500kg                 │
│ 数量: 50箱                  │
├─────────────────────────────┤
│ ⏰ 时间要求                  │  ← TimeSection
│ 开始: 10:30                 │
│ 截止: 12:00                 │
├─────────────────────────────┤
│ 📝 特殊要求                  │  ← RequirementSection
│ 轻拿轻放, 防潮防晒          │
├─────────────────────────────┤
│ [开始任务] 或 [完成任务]    │  ← ActionButton (底部固定)
└─────────────────────────────┘
```

**状态流转按钮**:

| 当前状态 | 显示按钮 | 点击后状态 |
|----------|----------|------------|
| 待接取 | [接受任务] | 待开始 |
| 待开始 | [开始任务] | 进行中 |
| 进行中 | [完成任务] | 待确认 |
| 待确认 | [确认完成] | 已完成 |

---

#### 2.3 TaskReportPage - 任务上报页

**页面路由**: `/tasks/:id/report`

**上报类型**:
```dart
enum ReportType {
  delay,        // 任务延误
  cargoDamage,  // 货物损坏
  vehicleFault, // 车辆故障
  routeChange,  // 路线变更
  other,        // 其他
}
```

**表单字段**:
- 异常类型 (单选)
- 异常描述 (多行文本, 最大200字)
- 拍照上传 (最多6张)
- 是否需支援 (开关)

---

### 3. 地图导航模块 (Map)

#### 3.1 MapPage - 地图首页

**页面路由**: `/map`

**布局层次**:
```
Stack(
  children: [
    // 底层: 高德地图
    AMapWidget(
      markers: [leaderMarker, ...memberMarkers, destinationMarker],
      polylines: [routePolyline],
    ),

    // 中层: 导航信息面板 (可拖动)
    DraggableScrollableSheet(
      initialChildSize: 0.25,
      minChildSize: 0.15,
      maxChildSize: 0.6,
      child: NavigationInfoPanel(),
    ),

    // 顶层: 悬浮按钮
    Positioned(
      right: 16,
      bottom: 120,
      child: Column(
        children: [
          LocationButton(),      // 定位按钮
          ZoomInButton(),        // 放大
          ZoomOutButton(),       // 缩小
        ],
      ),
    ),

    // 顶层: 底部操作栏
    Positioned(
      bottom: 0,
      left: 0,
      right: 0,
      child: BottomActionBar(),
    ),
  ],
)
```

**地图标记样式**:

| 标记类型 | 图标 | 颜色 | 大小 |
|----------|------|------|------|
| 领航器 | 🚛 | 蓝色 #1890ff | 48x48dp |
| 编队成员 | 🚛 | 绿色 #52c41a | 40x40dp |
| 目的地 | ⭐ | 橙色 #fa8c16 | 44x44dp |
| 障碍物 | ⚠️ | 红色 #ff4d4f | 36x36dp |

---

#### 3.2 NavigationPage - 导航模式

**页面特性**:
- 全屏地图
- 顶部转向提示卡片
- 底部速度/距离信息栏
- 语音播报控制

**转向提示卡片**:
```
┌─────────────────────────────┐
│         ⬆️ 直行             │  ← 大箭头图标
│      进入主干道              │  ← 转向描述
│    ━━━━━━━━━━━━━━━━         │  ← 进度条
│  500m后右转 → B区车间       │  ← 下一路口
└─────────────────────────────┘
```

---

### 4. 编队管理模块 (Fleet)

#### 4.1 FleetListPage - 编队列表页

**页面路由**: `/fleet`

**布局**:
```
┌─────────────────────────────┐
│ 编队管理            [创建+] │
├─────────────────────────────┤
│ 🔍 搜索框                   │
├─────────────────────────────┤
│ ┌─────────────────────┐    │
│ │ Fleet-A001     [▶️] │    │  ← 执行中编队
│ │ 🟢 运行正常          │    │
│ │ 成员: 4 | 任务: 1   │    │
│ └─────────────────────┘    │
│ ┌─────────────────────┐    │
│ │ Fleet-B003     [⏸️] │    │  ← 空闲编队
│ │ ⚪ 空闲待命          │    │
│ │ 成员: 3 | 任务: 0   │    │
│ └─────────────────────┘    │
│ ...                        │
└─────────────────────────────┘
```

**编队卡片状态**:

| 状态 | 图标 | 颜色 | 操作按钮 |
|------|------|------|----------|
| 执行中 | ▶️ | 绿色 | [暂停] [详情] |
| 已暂停 | ⏸️ | 橙色 | [继续] [详情] |
| 空闲 | ⚪ | 灰色 | [启动] [详情] |
| 异常 | ⚠️ | 红色 | [处理] [详情] |

---

#### 4.2 FleetDetailPage - 编队详情页

**页面路由**: `/fleet/:id`

**页面分区**:

```
┌─────────────────────────────┐
│ ← Fleet-A001        [设置] │
├─────────────────────────────┤
│ 编队状态概览                │
│ ┌─────────────────────┐    │
│ │ 状态: 🟢 执行中      │    │
│ │ 队形: 一字纵队       │    │
│ │ 速度: 1.5 m/s       │    │
│ │ 电量: 88%           │    │
│ └─────────────────────┘    │
├─────────────────────────────┤
│ 队形示意图                   │
│      🚛 ← 领队             │
│     /  \                  │
│    🚛  🚛 ← 成员          │
├─────────────────────────────┤
│ 编队成员 (4)       [管理]  │
│ ┌─────────────────────┐    │
│ │ 👑 NAV001    92% 🟢│    │
│ └─────────────────────┘    │
│ ┌─────────────────────┐    │
│ │ 🤖 FCU001    85% 🟢│    │
│ │ 偏差: 0.2m ✓        │    │
│ └─────────────────────┘    │
│ ...                        │
├─────────────────────────────┤
│ [暂停编队] [切换队形] [解散]│  ← 底部固定
└─────────────────────────────┘
```

**成员列表项**:

```dart
class MemberListItem extends StatelessWidget {
  final MemberModel member;

  Widget build(BuildContext context) {
    return ListTile(
      leading: MemberAvatar(
        isLeader: member.isLeader,
        status: member.status,
      ),
      title: Text(member.name),
      subtitle: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('状态: ${member.statusText}'),
          if (member.positionDeviation != null)
            Text('偏差: ${member.positionDeviation}m'),
        ],
      ),
      trailing: BatteryIndicator(
        level: member.batteryLevel,
        showWarning: member.batteryLevel < 20,
      ),
      onTap: () => navigateToMemberDetail(member.id),
    );
  }
}
```

---

#### 4.3 FormationSelectPage - 队形选择页

**可选队形**:

| 队形 | 图标 | 描述 | 适用场景 |
|------|------|------|----------|
| 一字纵队 | 🚛→🚛→🚛 | 单线排列 | 狭窄通道 |
| 一字横队 | 🚛🚛🚛 | 横向排列 | 宽道运输 |
| V字队形 | 🚛\ /🚛 | V型排列 | 开路前行 |
| 三角队形 | 🚛→<br>🚛🚛 | 三角排列 | 紧凑运输 |
| 自定义 | ⚙️ | 手动调整 | 特殊场景 |

**队形预览**:
- 2D 俯视图展示队形
- 实时显示成员位置
- 拖动调整成员间距

---

### 5. 告警通知模块 (Alerts)

#### 5.1 AlertListPage - 告警列表页

**页面路由**: `/alerts`

**Tab 结构**:
```
TabBar(
  tabs: [
    Tab(text: '未读(3)', icon: Badge(child: Icon(Icons.notifications))),
    Tab(text: '全部'),
    Tab(text: '已处理'),
  ],
)
```

**AlertCard 组件**:

```dart
class AlertCard extends StatelessWidget {
  final AlertModel alert;

  Color get levelColor {
    switch (alert.level) {
      case AlertLevel.critical: return #ff4d4f;
      case AlertLevel.error:    return #fa541c;
      case AlertLevel.warning:  return #fa8c16;
      case AlertLevel.info:     return #1890ff;
    }
  }

  Widget build(BuildContext context) {
    return Card(
      color: levelColor.withOpacity(0.05),
      border: Border(left: BorderSide(color: levelColor, width: 4)),
      child: Column(
        children: [
          ListTile(
            leading: LevelIcon(level: alert.level),
            title: Text(alert.title),
            subtitle: Text('${alert.deviceId} · ${alert.time}'),
            trailing: StatusBadge(status: alert.status),
          ),
          ButtonBar(
            children: buildActions(),
          ),
        ],
      ),
    );
  }
}
```

**告警级别样式**:

| 级别 | 颜色 | 图标 | 声音 | 震动 |
|------|------|------|------|------|
| 严重 | 🔴 #ff4d4f | ⚠️ | 紧急警报 | 强震动 |
| 错误 | 🟠 #fa541c | ❌ | 错误提示 | 中等震动 |
| 警告 | 🟡 #fa8c16 | ⚡ | 提示音 | 轻微震动 |
| 提示 | 🔵 #1890ff | ℹ️ | 无 | 无 |

---

#### 5.2 AlertDetailPage - 告警详情页

**页面内容**:
```
┌─────────────────────────────┐
│ ← 告警详情           [分享] │
├─────────────────────────────┤
│ 🔴 严重                     │
│ 电机过热                    │
│ 设备: FCU003               │
│ 时间: 2026-03-23 10:05:23   │
├─────────────────────────────┤
│ 告警描述                    │
│ 电机温度超过100°C阈值，     │
│ 当前温度: 105°C            │
├─────────────────────────────┤
│ 建议处理措施                │
│ 1. 立即停车检查            │
│ 2. 查看电机散热状态        │
│ 3. 联系维护人员            │
├─────────────────────────────┤
│ 设备信息                    │
│ 型号: FCU-Pro-3000         │
│ 位置: C区维修站            │
│ 电量: 45%                  │
├─────────────────────────────┤
│ 处理记录                    │
│ 10:05 系统自动产生告警     │
│ 10:06 张师傅确认告警       │
├─────────────────────────────┤
│ [确认告警] [上报处理] [转交]│
└─────────────────────────────┘
```

---

### 6. 消息中心模块 (Messages)

#### 6.1 MessageListPage - 消息列表页

**消息分类**:
```
SegmentedControl(
  segments: [
    ButtonSegment(value: 'all', label: '全部'),
    ButtonSegment(value: 'system', label: '系统'),
    ButtonSegment(value: 'team', label: '团队'),
  ],
)
```

**消息列表项**:

| 类型 | 图标 | 标题样式 | 未读标识 |
|------|------|----------|----------|
| 系统公告 | 📢 | 粗体 | 红点 |
| 任务通知 | 📋 | 正常 | 红点 |
| 编队消息 | 👥 | 正常 | 数字角标 |
| 私聊消息 | 💬 | 正常 | 头像角标 |

---

### 7. 个人中心模块 (Profile)

#### 7.1 ProfilePage - 个人中心首页

**页面结构**:
```
CustomScrollView(
  slivers: [
    SliverAppBar(
      expandedHeight: 200,
      flexibleSpace: UserHeader(),  // 用户信息头部
    ),
    SliverToBoxAdapter(child: MonthStats()),
    SliverList(
      delegate: SliverChildListDelegate([
        MenuItem(icon: Icons.history, title: '工作记录'),
        MenuItem(icon: Icons.notifications, title: '消息中心', badge: 5),
        MenuItem(icon: Icons.warning, title: '告警历史'),
        Divider(),
        MenuItem(icon: Icons.settings, title: '系统设置'),
        MenuItem(icon: Icons.help, title: '帮助与反馈'),
        Divider(),
        LogoutButton(),
      ]),
    ),
  ],
)
```

**用户头部**:
```
┌─────────────────────────────┐
│                             │
│       ┌────────┐            │
│       │  👤    │            │  ← 头像 (80x80)
│       └────────┘            │
│       张师傅                │
│    工号: OP-2024-001        │
│    📱 138****8888          │
│    [编辑资料]               │
│                             │
└─────────────────────────────┘
```

---

#### 7.2 WorkStatsPage - 工作统计页

**统计维度**:

| 时间范围 | 统计项 | 图表类型 |
|----------|--------|----------|
| 今日 | 任务数、里程、时长 | 数字卡片 |
| 本周 | 每日任务趋势 | 柱状图 |
| 本月 | 任务类型分布 | 饼图 |
| 本年 | 月度趋势 | 折线图 |

**图表组件**:
- 使用 `fl_chart` 库
- 支持点击交互显示详情
- 支持手势缩放

---

## 组件库设计

### 基础组件

#### AppBar 变体

```dart
// 标准 AppBar
class StandardAppBar extends StatelessWidget
  implements PreferredSizeWidget {
  final String title;
  final List<Widget>? actions;
  final VoidCallback? onBack;

  @override
  Widget build(BuildContext context) {
    return AppBar(
      title: Text(title, style: TextStyles.title),
      leading: onBack != null
        ? IconButton(icon: Icon(Icons.arrow_back), onPressed: onBack)
        : null,
      actions: actions,
      elevation: 0,
    );
  }
}

// 透明背景 AppBar (用于地图页)
class TransparentAppBar extends StatelessWidget
  implements PreferredSizeWidget {
  @override
  Widget build(BuildContext context) {
    return AppBar(
      backgroundColor: Colors.transparent,
      elevation: 0,
      iconTheme: IconThemeData(color: Colors.black),
    );
  }
}
```

#### 按钮规范

```dart
class AppButtons {
  // 主按钮 - 用于主要操作
  static Widget primary({
    required String text,
    required VoidCallback onPressed,
    bool loading = false,
  }) {
    return SizedBox(
      height: 48,
      child: ElevatedButton(
        onPressed: loading ? null : onPressed,
        child: loading
          ? CircularProgressIndicator()
          : Text(text),
      ),
    );
  }

  // 次按钮 - 用于次要操作
  static Widget secondary({
    required String text,
    required VoidCallback onPressed,
  }) {
    return SizedBox(
      height: 40,
      child: OutlinedButton(
        onPressed: onPressed,
        child: Text(text),
      ),
    );
  }

  // 文字按钮 - 用于链接
  static Widget text({
    required String text,
    required VoidCallback onPressed,
  }) {
    return TextButton(
      onPressed: onPressed,
      child: Text(text),
    );
  }

  // 图标按钮 - 用于快捷操作
  static Widget icon({
    required IconData icon,
    required String label,
    required VoidCallback onPressed,
  }) {
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        IconButton(
          icon: Icon(icon),
          onPressed: onPressed,
          iconSize: 32,
        ),
        Text(label, style: TextStyles.caption),
      ],
    );
  }
}
```

#### 卡片组件

```dart
class InfoCard extends StatelessWidget {
  final String title;
  final Widget content;
  final Widget? trailing;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: EdgeInsets.all(16),
      child: InkWell(
        onTap: onTap,
        child: Padding(
          padding: EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text(title, style: TextStyles.cardTitle),
                  if (trailing != null) trailing!,
                ],
              ),
              SizedBox(height: 12),
              content,
            ],
          ),
        ),
      ),
    );
  }
}
```

#### 状态指示器

```dart
// 电池指示器
class BatteryIndicator extends StatelessWidget {
  final int level;  // 0-100
  final bool showWarning;

  @override
  Widget build(BuildContext context) {
    Color color = level > 50
      ? Colors.green
      : (level > 20 ? Colors.orange : Colors.red);

    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(
          level > 80 ? Icons.battery_full
            : (level > 50 ? Icons.battery_charging_full
            : (level > 20 ? Icons.battery_alert
            : Icons.battery_very_low)),
          color: color,
        ),
        Text('$level%', style: TextStyle(color: color)),
        if (showWarning)
          Icon(Icons.warning, color: Colors.red, size: 16),
      ],
    );
  }
}

// 在线状态指示器
class StatusIndicator extends StatelessWidget {
  final DeviceStatus status;

  @override
  Widget build(BuildContext context) {
    final config = {
      DeviceStatus.online:  (Colors.green, '🟢 在线'),
      DeviceStatus.offline: (Colors.grey,  '⚪ 离线'),
      DeviceStatus.busy:    (Colors.blue,  '🔵 忙碌'),
      DeviceStatus.error:   (Colors.red,   '🔴 故障'),
    }[status]!;

    return Container(
      padding: EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: config.$1.withOpacity(0.1),
        borderRadius: BorderRadius.circular(4),
      ),
      child: Text(
        config.$2,
        style: TextStyle(color: config.$1, fontSize: 12),
      ),
    );
  }
}
```

---

## 数据模型

### 核心模型定义

```dart
// 任务模型
@freezed
class TaskModel with _$TaskModel {
  const factory TaskModel({
    required String id,
    required String taskNo,
    required TaskStatus status,
    required LocationModel startLocation,
    required LocationModel endLocation,
    required CargoModel cargo,
    required DateTime startTime,
    required DateTime deadline,
    String? specialRequirements,
    double? progress,
    DateTime? actualStartTime,
    DateTime? actualEndTime,
  }) = _TaskModel;

  factory TaskModel.fromJson(Map<String, dynamic> json) =>
    _$TaskModelFromJson(json);
}

enum TaskStatus {
  pending,      // 待接取
  accepted,     // 已接受
  inProgress,   // 进行中
  paused,       // 已暂停
  completed,    // 已完成
  cancelled,    // 已取消
}

// 编队模型
@freezed
class FleetModel with _$FleetModel {
  const factory FleetModel({
    required String id,
    required String name,
    required FleetStatus status,
    required FormationType formation,
    required MemberModel leader,
    required List<MemberModel> members,
    required double speed,
    String? currentTaskId,
    DateTime? createdAt,
  }) = _FleetModel;

  factory FleetModel.fromJson(Map<String, dynamic> json) =>
    _$FleetModelFromJson(json);
}

enum FleetStatus {
  idle,       // 空闲
  active,     // 执行中
  paused,     // 已暂停
  error,      // 异常
}

enum FormationType {
  line,       // 一字纵队
  horizontal, // 一字横队
  vShape,     // V字队形
  triangle,   // 三角队形
  custom,     // 自定义
}

// 成员模型
@freezed
class MemberModel with _$MemberModel {
  const factory MemberModel({
    required String id,
    required String name,
    required bool isLeader,
    required DeviceStatus status,
    required int batteryLevel,
    required LocationModel location,
    double? positionDeviation,
    DateTime? lastHeartbeat,
  }) = _MemberModel;

  factory MemberModel.fromJson(Map<String, dynamic> json) =>
    _$MemberModelFromJson(json);
}

// 告警模型
@freezed
class AlertModel with _$AlertModel {
  const factory AlertModel({
    required String id,
    required AlertLevel level,
    required AlertType type,
    required String title,
    required String description,
    required String deviceId,
    required DateTime triggeredAt,
    AlertStatus? status,
    String? suggestion,
    List<String>? handleRecords,
  }) = _AlertModel;

  factory AlertModel.fromJson(Map<String, dynamic> json) =>
    _$AlertModelFromJson(json);
}

enum AlertLevel {
  critical,  // 严重
  error,     // 错误
  warning,   // 警告
  info,      // 提示
}

enum AlertType {
  device,    // 设备告警
  fleet,     // 编队告警
  task,      // 任务告警
  system,    // 系统告警
}

enum AlertStatus {
  unread,      // 未读
  read,        // 已读
  processing,  // 处理中
  resolved,    // 已解决
}

// 位置模型
@freezed
class LocationModel with _$LocationModel {
  const factory LocationModel({
    required double latitude,
    required double longitude,
    String? address,
    String? name,
  }) = _LocationModel;

  factory LocationModel.fromJson(Map<String, dynamic> json) =>
    _$LocationModelFromJson(json);
}

// 货物模型
@freezed
class CargoModel with _$CargoModel {
  const factory CargoModel({
    required String type,
    required double weight,
    required int quantity,
    String? unit,
    List<String>? photos,
  }) = _CargoModel;

  factory CargoModel.fromJson(Map<String, dynamic> json) =>
    _$CargoModelFromJson(json);
}
```

---

## 状态管理

### Provider 结构

```dart
// 全局状态
class AppState extends ChangeNotifier {
  UserModel? currentUser;
  bool isOffline = false;

  void setOffline(bool value) {
    isOffline = value;
    notifyListeners();
  }
}

// 任务状态
class TaskProvider extends ChangeNotifier {
  List<TaskModel> _tasks = [];
  TaskFilter _filter = TaskFilter.all;
  bool _isLoading = false;

  List<TaskModel> get tasks => _filterTasks();
  bool get isLoading => _isLoading;

  Future<void> loadTasks() async {
    _isLoading = true;
    notifyListeners();

    _tasks = await TaskApi.getTasks();
    _isLoading = false;
    notifyListeners();
  }

  Future<void> acceptTask(String taskId) async {
    await TaskApi.acceptTask(taskId);
    await loadTasks();
  }

  List<TaskModel> _filterTasks() {
    switch (_filter) {
      case TaskFilter.pending:
        return _tasks.where((t) => t.status == TaskStatus.pending).toList();
      case TaskFilter.inProgress:
        return _tasks.where((t) => t.status == TaskStatus.inProgress).toList();
      case TaskFilter.completed:
        return _tasks.where((t) => t.status == TaskStatus.completed).toList();
      default:
        return _tasks;
    }
  }
}

// 编队状态
class FleetProvider extends ChangeNotifier {
  FleetModel? currentFleet;
  List<MemberModel> members = [];

  StreamSubscription? _positionSubscription;

  void startMonitoring(String fleetId) {
    _positionSubscription = WebSocketService
      .fleetPositions(fleetId)
      .listen((positions) {
        // 更新成员位置
        notifyListeners();
      });
  }

  Future<void> startFormation() async {
    await FleetApi.startFormation(currentFleet!.id);
    await loadFleet();
  }

  Future<void> changeFormation(FormationType type) async {
    await FleetApi.changeFormation(currentFleet!.id, type);
    await loadFleet();
  }

  @override
  void dispose() {
    _positionSubscription?.cancel();
    super.dispose();
  }
}

// 告警状态
class AlertProvider extends ChangeNotifier {
  List<AlertModel> alerts = [];
  int unreadCount = 0;

  void addAlert(AlertModel alert) {
    alerts.insert(0, alert);
    if (alert.status == AlertStatus.unread) {
      unreadCount++;
    }
    notifyListeners();

    // 触发本地通知
    NotificationService.showAlert(alert);
  }

  Future<void> handleAlert(String alertId, String action) async {
    await AlertApi.handleAlert(alertId, action);
    await loadAlerts();
  }
}
```

---

## API 接口

### API 客户端

```dart
class ApiClient {
  static final Dio _dio = Dio(BaseOptions(
    baseUrl: AppConfig.apiBaseUrl,
    connectTimeout: Duration(seconds: 10),
    receiveTimeout: Duration(seconds: 10),
  ));

  static void init() {
    _dio.interceptors.add(AuthInterceptor());
    _dio.interceptors.add(LogInterceptor());
  }

  static Future<T> get<T>(
    String path, {
    Map<String, dynamic>? params,
  }) async {
    final response = await _dio.get(path, queryParameters: params);
    return response.data;
  }

  static Future<T> post<T>(
    String path, {
    dynamic data,
  }) async {
    final response = await _dio.post(path, data: data);
    return response.data;
  }
}

// 任务 API
class TaskApi {
  static Future<List<TaskModel>> getTasks() async {
    final data = await ApiClient.get('/tasks');
    return (data as List)
      .map((json) => TaskModel.fromJson(json))
      .toList();
  }

  static Future<TaskModel> getTaskDetail(String id) async {
    final data = await ApiClient.get('/tasks/$id');
    return TaskModel.fromJson(data);
  }

  static Future<void> acceptTask(String id) async {
    await ApiClient.post('/tasks/$id/accept');
  }

  static Future<void> startTask(String id) async {
    await ApiClient.post('/tasks/$id/start');
  }

  static Future<void> completeTask(String id) async {
    await ApiClient.post('/tasks/$id/complete');
  }

  static Future<void> reportTask(
    String id, {
    required ReportType type,
    required String description,
    List<String>? photos,
  }) async {
    await ApiClient.post('/tasks/$id/report', data: {
      'type': type.name,
      'description': description,
      'photos': photos,
    });
  }
}

// 编队 API
class FleetApi {
  static Future<FleetModel> getCurrentFleet() async {
    final data = await ApiClient.get('/fleet/current');
    return FleetModel.fromJson(data);
  }

  static Future<void> startFormation(String fleetId) async {
    await ApiClient.post('/fleet/$fleetId/start');
  }

  static Future<void> pauseFormation(String fleetId) async {
    await ApiClient.post('/fleet/$fleetId/pause');
  }

  static Future<void> changeFormation(
    String fleetId,
    FormationType type,
  ) async {
    await ApiClient.post('/fleet/$fleetId/formation', data: {
      'type': type.name,
    });
  }

  static Future<void> dissolveFleet(String fleetId) async {
    await ApiClient.post('/fleet/$fleetId/dissolve');
  }

  static Future<void> sendBroadcast(
    String fleetId,
    String message,
  ) async {
    await ApiClient.post('/fleet/$fleetId/broadcast', data: {
      'message': message,
    });
  }
}

// 告警 API
class AlertApi {
  static Future<List<AlertModel>> getAlerts() async {
    final data = await ApiClient.get('/alerts');
    return (data as List)
      .map((json) => AlertModel.fromJson(json))
      .toList();
  }

  static Future<void> handleAlert(
    String alertId,
    String action,
  ) async {
    await ApiClient.post('/alerts/$alertId/handle', data: {
      'action': action,
    });
  }

  static Future<void> acknowledgeAlert(String alertId) async {
    await ApiClient.post('/alerts/$alertId/ack');
  }
}
```

---

## 交互流程

### 1. 任务接受流程

```
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│ 推送通知  │────▶│ 打开APP  │────▶│ 任务详情  │────▶│ 接受任务  │
└──────────┘     └──────────┘     └──────────┘     └────┬─────┘
                                                        │
                              ┌─────────────────────────┘
                              ▼
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│ 开始导航  │◀────│ 任务列表  │◀────│ 更新状态  │◀────│ 确认弹窗  │
└──────────┘     └──────────┘     └──────────┘     └──────────┘
```

**详细步骤**:
1. 收到任务推送通知
2. 点击进入 APP (或从后台唤起)
3. 自动跳转到任务详情页
4. 显示任务信息，用户点击 [接受任务]
5. 弹出确认对话框："接受后请在30分钟内开始任务"
6. 调用 `TaskApi.acceptTask()`
7. 成功后更新任务状态，显示 [开始任务] 按钮
8. 用户可选择开始导航或返回任务列表

---

### 2. 编队启动流程

```
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│ 进入编队  │────▶│ 检查状态  │────▶│ 队形选择  │────▶│ 确认启动  │
│   页面    │     │          │     │          │     │          │
└──────────┘     └──────────┘     └──────────┘     └────┬─────┘
     ▲                                                  │
     │                   ┌───────────────────────────────┘
     │                   ▼
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│ 编队行进  │◀────│ 开始编队  │◀────│ 下发指令  │◀────│ 二次确认  │
│          │     │          │     │          │     │          │
└──────────┘     └──────────┘     └──────────┘     └──────────┘
```

**详细步骤**:
1. 用户进入编队详情页
2. 系统检查所有成员状态：
   - 是否都在线
   - 电量是否充足
   - 位置是否正常
3. 如有异常，提示用户处理
4. 正常则进入队形选择页面
5. 用户选择队形，可预览效果
6. 点击 [启动编队]
7. 二次确认对话框："确认启动编队？"
8. 调用 `FleetApi.startFormation()`
9. WebSocket 实时推送编队状态
10. 页面切换到编队行进模式

---

### 3. 告警处理流程

```
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│ 收到告警  │────▶│ 弹窗提示  │────▶│ 查看详情  │────▶│ 确认告警  │
│ 推送通知  │     │ (严重级别)│     │          │     │          │
└──────────┘     └──────────┘     └──────────┘     └────┬─────┘
                                                        │
                              ┌─────────────────────────┤
                              ▼                         ▼
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│ 标记解决  │◀────│ 执行处理  │◀────│ 采取措施  │◀────│ 转交他人  │
│          │     │          │     │          │     │          │
└──────────┘     └──────────┘     └──────────┘     └──────────┘
```

**详细步骤**:
1. 收到告警推送 (声音 + 震动)
2. 严重告警弹出全屏提示
3. 用户点击查看详情
4. 显示告警信息和处理建议
5. 用户选择处理方式：
   - [确认] - 已知晓，正在处理
   - [转交] - 转给其他操作员
   - [忽略] - 误报 (需填写原因)
6. 处理完成后标记解决
7. 填写处理结果
8. 更新告警状态

---

### 4. 离线同步流程

```
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│ 网络断开  │────▶│ 本地缓存  │────▶│ 离线操作  │────▶│ 网络恢复  │
│          │     │ 数据状态  │     │ 记录队列  │     │          │
└──────────┘     └──────────┘     └──────────┘     └────┬─────┘
                                                        │
                              ┌─────────────────────────┘
                              ▼
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│ 更新界面  │◀────│ 本地更新  │◀────│ 冲突解决  │◀────│ 批量同步  │
│          │     │          │     │          │     │          │
└──────────┘     └──────────┘     └──────────┘     └──────────┘
```

**详细步骤**:
1. 检测到网络断开
2. 切换 APP 到离线模式
3. 用户操作记录到本地队列 (SQLite)
4. 网络恢复时自动触发同步
5. 批量上传离线操作记录
6. 服务器返回冲突数据 (如有)
7. 根据策略解决冲突 (服务器优先)
8. 更新本地数据状态
9. 刷新界面显示

---

## 路由配置

```dart
class AppRoutes {
  static const String splash = '/';
  static const String login = '/login';
  static const String home = '/home';
  static const String tasks = '/tasks';
  static const String taskDetail = '/tasks/:id';
  static const String taskReport = '/tasks/:id/report';
  static const String map = '/map';
  static const String navigation = '/navigation';
  static const String fleet = '/fleet';
  static const String fleetDetail = '/fleet/:id';
  static const String alerts = '/alerts';
  static const String alertDetail = '/alerts/:id';
  static const String messages = '/messages';
  static const String profile = '/profile';
  static const String settings = '/settings';

  static Route<dynamic> generateRoute(RouteSettings settings) {
    final uri = Uri.parse(settings.name!);

    switch (uri.path) {
      case splash:
        return MaterialPageRoute(builder: (_) => SplashPage());
      case login:
        return MaterialPageRoute(builder: (_) => LoginPage());
      case home:
        return MaterialPageRoute(builder: (_) => MainLayout());
      // ... 其他路由
      default:
        if (uri.path.startsWith('/tasks/')) {
          final id = uri.pathSegments[1];
          return MaterialPageRoute(
            builder: (_) => TaskDetailPage(taskId: id),
          );
        }
        return MaterialPageRoute(builder: (_) => NotFoundPage());
    }
  }
}
```

---

## 主题配置

```dart
class AppTheme {
  static ThemeData get lightTheme {
    return ThemeData(
      useMaterial3: true,
      colorScheme: ColorScheme.fromSeed(
        seedColor: Color(0xFF1890ff),
        brightness: Brightness.light,
      ),
      scaffoldBackgroundColor: Color(0xFFf0f2f5),
      appBarTheme: AppBarTheme(
        elevation: 0,
        centerTitle: true,
        backgroundColor: Colors.white,
        foregroundColor: Color(0xFF262626),
        titleTextStyle: TextStyle(
          fontSize: 18,
          fontWeight: FontWeight.w600,
          color: Color(0xFF262626),
        ),
      ),
      cardTheme: CardTheme(
        elevation: 2,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(8),
        ),
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          minimumSize: Size(double.infinity, 48),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(8),
          ),
        ),
      ),
      bottomNavigationBarTheme: BottomNavigationBarThemeData(
        selectedItemColor: Color(0xFF1890ff),
        unselectedItemColor: Color(0xFF999999),
        type: BottomNavigationBarType.fixed,
      ),
    );
  }

  static ThemeData get darkTheme {
    return lightTheme.copyWith(
      brightness: Brightness.dark,
      scaffoldBackgroundColor: Color(0xFF141414),
    );
  }
}
```

---

## 总结

本设计文档涵盖了 IoT Fleet APP 的完整模块结构，包括：

- **30+ 页面** 的详细设计
- **20+ 组件** 的规范定义
- **10+ 数据模型** 的完整结构
- **4 大核心流程** 的交互设计
- **完整的 API 设计** 和状态管理方案

按此设计可支撑完整的 APP 开发实现。
