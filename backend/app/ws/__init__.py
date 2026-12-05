"""WebSocket 层 / Realtime channel.

``/ws/runs/{run_id}`` 把账本新增事件推给中栏（进度）与右栏（Timeline），
保证前端看到的事件序与 ``ledger.seq`` 完全一致。
"""
