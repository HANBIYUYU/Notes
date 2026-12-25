---
title: args
tags:
  - 概念
  - aspect/语法与表层结构
created: 2026-12-19
updated: 2026-12-25
status: 可扩充
---

argument 实参

args表示不知道具体数量的多个实参，用于在函数参数表中进行占位，表示可以传入任意个实参，函数会将这些实参放进一个名为args的数组中。

args是一个约定名。

实际起作用的是python中的 * args ， js中的 ...args等。即星号/省略号。

## 相关

- [[可选参数]]
- [[仅限关键词参数]]
- [[argc]]
- [[可迭代对象解包]]
