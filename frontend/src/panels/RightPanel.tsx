import { useEffect, useMemo, useRef, useState } from "react";
import { Badge } from "../components/Badge";
import { Icon, StatusIcon, type IconName } from "../components/Icon";
import { ARTIFACTS } from "../data/mock";
import type { ArtifactView, ConnectionStatus, EventLevel, Paper, TimelineEvent } from "../types";

type TabId = "artifact" | "notebook" | "timeline";

const LEVEL_DOT: Record<EventLevel, string> = {
  success: "bg-emerald-500",
  info: "bg-blue-500",
  warn: "bg-amber-500",
  error: "bg-rose-500",
};

const KIND_TITLE: Record<string, string> = {
  outline: "综述提纲 outline.md",
  "search.records": "候选文献 search.records.json",
  "stats.tables": "来源分布 stats.tables.md",
  "survey.draft": "正文草稿 survey.draft.md",
  "validation.report": "引用校验报告 validation.report.md",
};

const CELLS = [
  {
    lang: "python",
    code: 'import pandas as pd\n\npapers = pd.read_sql(\n    "select id, year, source_type, category from papers",\n    con,\n)',
  },
  {
    lang: "python",
    code: 'papers.groupby(["source_type", "category"]).size().unstack(fill_value=0)',
  },
  {
    lang: "python",
    code: '# notebook 里读的是同一个 SQLite（data/ai4s.db）\npapers["category"].value_counts().plot.barh()',
  },
];

/**
 * 从事件流里还原产物列表：`artifact.created` 一条 = 一个版本。
 *
 * 只看**最近一次 run**，并按 kind 聚合到最高版本（版本历史留在 `versions` 里）：
 * 否则跑两轮之后面板会堆成几十张重复卡片，反而不利于核对。
 */
function artifactsFromEvents(events: TimelineEvent[]): ArtifactView[] {
  const created = events.filter((event) => event.event_type === "artifact.created");
  if (created.length === 0) return [];
  const latestRun = created[created.length - 1].run_id;
  const byKind = new Map<string, ArtifactView>();

  for (const event of created) {
    if (event.run_id !== latestRun) continue;
    const kind = typeof event.payload.kind === "string" ? event.payload.kind : "artifact";
    const version = typeof event.payload.version === "number" ? event.payload.version : 1;
    const previous = byKind.get(kind);
    const versions = [...(previous?.versions ?? []), version].filter((item, index, all) => all.indexOf(item) === index);
    versions.sort((a, b) => a - b);
    byKind.set(kind, {
      id: `e-${event.seq}`,
      kind,
      version: Math.max(version, previous?.version ?? 0),
      versions,
      agentName: event.actor,
      at: event.at,
      title: KIND_TITLE[kind] ?? kind,
    });
  }

  return [...byKind.values()];
}

function ArtifactTab({ artifacts, live }: { artifacts: ArtifactView[]; live: boolean }) {
  const list = artifacts.length > 0 ? artifacts : ARTIFACTS;

  return (
    <div className="space-y-2 p-3">
      <div className="flex items-center justify-between">
        <span className="section-label text-slate-500">版本化产物</span>
        <span className="mono text-[10px] text-slate-400">{live ? "按 artifact.created 排序" : "mock 兜底"}</span>
      </div>

      {list.map((artifact) => (
        <article key={artifact.id} className="card p-2.5">
          <div className="flex items-center gap-1.5">
            <span className="mono rounded bg-slate-900 px-1.5 py-0.5 text-[10px] font-semibold text-white">
              {(artifact.versions?.length ?? 0) > 1
                ? `v${artifact.versions?.[0]}→v${artifact.version}`
                : `v${artifact.version}`}
            </span>
            <h3 className="min-w-0 flex-1 truncate text-[12.5px] font-medium text-slate-800" title={artifact.title}>
              {artifact.title}
            </h3>
          </div>

          <div className="mono mt-1.5 flex items-center justify-between text-[10px] text-slate-400">
            <span className="truncate">{artifact.kind}</span>
            <span>{artifact.at}</span>
          </div>

          <div className="mt-1.5 flex items-center gap-1.5">
            <Badge tone="emerald" dot>
              已产出
            </Badge>
            <span className="mono truncate text-[10px] text-slate-400">{artifact.agentName}</span>
            <span className="mono ml-auto shrink-0 text-[10px] text-slate-400">{artifact.id}</span>
          </div>
        </article>
      ))}

      <p className="mono pt-1 text-[10px] leading-relaxed text-slate-400">
        按 kind 聚合最新版本；`v1→v2` 表示同一产物被修订过（写入 data/artifacts/&lt;run_id&gt;/）
      </p>
    </div>
  );
}

