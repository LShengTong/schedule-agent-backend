# Task Agent - Python Backend

基于 LangChain 的任务管理后端 Agent。

## 项目结构

```
task-agent/
├── Data/              # 数据模型
│   ├── plan.py        # Plan, Plans 数据类
│   ├── task.py        # Task, Tasks 数据类
│   └── message.py     # Message, Messages 数据类
├── Database/          # JSON 数据库
│   ├── database.py    # 数据库操作类
│   └── db.json        # 数据存储文件
├── Tools/             # LangChain 工具
│   ├── plan_tools.py  # 计划相关工具
│   ├── task_tools.py  # 任务相关工具
│   └── message_tools.py # 消息相关工具
├── Api/               # FastAPI 后端
│   └── server.py      # API 路由
├── agent.py           # LangChain Agent 定义
├── main.py            # 入口文件
└── requirements.txt   # 依赖

## 数据模型

### Plan
- `id`: 唯一标识
- `title`: 标题
- `periodDays`: 周期天数
- `periodTimes`: 周期执行次数
- `executionLimit`: 执行限制
- `completed`: 是否完成

### Task
- `id`: 唯一标识
- `plan_id`: 关联的计划ID
- `date`: 日期
- `remindAt`: 提醒时间

### Message
- `id`: 唯一标识
- `role`: 角色 (user/assistant)
- `content`: 内容
- `createdAt`: 创建时间

## 可用工具

1. `add_plan` - 添加新计划
2. `update_plan` - 修改计划
3. `complete_plan` - 完成计划
4. `add_task` - 添加任务
5. `add_message` - 添加消息

## 安装与运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env .env
# 编辑 .env 文件，添加 OpenAI API Key
```

### 3. 启动服务

```bash
python main.py
```

服务将运行在 `http://localhost:8000`

## API 接口

### 获取所有数据
```
GET /api/data
```

### 同步数据
```
POST /api/sync
Body: {"last_message_id": "..."}
```

### 聊天/Agent 交互
```
POST /api/chat
Body: {"message": "..."}
```

### 创建计划
```
POST /api/plans
Body: {"title": "...", "periodDays": 7, "periodTimes": 3, "executionLimit": 10}
```

### 创建任务
```
POST /api/tasks
Body: {"plan_id": "...", "date": "2024-01-01", "remindAt": "09:00"}
```

### 创建消息
```
POST /api/messages
Body: {"role": "user", "content": "..."}
```

### 健康检查
```
GET /api/health
```
