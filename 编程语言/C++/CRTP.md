---
title: CRTP
aliases:
  - 奇异递归模板模式
  - Curiously Recurring Template Pattern
tags:
  - 概念
  - aspect/元编程与扩展机制
  - aspect/类型系统
created: 2026-11-29
updated: 2026-11-29
status: 可扩充
---

Curiously Recurring Template Pattern，奇异递归模板模式。

继承+模板

where T : Singleton<T> 

这句话保证了模板参数一定是这个类的子类。

这是一个用模板参数 T 表示子类名称的泛型基类。

子类继承了这个以自己为参数的基类。

## 相关

- [[单例模式]]
- [[模板]]
- [[虚函数与纯虚函数]]
- [[泛型类]]
