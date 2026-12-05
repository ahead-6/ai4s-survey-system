import { useMemo, useState, type FormEvent, type ReactNode } from "react";
import { Badge, categoryTone } from "../components/Badge";
import { Icon, type IconName } from "../components/Icon";
import { PROJECT, SKILLS, TREE } from "../data/mock";
import type { Paper, SearchMeta, TreeNode } from "../types";

const KIND_ICON: Record<TreeNode["kind"], IconName> = {
  project: "book",
  workflow: "workflow",
  folder: "folder",
  file: "file",
  library: "layers",
};

function TreeRow({ node, depth }: { node: TreeNode; depth: number }) {
  const [open, setOpen] = useState(depth === 0);
  const hasChildren = Boolean(node.children?.length);

  return (
    <li>
      <div
        className="group flex items-center gap-1.5 rounded-md py-[3px] pr-1 hover:bg-white/[0.06]"
        style={{ paddingLeft: depth * 10 + 2 }}
      >
        <button
          type="button"
          onClick={() => hasChildren && setOpen((value) => !value)}
          className={`flex h-4 w-4 shrink-0 items-center justify-center ${
            hasChildren ? "text-slate-500 hover:text-slate-200" : "cursor-default text-transparent"
          }`}
          aria-label={hasChildren ? (open ? "折叠" : "展开") : ""}
        >
          <Icon name="chevron" className={`h-3 w-3 transition-transform ${open ? "" : "-rotate-90"}`} />
        </button>

        <Icon
          name={KIND_ICON[node.kind]}
          className={`h-3.5 w-3.5 shrink-0 ${
            node.kind === "project" ? "text-blue-400" : node.kind === "library" ? "text-emerald-400" : "text-slate-500"
          }`}
        />

        <span
          className={`min-w-0 flex-1 truncate text-[12px] ${
            node.kind === "project" ? "font-medium text-slate-100" : "text-slate-300"
          }`}
          title={node.label}
        >
          {node.label}
        </span>

        {node.meta && <span className="mono shrink-0 text-[10px] text-slate-500">{node.meta}</span>}
      </div>

      {hasChildren && open && (
        <ul>
          {node.children?.map((child) => (
            <TreeRow key={child.id} node={child} depth={depth + 1} />
          ))}
        </ul>
      )}
    </li>
  );
}

function RailSection({
  title,
  icon,
  count,
  defaultOpen = true,
  children,
}: {
  title: string;
  icon: IconName;
  count?: string;
  defaultOpen?: boolean;
  children: ReactNode;
}) {
  const [open, setOpen] = useState(defaultOpen);

  return (
    <section className="rail-section">
      <button type="button" onClick={() => setOpen((value) => !value)} className="rail-title">
        <span className="flex items-center gap-1.5">
          <Icon name={icon} className="h-3.5 w-3.5" />
          {title}
          {count && <span className="mono font-normal normal-case text-slate-500">{count}</span>}
        </span>
        <Icon name="chevron" className={`h-3 w-3 transition-transform ${open ? "" : "-rotate-90"}`} />
      </button>
      {open && <div className="mt-2">{children}</div>}
    </section>
  );
}

interface LeftPanelProps {
  papers: Paper[];
  meta: SearchMeta | null;
  searching: boolean;
  live: boolean;
  onSearch: (keyword: string) => void;
}

