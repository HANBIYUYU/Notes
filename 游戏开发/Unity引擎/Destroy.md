---
title: Destroy
aliases:
  - Destory
  - 假null
  - UnityEngine.Object
tags:
  - 概念
created: 2026-11-29
updated: 2026-12-18
status: 可扩充
---

Unity中用来销毁GameObject的方法。

因为Unity的底层是cpp，c#端的对象只是一个遥控器/句柄，真正的实体在cpp引擎里。所以不能只在c#端销毁Object，必须使用Destroy方法。

Destroy销毁的是cpp端的实体，而此时c#端的对象不一定立刻消失，会留下一个指向已销毁对象的空壳。这叫做假null。

Unity重载了c#的 == 运算符，它不只看 C# 引用是不是 null，还会检查 C++ 端实体是否已销毁。

if ( instance == null)

如果c#引用是null 返回true。

如果c#引用不是null，但cpp实体已销毁，也返回true。（假null）

两边都活着，比较引用。

但 ?.   ?? is null 不走重载。

## 相关

- [[MonoBehaviour]]
- [[Object 基类]]
- [[句柄]]
- [[重载]]

