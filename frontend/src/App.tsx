import { WorkspaceLayout } from "./layout/WorkspaceLayout";

/**
 * 应用入口（step 3）。
 *
 * 当前只有「工作台」一个视图，且全部数据来自 `src/data/mock.ts`，
 * 不发任何网络请求。P4 起在这里挂路由：/workspace、/runs/:id、/library。
 */
export default function App() {
  return <WorkspaceLayout />;
}