/** 左栏：项目树 + 文献库（数据来自 POST /search，可关键词过滤）+ Skills 入口。 */
export function LeftPanel({ papers, meta, searching, live, onSearch }: LeftPanelProps) {
  const [keyword, setKeyword] = useState("");

  const { sourceText, implicitCount, missingDoi } = useMemo(() => {
    const counts = new Map<string, number>();
    for (const paper of papers) {
      counts.set(paper.source_type, (counts.get(paper.source_type) ?? 0) + 1);
    }
    const parts = [...counts.entries()]
      .sort((a, b) => b[1] - a[1])
      .map(([name, count]) => `${name} ${count}`);
    return {
      sourceText: parts.join(" · ") || "—",
      implicitCount: papers.filter((paper) => paper.category === "隐式压缩").length,
      missingDoi: papers.filter((paper) => !paper.doi).length,
    };
  }, [papers]);

  const submit = (event: FormEvent) => {
    event.preventDefault();
    onSearch(keyword.trim());
  };

  return (
    <aside className="panel border-r border-slate-800 bg-panel-left text-slate-200">
      <div className="panel-head shrink-0 border-slate-800">
        <div className="flex items-center gap-2">
          <span className="flex h-6 w-6 items-center justify-center rounded-md bg-slate-800 text-[11px] font-bold text-blue-400">
            P
          </span>
          <div className="leading-tight">
            <div className="text-[12px] font-semibold text-slate-100">工作区</div>
            <div className="mono text-[10px] text-slate-500">{PROJECT.owner}</div>
          </div>
        </div>
        <button
          type="button"
          className="rounded-md p-1 text-slate-500 hover:bg-slate-800 hover:text-slate-200"
          title="新建项目（mock）"
        >
          <Icon name="plus" className="h-3.5 w-3.5" />
        </button>
      </div>

      <div className="dark-scroll min-h-0 flex-1 overflow-y-auto">
        <RailSection title="项目" icon="book" count="1">
          <ul className="-ml-1">
            {TREE.map((node) => (
              <TreeRow key={node.id} node={node} depth={0} />
            ))}
          </ul>
        </RailSection>

        <RailSection
          title="文献库"
          icon="search"
          count={meta ? `${papers.length}/${meta.total_matched}` : `${papers.length} 篇`}
        >
          <form onSubmit={submit} className="mb-1.5 flex items-center gap-1">
            <div className="relative min-w-0 flex-1">
              <Icon name="search" className="pointer-events-none absolute left-1.5 top-1/2 h-3 w-3 -translate-y-1/2 text-slate-500" />
              <input
                value={keyword}
                onChange={(event) => setKeyword(event.target.value)}
                placeholder="关键词过滤（回车检索）"
                className="mono w-full rounded-md border border-slate-700 bg-slate-800/60 py-1 pl-6 pr-1.5 text-[10.5px] text-slate-200 placeholder:text-slate-500 focus:border-blue-500 focus:outline-none"
              />
            </div>
            <button
              type="submit"
              disabled={searching}
              className="mono shrink-0 rounded-md border border-slate-700 bg-slate-800 px-1.5 py-1 text-[10px] text-slate-300 hover:border-slate-600 hover:text-slate-100 disabled:opacity-50"
              title="POST /search"
            >
              {searching ? "…" : "检索"}
            </button>
          </form>

          <table className="w-full table-fixed border-collapse text-left">
            <thead>
              <tr className="text-[10px] font-medium uppercase tracking-wide text-slate-500">
                <th className="pb-1 pl-0.5 font-medium">标题 / DOI</th>
                <th className="w-9 pb-1 text-right font-medium">年</th>
              </tr>
            </thead>
            <tbody>
              {papers.map((paper) => (
                <tr key={paper.id} className="border-t border-slate-800/70 align-top hover:bg-white/[0.04]">
                  <td className="py-1 pr-1.5">
                    <div className="line-clamp-2 text-[11px] leading-[1.35] text-slate-200" title={paper.title}>
                      {paper.title}
                    </div>
                    <div className="mt-0.5 flex items-center gap-1.5">
                      <Badge dark dot tone={categoryTone(paper.category)} className="shrink-0 !px-1 !py-0">
                        {paper.category}
                      </Badge>
                      <span
                        className={`mono min-w-0 truncate ${paper.doi ? "text-slate-500" : "text-amber-500/90"}`}
                        title={paper.doi || "ACL/EMNLP 两篇待补，P3 反查"}
                      >
                        {paper.doi || "DOI 待补"}
                      </span>
                    </div>
                  </td>
                  <td className="mono py-1 pl-1 text-right text-[10.5px] text-slate-400">{paper.year ?? "—"}</td>
                </tr>
              ))}
              {papers.length === 0 && (
                <tr>
                  <td colSpan={2} className="py-3 text-center text-[11px] text-slate-500">
                    无匹配文献
                  </td>
                </tr>
              )}
            </tbody>
          </table>

          <p className="mono mt-1.5 text-[10px] leading-relaxed text-slate-500">
            来源：{sourceText}；隐式压缩 <span className="text-amber-500/90">{implicitCount} 篇</span>
            {missingDoi > 0 && <span className="text-amber-500/90"> · DOI 待补 {missingDoi}</span>}
          </p>
        </RailSection>

        <RailSection title="Skills" icon="sparkles" count={`${SKILLS.filter((skill) => skill.enabled).length}/4`}>
          <ul className="space-y-1">
            {SKILLS.map((skill) => (
              <li key={skill.id}>
                <button
                  type="button"
                  disabled={!skill.enabled}
                  title={skill.description}
                  className={`flex w-full items-center gap-2 rounded-md px-1.5 py-1 text-left ${
                    skill.enabled ? "hover:bg-white/[0.06]" : "cursor-not-allowed opacity-55"
                  }`}
                >
                  <span
                    className={`h-1.5 w-1.5 shrink-0 rounded-full ${
                      skill.enabled ? "bg-emerald-400" : "bg-slate-600"
                    }`}
                  />
                  <span className="min-w-0 flex-1">
                    <span className="mono block truncate text-[11px] text-slate-200">{skill.name}</span>
                    <span className="block truncate text-[10px] text-slate-500">{skill.provider}</span>
                  </span>
                  <span className="mono shrink-0 text-[10px] text-slate-500">
                    {skill.enabled ? `${skill.toolCount} tools` : "P5"}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </RailSection>
      </div>

      <div className="shrink-0 border-t border-slate-800 px-3 py-2">
        <div className="mono flex items-center justify-between text-[10px] text-slate-500">
          <span className="flex items-center gap-1">
            <span className={`h-1.5 w-1.5 rounded-full ${live ? "bg-emerald-400" : "bg-amber-400"}`} />
            {live ? "MCP 已连接（mock 工具）" : "mock 兜底数据"}
          </span>
          <span>step4</span>
        </div>
      </div>
    </aside>
  );
}