/** 按 `year` 聚合文献（空年份归到「未标注」），升序排列便于看趋势。 */
function yearBuckets(papers: Paper[]): { label: string; count: number }[] {
  const counts = new Map<number, number>();
  let unknown = 0;

  for (const paper of papers) {
    const year = paper.year;
    if (typeof year === "number" && Number.isFinite(year)) counts.set(year, (counts.get(year) ?? 0) + 1);
    else unknown += 1;
  }

  const buckets = [...counts.entries()]
    .sort((a, b) => a[0] - b[0])
    .map(([year, count]) => ({ label: String(year), count }));
  if (unknown > 0) buckets.push({ label: "未标注", count: unknown });
  return buckets;
}

/**
 * 「文献年份分布」占位可视化（step 7）。
 *
 * 纯 div + CSS 柱状图，数据来自真实 `papers` 元数据（规则统计，不需要图表库）；
 * LLM 解读与更丰富的图表渲染留给后续里程碑，标题右侧保留「图表生成（待接入 LLM）」徽标。
 */
function YearDistributionCard({ papers }: { papers: Paper[] }) {
  const buckets = useMemo(() => yearBuckets(papers), [papers]);
  const total = buckets.reduce((sum, bucket) => sum + bucket.count, 0);
  const max = buckets.reduce((value, bucket) => Math.max(value, bucket.count), 0);

  return (
    <section className="card p-2.5">
      <div className="flex items-start justify-between gap-2">
        <div className="flex min-w-0 items-center gap-1.5">
          <Icon name="chart" className="h-3.5 w-3.5 shrink-0 text-slate-500" />
          <span className="section-label truncate text-slate-500">文献年份分布</span>
        </div>
        <Badge tone="violet" dot className="shrink-0">
          图表生成（待接入 LLM）
        </Badge>
      </div>

      <p className="mt-1 text-[10px] leading-relaxed text-slate-400">
        当前用真实元数据做规则统计；LLM 解读与图表渲染在后续里程碑接入
      </p>

      {buckets.length === 0 ? (
        <p className="py-4 text-center text-[11px] text-slate-400">尚无文献</p>
      ) : (
        <div className="mt-2">
          <div className="flex gap-1">
            {buckets.map((bucket) => (
              <span key={bucket.label} className="mono min-w-0 flex-1 text-center text-[9px] text-slate-500">
                {bucket.count}
              </span>
            ))}
          </div>

          <div className="flex h-24 items-end gap-1 border-b border-slate-200">
            {buckets.map((bucket) => (
              <div
                key={bucket.label}
                className="flex min-w-0 flex-1 items-end"
                title={`${bucket.label}：${bucket.count} 篇（占 ${Math.round((bucket.count / total) * 100)}%）`}
              >
                <div
                  className="w-full rounded-t bg-blue-500/85 transition-all hover:bg-blue-600"
                  style={{ height: `${Math.max(4, Math.round((bucket.count / max) * 100))}%` }}
                />
              </div>
            ))}
          </div>

          <div className="mt-1 flex gap-1">
            {buckets.map((bucket) => (
              <span key={bucket.label} className="mono min-w-0 flex-1 truncate text-center text-[9px] text-slate-400">
                {bucket.label}
              </span>
            ))}
          </div>

          <p className="mono mt-1.5 text-[10px] text-slate-400">
            共 {total} 篇 · {buckets.length} 个年份档 · 按 papers.year 聚合
          </p>
        </div>
      )}
    </section>
  );
}

