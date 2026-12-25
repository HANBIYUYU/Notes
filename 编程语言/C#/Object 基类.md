---
title: Object 基类
aliases:
  - Object基类
  - UnityEngine.Object
  - System.Object
  - 万物之源
tags:
  - 概念
  - aspect/对象模型
created: 2026-11-29
updated: 2026-12-18
status: 可扩充
---

flutter(dart)中的Object是一切类的终极基类。万物都是Object。

面向对象的思想在Unity中也存在着。

UnityEngine.Object是Unity引擎中绝大部分内置类型的基类。他最核心的作用是让对象能够被Inspector窗口识别和引用。

不应直接继承UnityEngine.Object来写自定义类，而应该根据目的选择MonoBehaviour（用于GameObject上挂载的组件）或者ScriptableObject
（用于储存数据的资源文件）。

System.Object则是.NET(C#)的根基类。

如果你的类完全不需要在Inspector中赋值或引用，直接继承System.Object即可，不需要与Unity引擎纠缠。

GameObject是场景中的组件，并非代码层面上的Object。

## 相关

- [[MonoBehaviour]]
- [[Destroy]]
- [[虚函数与纯虚函数]]
- [[Behaviour]]
- [[UnityEngine]]
- [[abstract]]

