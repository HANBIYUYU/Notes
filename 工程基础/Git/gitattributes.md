---
title: gitattributes
aliases:
  - .gitattributes
  - 换行符
  - CRLF
tags:
  - 实践
created: 2026-12-01
updated: 2026-12-03
status: 可扩充
---

git的配置文件。

统一换行符。跨平台协作中，windows的CRLF和linux/macos的LF会发生冲突。设置* .sh text eol=lf 可解决。

还有声明二进制文件和自定义差异对比等功能。

## 相关

- [[gitkeep]]
- [[Git 常用命令]]
