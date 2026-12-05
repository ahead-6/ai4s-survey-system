"""服务层 / Services.

用例编排：一个服务方法 = 一个前端动作（发起 run、审批计划、导出 BibTeX）。
服务层负责组合 ``agents`` / ``tools`` / ``ledger``，不直接写 SQL。
"""
