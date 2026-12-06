"""规划主智能体 / Planning Master Agent.

作业2 图3 的 `MASTER 规划主智能体`，图4 工作流的调度者。

职责
----
1. **需求澄清**：把用户的自然语言请求解析为结构化目标（主题、文献量、篇幅）。
2. **计划生成（Plan-First）**：产出 ``ExecutionPlan``（DAG），为每一步指定目标智能体、
   依赖、验收条件；计划本身登记为 ``plan.execution`` 产物（版本化）。
3. **调度（step 6 真派发）**：按拓扑序 ``registry.build(agent)`` → ``invoke(AgentTask)``，
   把上游产物（artifact）注入下一步输入；每步前后写
   ``plan.step.scheduled`` / ``plan.step.finished``，失败即止并给出原因。
4. **冲突收敛**：引用校验报 error 时，回到写作智能体做一次「按报告修订」（产生 v2 草稿）。
5. **人机协同**：计划提交审批（前端「计划审批」按钮 → ``POST /run/start``），
   审批事件由编排器写入账本（``human.approved``）。

输入 / 输出
-----------
- 输入 ``AgentTask.inputs``: ``{"request": str, "topic": str | None, "target_papers": int}``
- 输出 ``AgentResult.outputs``: ``{"plan.execution": {...}}``

账本事件
--------
``plan.created`` / ``plan.step.scheduled`` / ``plan.step.finished`` / ``plan.revised``

实现状态：**CORE（核心实现）** —— 评分点「智能体编排机制」。
计划生成当前是**规则 + 模板**（未接 LLM），调度、依赖注入、失败处理、收敛回路都是真实执行。
"""

from __future__ import annotations

import asyncio
from typing import Any, ClassVar

from .base import AgentRole, AgentSpec, AgentTask, AgentResult, AgentStatus, BaseAgent, ImplementationLevel
from .plan import SURVEY_PIPELINE, ExecutionPlan, PlanStep, build_survey_plan
from .registry import registry


def _topic_from(request: str, fallback: str = "智能体思维链压缩") -> str:
    """从自然语言请求里抽主题（规则式，够用即可；接 LLM 后换成意图识别）。"""
    text = request.strip()
    for left, right in (("「", "」"), ("《", "》"), ("“", "”")):
        if left in text and right in text:
            start = text.index(left) + 1
            end = text.index(right, start)
            candidate = text[start:end].strip()
            if candidate:
                return candidate
    for marker in ("方向的综述", "的综述", "综述"):
        if marker in text:
            head = text.split(marker)[0]
            head = head.replace("帮我写一篇", "").replace("帮我写一份", "").replace("写一篇", "").strip()
            if head:
                return head[:60]
    return fallback


