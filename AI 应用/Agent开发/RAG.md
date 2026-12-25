---
title: RAG
aliases:
  - 检索增强生成
  - Retrieval Augmented Generation
tags:
  - 概念
created: 2026-12-07
updated: 2026-12-07
status: 可扩充
---

检索增强生成。

通过在数据库中进行相关信息(question)的搜索，再把搜索到的结果(answer)放入提示词中，让LLM可以参考相应的知识，从而为LLM润色回答。即检索+生成。

大模型自身的知识完全源于训练时的数据，而这种数据都出自互联网的公开内容。缺乏一些实时性的，非公开的，小众的领域的知识。

大模型的底层原理都是数学概率，会产生幻觉问题。

为了保障数据安全性，企业不会将自己的数据上传至第三方平台用于训练。

RAG的主要思路是利用LLM来生成多个查询，期望能够通过这些查询让问题的各个方面在上下文中显现出来。

之后用生成的查询进行向量搜索，并且基于其在结果集中的显示方式来对内容进行重新排序。

```
You are a helpful assistant that generates multiple search queries based on a single input query.

Generate multiple search queries related to: {USER_INPUT}
OUTPUT (4 queries):
```


数据提取，文本分割，向量化(embedding)，数据入库。

用户提问，数据检索，注入提示词，生成答案。




https://www.zhihu.com/tardis/zm/art/675509396

## 相关

- [[Embedding]]
- [[向量索引]]
- [[提示词]]
- [[AgentLoop]]
- [[Obsidian 知识库纠错系统]]
- [[YuPilot]]