function NotebookTab({ papers }: { papers: Paper[] }) {
  return (
    <div className="space-y-2 p-3">
      <YearDistributionCard papers={papers} />

      <div className="flex items-center justify-between">
        <span className="section-label text-slate-500">Notebook</span>
        <span className="mono text-[10px] text-slate-400">内核未连接（占位）</span>
      </div>

      {CELLS.map((cell, index) => (
        <div key={cell.code} className="overflow-hidden rounded-lg border border-slate-200 bg-white">
          <div className="flex items-center justify-between border-b border-slate-100 bg-slate-50/80 px-2 py-1">
            <span className="mono text-[10px] text-slate-500">
              [{index + 1}] {cell.lang}
            </span>
            <button
              type="button"
              disabled
              title="P4 接入 Jupyter 内核后可执行"
              className="mono flex items-center gap-1 rounded px-1 py-0.5 text-[10px] text-slate-400"
            >
              <Icon name="play" className="h-2.5 w-2.5" />
              运行
            </button>
          </div>
          <pre className="overflow-x-auto px-2 py-1.5 font-mono text-[10.5px] leading-relaxed text-slate-700">
            {cell.code}
          </pre>
        </div>
      ))}

      <button type="button" className="btn btn-ghost w-full !justify-center" disabled>
        <Icon name="plus" className="h-3 w-3" />
        新建单元格（P4）
      </button>
    </div>
  );
}

function TimelineTab({
  events,
  connection,
}: {
  events: TimelineEvent[];
  connection: ConnectionStatus;
}) {
  const scrollRef = useRef<HTMLDivElement>(null);

  // 实时滚动：新事件到达自动贴底（用户往上翻时仍可阅读，滚回底部再恢复跟随）
  useEffect(() => {
    const node = scrollRef.current;
    if (!node) return;
    node.scrollTo({ top: node.scrollHeight, behavior: "smooth" });
  }, [events.length]);

  const last = events.length > 0 ? events[events.length - 1] : null;

  return (
    <div className="flex h-full min-h-0 flex-col">
      <div className="flex items-center justify-between px-3 pt-3">
        <span className="section-label text-slate-500">事件流</span>
        <span className="mono flex items-center gap-1.5 text-[10px] text-slate-400">
          <span
            className={`h-1.5 w-1.5 rounded-full ${
              connection === "open" ? "bg-emerald-500" : connection === "connecting" ? "bg-amber-400 animate-pulse" : "bg-rose-500"
            }`}
          />
          seq {last ? last.seq : 0} · /ws/timeline
        </span>
      </div>

      <div ref={scrollRef} className="min-h-0 flex-1 overflow-y-auto px-3 py-2">
        {events.length === 0 ? (
          <p className="py-6 text-center text-[11px] text-slate-400">
            暂无事件。点顶栏「计划审批」触发一次运行。
          </p>
        ) : (
          <ol className="relative">
            {events.map((event, index) => (
              <li key={event.seq} className="relative pb-3 pl-5 last:pb-0">
                <span className={`absolute left-0 top-[5px] h-2 w-2 rounded-full ${LEVEL_DOT[event.level] ?? "bg-slate-400"}`} />
                {index < events.length - 1 && <span className="absolute left-[3px] top-3 h-full w-px bg-slate-200" />}

                <div className="flex items-center gap-1.5">
                  <span className="mono text-[10px] text-slate-400">{event.at}</span>
                  <span className="mono text-[10px] font-medium text-slate-600">{event.event_type}</span>
                  <span className="mono ml-auto text-[10px] text-slate-300">#{event.seq}</span>
                </div>
                <p className="mt-0.5 text-[11.5px] leading-snug text-slate-700">{event.summary}</p>
                <div className="mono mt-0.5 flex items-center gap-1 text-[10px] text-slate-400">
                  <StatusIcon status={event.level} className="h-2.5 w-2.5" />
                  {event.actor}
                  {event.run_id && <span className="truncate text-slate-300">· {event.run_id}</span>}
                </div>
              </li>
            ))}
          </ol>
        )}
      </div>

      <p className="mono shrink-0 border-t border-slate-200 px-3 py-1.5 text-[10px] leading-relaxed text-slate-400">
        TODO(step 5)：事件写账本后带 sha256 前序哈希，可校验完整
      </p>
    </div>
  );
}