@registry.register
class PlanningMasterAgent(BaseAgent):
    """把请求变成计划，并驱动子智能体执行。"""

    spec: ClassVar[AgentSpec] = AgentSpec(
        name="planning_master",
        display_name="规划主智能体 / Planning Master",
        role=AgentRole.MASTER,
        implementation=ImplementationLevel.CORE,
        summary="将自然语言研究请求转化为带依赖关系的执行计划，并调度 5 个子智能体协同完成综述。",
        capabilities=("intent_parsing", "plan_generation", "dag_scheduling", "replanning", "human_approval"),
        consumes=("user.request", "validation.report"),
        produces=("plan.execution", "plan.rationale"),
        tools=(),  # 主智能体只编排，不直接调工具（保持职责单一）
        required_inputs=("request",),
        max_retries=0,
    )

    #: 最近一次生成的计划（编排器可直接取用，避免重复生成）
    plan: ExecutionPlan | None = None

    async def run(self, task: AgentTask) -> AgentResult:
        """生成 5 步执行计划，登记为版本化产物，并写 ``plan.created``。

        step 7：若本次请求带了可用的模型配置，则让 LLM 重写 5 步的 title/objective/acceptance
        （**结构仍由代码定死**，见 ``llm/planner.py`` 的原因说明）；没有 key 或调用失败就沿用模板。
        """
        from backend import db

        request = str(task.inputs.get("request") or "帮我写一篇智能体思维链压缩方向的综述")
        topic = str(task.inputs.get("topic") or _topic_from(request))

        papers = db.count_papers()
        counts = db.count_by_source_type()
        sources = " / ".join(f"{name} {count}" for name, count in counts.items())
        plan = build_survey_plan(self.context.run_id, topic, papers=papers, sources=sources)

        generator = "template"
        model: str | None = None
        plan_note = ""
        if self.llm_enabled:
            from llm.planner import llm_plan, merge_plan

            client = self._llm_client()
            payload, reason = await llm_plan(
                client,
                pipeline=tuple(SURVEY_PIPELINE),
                topic=topic,
                library={"papers": papers, "by_source_type": counts},
            )
            if payload:
                merge_plan(plan, payload)
                generator = "llm"
                model = str(payload.get("model") or client.config.model)
                plan_note = f"计划措辞由 {model} 生成（结构固定 5 步）"
                self.emit(
                    "model.called",
                    {
                        "purpose": "plan",
                        "model": model,
                        "backend": payload.get("backend", client.backend),
                        "total_tokens": payload.get("tokens", 0),
                        "elapsed_ms": payload.get("elapsed_ms", 0),
                        "api_base": client.config.api_base,
                        "key_fingerprint": client.config.key_fingerprint,
                    },
                )
            else:
                plan_note = reason
                self.emit("agent.degraded", {"reason": reason, "fallback": "template-plan"})

        problems = plan.validate()
        if problems:
            return AgentResult.failed(f"计划校验失败：{'; '.join(problems)}")

        stored = self._stored_plan_artifact(plan)
        self.emit(
            "plan.created",
            {
                "plan_id": f"plan-{plan.run_id.split('-', 1)[-1]}",
                "topic": topic,
                "steps": [step.id for step in plan.steps],
                "version": plan.version,
                "artifact": stored,
                "agents": [step.agent for step in plan.steps],
                "generator": generator,
                "model": model,
                "note": plan_note,
            },
        )
        self.plan = plan
        return AgentResult.ok(
            {"plan.execution": plan.to_dict()},
            notes=(
                f"{len(plan.steps)} 步计划（DAG 校验通过，{generator}），库内 {papers} 篇文献"
                + (f"；{plan_note}" if plan_note else "")
            ),
            metrics={"steps": float(len(plan.steps)), "papers": float(papers)},
        )

    async def dispatch(self, plan: ExecutionPlan | None = None) -> AgentResult:
        """按拓扑序真实派发子智能体，把上游产物注入下游输入。"""
        plan = plan or self.plan
        if plan is None:
            return AgentResult.failed("没有可执行的计划，请先调用 run()")

        results: dict[str, AgentResult] = {}
        total = len(plan.steps)
        # 观感节奏：只影响事件到达间隔（前端能看清「第几步在跑」），不影响结果
        pacing = max(0.0, float(self.context.config.get("pacing_seconds") or 0.0))

        for index, step in enumerate(plan.topo_order(), start=1):
            if pacing:
                await asyncio.sleep(pacing)
            step.status = "running"
            self.emit(
                "plan.step.scheduled",
                {
                    "step_id": step.id,
                    "agent": step.agent,
                    "title": step.title,
                    "index": index,
                    "total": total,
                },
            )

            result = await self._invoke_step(step, plan)
            results[step.id] = result
            succeeded = result.status is AgentStatus.SUCCEEDED
            step.status = "done" if succeeded else "failed"

            self.emit(
                "plan.step.finished",
                {
                    "step_id": step.id,
                    "agent": step.agent,
                    "status": step.status,
                    "outputs": list(result.outputs),
                    "metrics": dict(result.metrics),
                    "notes": result.notes[:300],
                },
            )

            if not succeeded and not step.optional:
                self.emit(
                    "plan.blocked",
                    {"step_id": step.id, "agent": step.agent, "reason": result.notes[:300]},
                )
                return AgentResult.failed(f"{step.id}({step.agent}) 失败：{result.notes}", metrics={"steps_done": float(index - 1)})

        # ---------------------------------------------------------------- 收敛回路
        revise_note = await self._converge(results)
        metrics = _sum_metrics(results)
        metrics["steps"] = float(total)
        return AgentResult.ok(
            {"plan.execution": plan.to_dict(), "validation.report": results.get("step-5", AgentResult.skipped("")).outputs.get("validation.report", {})},
            notes=f"{total} 步全部完成" + (f"；{revise_note}" if revise_note else ""),
            metrics=metrics,
        )

    # ------------------------------------------------------------------ 内部
    async def _invoke_step(self, step: PlanStep, plan: ExecutionPlan) -> AgentResult:
        """构造 AgentTask 并调用目标智能体（失败不抛异常，返回 failed）。"""
        agent = registry.build(step.agent, self.context)
        inputs = self._inputs_for(step, plan)
        task = AgentTask(
            task_id=f"{plan.run_id}:{step.id}",
            step_id=step.id,
            objective=step.objective,
            inputs=inputs,
            depends_on=step.depends_on,
            acceptance=step.acceptance,
            budget={"papers": 200, "target_pages": 6},
        )
        return await agent.invoke(task)

    def _inputs_for(self, step: PlanStep, plan: ExecutionPlan) -> dict[str, Any]:
        """按步骤名注入上游产物（数据流只走 artifact，智能体之间不直接互调）。"""
        resolver = self.context.artifacts
        records = resolver.read("search.records") or []
        base: dict[str, Any] = {"topic": plan.goal.split("「")[-1].split("」")[0] or plan.goal}

        if step.id == "step-1":
            return {**base, "use_db": True, "limit": 200}
        if step.id == "step-2":
            return {**base, "records": records}
        if step.id == "step-3":
            return {**base, "screened": records, "stats": resolver.read("stats.tables") or {}}
        if step.id == "step-4":
            return {
                **base,
                "mode": "draft",
                "outline": resolver.read("outline") or {},
                "records": records,
                "target_pages": 6,
            }
        if step.id == "step-5":
            return {
                **base,
                "draft": resolver.read("survey.draft") or {},
                "refs": resolver.read("refs.bib") or "",
                "records": records,
            }
        return dict(base)

    async def _converge(self, results: dict[str, AgentResult]) -> str:
        """收敛回路：校验不过 → 修订（v2）；覆盖不足 → 补全引用（v2）→ 重新校验。

        返回一句给 ``run.finished`` 用的说明；无需收敛时返回空串。
        """
        report_result = results.get("step-5")
        if report_result is None:
            return ""
        data = dict(report_result.outputs.get("validation.report") or {})
        writer = registry.build("survey_writing", self.context)

        # 情况 1：有 error 级问题 → 让写作智能体按报告删引用（draft v2）
        if not data.get("ok", True):
            draft = self.context.artifacts.read("survey.draft") or {}
            revise = await writer.invoke(
                AgentTask(
                    task_id=f"{self.context.run_id}:revise",
                    step_id="revise",
                    objective="根据引用校验报告修订草稿（删除校验失败的引用标记）",
                    inputs={"mode": "revise", "draft": draft, "report": data},
                )
            )
            return "已按校验报告产出 draft v2" if revise.succeeded else f"修订未完成：{revise.notes[:80]}"

        # 情况 2：校验通过但正文覆盖不足 → 补全引用（draft v2）→ 重新校验（report v2）
        stats = dict(report_result.outputs.get("validation.stats") or {})
        records = list(self.context.artifacts.read("search.records") or [])
        target = min(200, len(records))
        if int(stats.get("cited", 0)) >= target:
            return ""

        expand = await writer.invoke(
            AgentTask(
                task_id=f"{self.context.run_id}:expand",
                step_id="expand",
                objective=f"补全引用覆盖：正文至少引用 {target} 篇（当前 {stats.get('cited', 0)} 篇）",
                inputs={
                    "mode": "expand",
                    "draft": self.context.artifacts.read("survey.draft") or {},
                    "records": records,
                    "outline": self.context.artifacts.read("outline") or {},
                    "min_coverage": target,
                },
            )
        )
        if not expand.succeeded:
            return f"引用补全未完成：{expand.notes[:80]}"

        validator = registry.build("citation_validation", self.context)
        recheck = await validator.invoke(
            AgentTask(
                task_id=f"{self.context.run_id}:validate-2",
                step_id="validate-2",
                objective="对补全后的 draft v2 重新校验",
                inputs={
                    "draft": self.context.artifacts.read("survey.draft") or {},
                    "records": records,
                },
            )
        )
        if recheck.succeeded:
            results["step-5"] = recheck
            stats2 = dict(recheck.outputs.get("validation.stats") or {})
            return f"引用覆盖率补至 {stats2.get('cited', 0)} 篇并重新校验（report v2）"
        return "引用补全后重新校验失败，见时间线"

    def _stored_plan_artifact(self, plan: ExecutionPlan) -> dict[str, Any]:
        """把计划本身登记成版本化产物（重规划会产生 v2、v3…）。"""
        return self.save_artifact("plan.execution", plan.to_dict(), metadata={"steps": len(plan.steps), "version": plan.version})

    async def replan(self, plan: ExecutionPlan, failed_step_id: str, reason: str) -> ExecutionPlan:
        """局部重规划：保留已完成步骤，把失败步骤及其下游重置为 pending。

        规则式实现（未接 LLM）：版本号自增，旧计划作为历史产物保留，便于对比。
        """
        victims = {failed_step_id}
        changed = True
        while changed:  # 传播到全部下游
            changed = False
            for step in plan.steps:
                if step.id in victims:
                    continue
                if set(step.depends_on) & victims:
                    victims.add(step.id)
                    changed = True

        new_plan = ExecutionPlan(
            run_id=plan.run_id,
            goal=plan.goal,
            version=plan.version + 1,
            notes=f"重规划：{failed_step_id} 失败（{reason[:120]}），重置 {sorted(victims)}",
            steps=[
                PlanStep(
                    id=step.id,
                    title=step.title,
                    agent=step.agent,
                    objective=step.objective,
                    depends_on=step.depends_on,
                    inputs=step.inputs,
                    acceptance=step.acceptance,
                    optional=step.optional,
                    status="pending" if step.id in victims else step.status,
                )
                for step in plan.steps
            ],
        )
        self.emit("plan.revised", {"version": new_plan.version, "reset": sorted(victims), "reason": reason[:200]})
        self._stored_plan_artifact(new_plan)
        self.plan = new_plan
        return new_plan


#: 这些指标是「数量」而非「工作量」，多步汇报同一个量时取最大值（避免 200+209=409 的假数）
_COUNT_METRIC_KEYS = frozenset({"records", "papers", "screened", "cited", "citations", "steps", "chars", "pages"})


def _sum_metrics(results: Any) -> dict[str, float]:
    """汇总各步指标：数量类取 max，其余（如重试/失败数）求和。"""
    totals: dict[str, float] = {}
    for result in results.values():
        for key, value in dict(getattr(result, "metrics", {}) or {}).items():
            number = float(value)
            if key in _COUNT_METRIC_KEYS:
                totals[key] = max(totals.get(key, 0.0), number)
            else:
                totals[key] = totals.get(key, 0.0) + number
    return totals
