---
title: prototype
tags:
  - 概念
  - aspect/对象模型
created: 2026-12-17
updated: 2026-12-18
status: 可扩充
---

js实现原型继承的核心属性。

每个函数/类都有一个prototype对象。

new A()

新建类A的对象a时，先创建一个空对象a，再将a.prototype指向A.prototype，再以a为this执行类A的构造函数A，最后返回a。

## 相关

- [[JSObject]]
- [[type]]
