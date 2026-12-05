"""前端源码目录（骨架，P1 填充）。

分层：
- ``views``      页面级视图：Dashboard / Workspace
- ``panels``     三栏面板：LeftPanel（项目·工作流·文件·技能）/ CenterPanel（对话·计划·进度）/ RightPanel（工具·Artifact·Notebook·Timeline）
- ``components`` 通用组件：ArtifactCard / PlanGraph / EventStream / CiteKey
- ``stores``     状态管理（run 事件、计划、产物版本）
- ``api``        REST + WebSocket 客户端（类型由 backend/app/schemas 对齐）
- ``types``      与后端共享的 TypeScript 类型定义
"""
