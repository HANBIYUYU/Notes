---
title: yield
tags:
  - 概念
  - aspect/控制流与错误处理
created: 2026-12-13
updated: 2026-12-18
status: 可扩充
---

当函数被next()调用时，产出一个值给调用方，同时暂停当前函数，等下次被next()时继续。

这个值会给调用next()的对象。

函数中有yield后，函数变为某种生成器函数，调用他不执行函数体，而是返回一个生成器对象，生成器对象本身是一种迭代器。

yield让我想到了async函数中的await。实际上python中await的底层确实包含yield。

## 相关

- [[异步函数]]
- [[嵌套函数]]
