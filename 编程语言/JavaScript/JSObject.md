---
title: JSObject
tags:
  - 概念
  - aspect/对象模型
created: 2026-12-17
updated: 2026-12-18
status: 可扩充
---

js中，对象即键值对集合。
key:value

value可以是任何值。数字，字符串，函数，另一个object。

键值对集合 需要与Js的内置构造函数Object区分开。这两个概念是正交的。

Object是所有普通对象的原型链顶端。

几乎所有对象都继承自Object.prototype

## 相关

- [[prototype]]
- [[type]]