/** 右栏：Artifact（事件派生）/ Notebook / Timeline（WebSocket 实时，自动滚动）。 */
function readsHash(): TabId {
  if (typeof window === "undefined") return "artifact";
  const hash = window.location?.hash.replace("#", "");
  return hash === "notebook" || hash === "timeline" ? hash : "artifact";
}

interface RightPanelProps {
  events: TimelineEvent[];
  connection: ConnectionStatus;
  live: boolean;
  runId: string;
  /** 文献列表（`/search` 结果）：Notebook 的「文献年份分布」用它做规则统计 */
  papers: Paper[];
}

export function RightPanel({ events, connection, live, runId, papers }: RightPanelProps) {
  const [tab, setTab] = useState<TabId>(readsHash);

  // 浏览器前进/后退或手改 hash 时同步 Tab（select() 用 replaceState 不触发 hashchange，不会回环）
  useEffect(() => {
    const onHashChange = () => setTab(readsHash());
    window.addEventListener("hashchange", onHashChange);
    return () => window.removeEventListener("hashchange", onHashChange);
  }, []);

  const artifacts = useMemo(() => artifactsFromEvents(events), [events]);
  const tabs: { id: TabId; label: string; icon: IconName; count: number }[] = [
    { id: "artifact", label: "Artifact", icon: "layers", count: artifacts.length || ARTIFACTS.length },
    { id: "notebook", label: "Notebook", icon: "code", count: CELLS.length },
    { id: "timeline", label: "Timeline", icon: "clock", count: events.length },
  ];

  const select = (id: TabId) => {
    setTab(id);
    if (typeof window !== "undefined") {
      window.history.replaceState(null, "", `#${id}`);
    }
  };

  return (
    <aside className="panel border-l border-slate-200 bg-panel-right">
      <div className="panel-head shrink-0 gap-1 border-slate-200 px-2">
        <div className="flex w-full items-center gap-1">
          {tabs.map((item) => {
            const active = tab === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => select(item.id)}
                className={`flex flex-1 items-center justify-center gap-1 rounded-md px-1.5 py-1 text-[11.5px] font-medium transition-colors ${
                  active ? "bg-white text-slate-900 shadow-card" : "text-slate-500 hover:bg-white/60 hover:text-slate-700"
                }`}
              >
                <Icon name={item.icon} className="h-3 w-3" />
                {item.label}
                <span className={`mono text-[10px] ${active ? "text-blue-600" : "text-slate-400"}`}>{item.count}</span>
              </button>
            );
          })}
        </div>
      </div>

      <div className="min-h-0 flex-1 overflow-y-auto">
        {tab === "artifact" && <ArtifactTab artifacts={artifacts} live={live} />}
        {tab === "notebook" && <NotebookTab papers={papers} />}
        {tab === "timeline" && (
          <div className="h-full">
            <TimelineTab events={events} connection={connection} />
          </div>
        )}
      </div>

      <div className="shrink-0 border-t border-slate-200 px-3 py-2">
        <div className="mono flex items-center justify-between text-[10px] text-slate-400">
          <span className="flex items-center gap-1">
            <span className={`h-1.5 w-1.5 rounded-full ${connection === "open" ? "bg-emerald-500" : "bg-slate-400"}`} />
            {runId || "run 未启动"}
          </span>
          <span>{live ? "实时推送" : "只读预览（mock）"}</span>
        </div>
      </div>
    </aside>
  );
}
