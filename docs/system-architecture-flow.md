# 🔄 系统架构与通信流程详解

## 概览

当您启动系统时，前端React应用与后端FastAPI服务通过HTTP REST API和Server-Sent Events (SSE)进行通信。以下是详细的通信流程和模块交互机制。

## 🌐 前端与后端通信

### 1. API端点映射

| 前端组件 | API端点 | 方法 | 用途 |
|---------|---------|------|------|
| WorkflowBuilder | `/api/execute` | POST | 执行工作流 |
| WorkflowBuilder | `/api/stop` | POST | 停止执行 |
| VisionStatusIndicator | `/api/vision/status` | GET | 检查视觉功能状态 |
| NodePanel | `/api/agents` | GET | 获取可用智能体 |
| ExecutionPanel | `/api/workflow/status` | GET | 获取执行状态 |

### 2. 代理配置 (Vite配置)

```typescript
// frontend/vite.config.ts
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',  // 后端地址
      changeOrigin: true,
    }
  }
}
```

## 🚀 工作流执行完整流程

### Phase 1: 前端准备 (Frontend Preparation)

```typescript
// 1. 用户点击"执行工作流"
const executeWorkflow = async () => {
  setIsExecuting(true);
  
  // 2. 发送POST请求到后端
  const response = await fetch('/api/execute', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      nodes,  // 工作流节点
      edges,  // 节点连接
    }),
  });
}
```

### Phase 2: 后端接收与验证 (Backend Reception)

```python
# backend/main.py
@app.post("/api/execute")
async def execute_workflow(request: ExecuteWorkflowRequest):
    # 1. 验证工作流
    if not request.nodes:
        yield "错误: 工作流为空"
        return
    
    # 2. 调用工作流执行器
    async for log_message in workflow_executor.execute_workflow(
        request.nodes, request.edges
    ):
        # 3. 通过SSE流式返回日志
        yield f"data: {json.dumps({'message': log_message})}\n\n"
```

### Phase 3: 工作流编排 (Workflow Orchestration)

```python
# backend/workflow/executor.py
class WorkflowExecutor:
    async def execute_workflow(self, nodes, edges):
        # 1. 构建执行图
        execution_graph = self.build_execution_graph(nodes, edges)
        
        # 2. 初始化浏览器
        await self.initialize_browser_if_needed(nodes)
        
        # 3. 执行图节点
        async for log_message in self.execute_graph(execution_graph, nodes):
            yield log_message
```

### Phase 4: 智能体协作 (Agent Collaboration)

```python
# backend/agents/agent_system.py
class AgentSystem:
    async def execute_agent(self, agent_id, input_data):
        # 1. 获取智能体实例
        agent = self.get_agent(agent_id)
        
        # 2. 执行智能体任务
        result = await agent.execute(input_data, self.execution_context)
        
        # 3. 记录执行日志
        self.log_agent_execution(agent_id, input_data, result)
        
        return result
```

### Phase 5: 浏览器控制 (Browser Control)

```python
# backend/browser/controller.py
class BrowserController:
    async def execute_action_sequence(self, actions):
        for action in actions:
            if action_type == "click":
                success = await self.click_element(selector)
            elif action_type == "input":
                success = await self.input_text(selector, text)
            # ... 其他操作
```

## 🔄 实时通信机制

### Server-Sent Events (SSE)

前端使用流式读取来接收实时日志：

```typescript
// 前端流式读取
const reader = response.body?.getReader();
while (true) {
  const { done, value } = await reader.read();
  if (done) break;
  
  const text = new TextDecoder().decode(value);
  const lines = text.split('\n').filter(line => line.trim());
  
  for (const line of lines) {
    if (line.startsWith('data: ')) {
      const data = JSON.parse(line.slice(6));
      setExecutionLogs(prev => [...prev, data.message]);
    }
  }
}
```

后端通过生成器函数流式发送：

```python
# 后端流式响应
async def generate_logs():
    yield f"data: {json.dumps({'message': '开始执行...'})}\n\n"
    # ... 执行过程中的日志
    yield f"data: {json.dumps({'message': '执行完成'})}\n\n"

return StreamingResponse(generate_logs(), media_type="text/plain")
```

## 🧠 智能体交互流程

### 1. 任务节点 → 元素选择器

