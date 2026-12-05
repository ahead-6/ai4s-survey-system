import { useState } from "react";
import { Badge, type Tone } from "../components/Badge";
import { Icon, StatusIcon, type IconName } from "../components/Icon";
import { ARTIFACTS, TIMELINE } from "../data/mock";
import type { ArtifactStatus, EventLevel } from "../types";

type TabId = "artifact" | "notebook" | "timeline";

const TABS: { id: TabId; label: string; icon: IconName; count: number }[] = [
  { id: "artifact", label: "Artifact", icon: "layers", count: ARTIFACTS.length },
  { id: "notebook", label: "Notebook", icon: "code", count: 3 },
  { id: "timeline", label: "Timeline", icon: "clock", count: TIMELINE.length },
];

const ARTIFACT_STATUS: Record<ArtifactStatus, { tone: Tone; text: string }> = {
  draft: { tone: "slate", text: "草稿" },
  review: { tone: "amber", text: "待审" },
  final: { tone: "emerald", text: "定稿" },
};

const LEVEL_DOT: Record<EventLevel, string> = {
  success: "bg-emerald-500",
  info: "bg-blue-500",
  warn: "bg-amber-500",
  error: "bg-rose-500",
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
    code: '# TODO(step 4): 换成 POST /search 的真实结果\npapers["category"].value_counts().plot.barh()',
  },
];

function ArtifactTab() {
  return (
    <div className="space-y-2 p-3">
      <div className="flex items-center justify-between">
        <span className="section-label text-slate-500">版本化产物</span>
        <span className="mono text-[10px] text-slate-400">按 artifact.created 排序</span>
      </div>

      {ARTIFACTS.map((artifact) => {
        const status = ARTIFACT_STATUS[artifact.status];
        return (
          <article key={artifact.id} className="card p-2.5">
            <div className="flex items-center gap-1.5">
              <span className="mono rounded bg-slate-900 px-1.5 py-0.5 text-[10px] font-semibold text-white">
                v{artifact.version}
              </span>
              <h3 className="min-w-0 flex-1 truncate text-[12.5px] font-medium text-slate-800" title={artifact.title}>
                {artifact.title}
              </h3>
            </div>

            <div className="mono mt-1.5 flex items-center justify-between text-[10px] text-slate-400">
              <span className="truncate">{artifact.kind}</span>
              <span>
                {artifact.updatedAt} · {artifact.size}
              </span>
            </div>

            <div className="mt-1.5 flex items-center gap-1.5">
              <Badge tone={status.tone} dot>
                {status.text}
              </Badge>
              <span className="mono truncate text-[10px] text-slate-400">{artifact.agentName}</span>
              <button type="button" className="mono ml-auto shrink-0 text-[10px] text-blue-600 hover:underline">
                对比上一版
              </button>
            </div>
          </article>
        );
      })}

      <p className="mono pt-1 text-[10px] leading-relaxed text-slate-400">
        TODO(step 5)：接入账本 artifact.* 事件，支持 diff 与回滚
      </p>
    </div>
  );
}

function NotebookTab() {
  return (
    <div className="space-y-2 p-3">
      <div className="flex items-center justify-between">
        <span className="section-label text-slate-500">Notebook</span>
        <span className="mono text-[10px] text-slate-400">内核未连接（占位）</span>
      </div>

      {CELLS.map((cell, index) => (
        <div key={cell.code} className="overflow-hidden rounded-lg border border-slate-200 bg-white">
          <div className="flex items-center justify-between border-b border-slate-100 bg-slate-50/80 px-2 py-1">
            <span className="mono text-[10px] text-slate-500">[{index + 1}] {cell.lang}</span>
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

function TimelineTab() {
  return (
    <div className="p-3">
      <div className="mb-2 flex items-center justify-between">
        <span className="section-label text-slate-500">事件流</span>
        <span className="mono text-[10px] text-slate-400">seq 8 · 哈希链（mock）</span>
      </div>

      <ol className="relative">
        {TIMELINE.map((event, index) => (
          <li key={event.id} className="relative pb-3 pl-5 last:pb-0">
            <span className={`absolute left-0 top-[5px] h-2 w-2 rounded-full ${LEVEL_DOT[event.level]}`} />
            {index < TIMELINE.length - 1 && <span className="absolute left-[3px] top-3 h-full w-px bg-slate-200" />}

            <div className="flex items-center gap-1.5">
              <span className="mono text-[10px] text-slate-400">{event.at}</span>
              <span className="mono text-[10px] font-medium text-slate-600">{event.eventType}</span>
            </div>
            <p className="mt-0.5 text-[11.5px] leading-snug text-slate-700">{event.summary}</p>
            <div className="mono mt-0.5 flex items-center gap-1 text-[10px] text-slate-400">
              <StatusIcon status={event.level} className="h-2.5 w-2.5" />
              {event.actor}
            </div>
          </li>
        ))}
      </ol>

      <p className="mono mt-2 border-t border-slate-200 pt-2 text-[10px] leading-relaxed text-slate-400">
        TODO(step 5)：WebSocket 实时追加，sha256 前序哈希可校验
      </p>
    </div>
  );
}

/** 右栏：Artifact / Notebook / Timeline 三个 Tab，均为 mock 数据；Tab 写进 URL hash 便于直接分享。 */
function readsHash(): TabId {
  if (typeof window === "undefined") return "artifact";
  const hash = window.location?.hash.replace("#", "");
  return hash === "notebook" || hash === "timeline" ? hash : "artifact";
}

export function RightPanel() {
  const [tab, setTab] = useState<TabId>(readsHash);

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
          {TABS.map((item) => {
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
        {tab === "artifact" && <ArtifactTab />}
        {tab === "notebook" && <NotebookTab />}
        {tab === "timeline" && <TimelineTab />}
      </div>

      <div className="shrink-0 border-t border-slate-200 px-3 py-2">
        <div className="mono flex items-center justify-between text-[10px] text-slate-400">
          <span className="flex items-center gap-1">
            <span className="h-1.5 w-1.5 rounded-full bg-blue-500" />
            run-20261205-01
          </span>
          <span>只读预览</span>
        </div>
      </div>
    </aside>
  );
}
