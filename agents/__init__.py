"""智能体层 / Agent orchestration layer.

作业2 图3 的 `ORCH 智能体编排层` 的 Python 实现入口。

导入本包即完成全部智能体注册（各模块用 ``@registry.register`` 自动登记），
编排引擎只需 ``registry.build(name, context)``；``GET /agents`` 用
``agent_cards()`` 读取元数据（不触发任何工具调用）。

模块清单::

    base.py                       接口基类与契约（AgentSpec / AgentTask / AgentResult / BaseAgent）
    plan.py                       Plan-First 的计划数据结构与 DAG 算法
    registry.py                   类注册表 + 预览实例 + 卡片（/agents 数据源）
    planning_master.py            规划主智能体      [CORE]
    literature_search.py          文献检索智能体    [CORE]
    method_design.py              方法设计智能体    [SUPPORTING]
    data_analysis.py              数据分析智能体    [PLACEHOLDER]
    survey_writing.py             综述写作智能体    [CORE]
    citation_validation_agent.py  引用校验智能体 + 引用规则引擎  [CORE]
"""

from .base import (
    AgentContext,
    AgentResult,
    AgentRole,
    AgentSpec,
    AgentStatus,
    AgentTask,
    ArtifactResolver,
    BaseAgent,
    ImplementationLevel,
    LedgerSink,
    ToolInvoker,
    ensure_spec,
    merge_metrics,
)
from .plan import DEFAULT_SURVEY_WORKFLOW, ExecutionPlan, PlanStep
from .registry import (
    REQUIRED_AGENTS,
    AgentCard,
    AgentRegistry,
    agent_cards,
    get_agents,
    preview_context,
    registry,
)

# 触发注册（顺序无关，但保持与架构图一致便于阅读）
from .planning_master import PlanningMasterAgent  # noqa: E402,F401
from .literature_search import LiteratureSearchAgent  # noqa: E402,F401
from .method_design import MethodDesignAgent  # noqa: E402,F401
from .data_analysis import DataAnalysisAgent  # noqa: E402,F401
from .survey_writing import SurveyWritingAgent  # noqa: E402,F401
from .citation_validation_agent import CitationValidationAgent  # noqa: E402,F401

__all__ = [
    "AgentContext",
    "AgentResult",
    "AgentRole",
    "AgentSpec",
    "AgentStatus",
    "AgentTask",
    "ArtifactResolver",
    "BaseAgent",
    "ImplementationLevel",
    "LedgerSink",
    "ToolInvoker",
    "ensure_spec",
    "merge_metrics",
    "ExecutionPlan",
    "PlanStep",
    "DEFAULT_SURVEY_WORKFLOW",
    "AgentCard",
    "AgentRegistry",
    "agent_cards",
    "get_agents",
    "preview_context",
    "registry",
    "REQUIRED_AGENTS",
    "PlanningMasterAgent",
    "LiteratureSearchAgent",
    "MethodDesignAgent",
    "DataAnalysisAgent",
    "SurveyWritingAgent",
    "CitationValidationAgent",
]