```python
# Task Node 执行
async def execute_task_node(self, node):
    # 1. 导航到目标页面
    await self.browser_controller.navigate(url)
    
    # 2. 获取页面HTML
    html_content = await self.browser_controller.get_page_source()
    
    # 3. 调用元素选择器
    element_selector = self.agent_system.get_agent("element_selector")
    elements_result = await element_selector.execute({
        "html": html_content,
        "goal": goal
    }, context)
```

### 2. 元素选择器 → 动作选择器

```python
# 元素选择器输出 → 动作选择器输入
async def prepare_agent_input(self, node, graph):
    if agent_type == "action_selector":
        # 获取前一个节点的元素列表
        if "elements" in result["result"]:
            input_data["elements"] = result["result"]["elements"]
            input_data["goal"] = result["result"].get("goal", "")
```

### 3. 混合元素检测流程

```python
# backend/agents/hybrid_element_selector.py
async def execute(self, input_data, context):
    # 1. 执行传统DOM解析
    dom_result = await super().execute(input_data, context)
    dom_elements = dom_result.get("elements", [])
    
    # 2. 获取页面截图
    screenshot_path = await self.get_page_screenshot(context)
    
    # 3. 执行视觉分析
    vision_result = await self.vision_agent.execute({
        "screenshot_path": screenshot_path,
        "goal": input_data.get("goal", "")
    }, context)
    
    # 4. 融合DOM和视觉结果
    hybrid_elements = self.merge_detection_results(dom_elements, vision_elements)
```

## 📊 数据流转格式

### 工作流节点数据结构

```typescript
interface WorkflowNode {
  id: string;
  type: "agentNode" | "messageNode" | "taskNode";
  position: { x: number; y: number };
  data: {
    label: string;
    agentType?: string;        // 智能体类型
    config?: AgentConfig;      // 智能体配置
    url?: string;              // 任务URL
    goal?: string;             // 任务目标
    message?: string;          // 消息内容
  };
}
```

### 智能体执行结果

```python
# 元素选择器输出
{
  "elements": [
    {
      "id": "element_1",
      "selector": "#submit-btn",
      "text": "提交",
      "interaction_type": "click",
      "relevance_score": 0.9
    }
  ]
}

# 动作选择器输出
{
  "actions": [
    {
      "id": "action_1", 
      "type": "click",
      "element_selector": "#submit-btn",
      "description": "点击提交按钮"
    }
  ]
}
```

## 🔧 错误处理与监控

### 前端错误处理

```typescript
try {
  const response = await fetch('/api/execute', {...});
  // 处理响应
} catch (error) {
  console.error('执行工作流失败:', error);
  setExecutionLogs(prev => [...prev, `错误: ${error}`]);
}
```

### 后端错误处理

```python
# 智能体系统错误处理
async def execute_agent(self, agent_id, input_data):
    try:
        result = await agent.execute(input_data, context)
        self.log_agent_execution(agent_id, input_data, result)
        return result
    except Exception as e:
        error_msg = f"智能体 {agent_id} 执行失败: {str(e)}"
        self.log_agent_error(agent_id, error_msg)
        raise
```

### 监控智能体

```python
# 监控智能体自动记录执行状态
await monitor_agent.execute({
    "type": "log_action",
    "step": executed_count,
    "action_result": {
        "success": not result.get("error"),
        "action_id": node_id,
        "duration": 1.0
    }
}, context)
```

## 🔄 完整执行时序图

```
用户点击执行
     ↓
前端发送POST /api/execute
     ↓
后端接收并验证工作流
     ↓
创建WorkflowExecutor实例
     ↓
构建执行图 (节点依赖关系)
     ↓
初始化浏览器 (如果需要)
     ↓
按依赖顺序执行节点
     ↓
Task Node: 导航 + 获取HTML
     ↓
Element Selector: 分析HTML + LLM推理
     ↓
Action Selector: 规划操作序列
     ↓
Action Formatter: 格式化为可执行命令
     ↓
Browser Controller: 执行自动化操作
     ↓
Monitor Agent: 记录结果 + 生成报告
     ↓
通过SSE流式发送日志到前端
     ↓
前端实时显示执行进度
     ↓
执行完成，显示最终结果
```

## 🎯 关键通信特点

1. **异步非阻塞**: 使用异步编程模型，支持并发执行
2. **流式响应**: 通过SSE实时传输执行日志
3. **模块解耦**: 各组件通过明确的接口通信
4. **错误隔离**: 每个模块都有独立的错误处理
5. **状态管理**: 集中式的执行上下文管理
6. **资源清理**: 自动清理浏览器和智能体资源

这样的架构确保了系统的高可用性、可扩展性和易维护性。