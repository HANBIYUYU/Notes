---
title: YuPilot
aliases:
  - 项目
  - agent
tags:
  - type/项目
  - src/实践
created: 2026-12-08
updated: 2026-12-18
---

分层架构：

前端react+ts

http/sse↓↑

后端python fastapi

api layer
↓↑
agent orchestrator：
    planner
    state
    execution loop
    routing

    knowledge service
    business tools
    conversation
    evaluation
tools
RAG
↓↑
LLM provider layer
api/local
↓↑chat+embedding
persistent layer
postgreSQL  pgvector


一个agent在执行任务时需要记住什么？

class AgentState：
id
user question
messages对话历史
plan
cur step
tool results
final answer
retrieved documents RAG检索结果
finished
iteration count 防止无限循环





## 相关

- [[AgentLoop]]
- [[RAG]]
- [[AgentState]]

