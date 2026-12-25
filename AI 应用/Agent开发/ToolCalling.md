---
title: ToolCalling
tags:
  - 概念
created: 2026-12-09
updated: 2026-12-18
status: 可扩充
---

LLM收到tool call许可

LLM判断是否使用

LLM返回一个结构化的工具调用指令

python程序解析指令，执行方法，返回结果

LLM根据结果决定下一步


tool schema

通过结构化语言记录对工具的描述。用来告诉LLM可以选择的工具以及工具的信息。

## 相关

- [[AgentLoop]]
- [[AgentState]]
- [[提示词]]
