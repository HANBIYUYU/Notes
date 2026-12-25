---
title: MonoBehaviour
aliases:
  - 脚本生命周期
  - Monobehaviour
tags:
  - 概念
created: 2026-11-29
updated: 2026-12-18
status: 可扩充
---

继承自Behaviour基类。

Unity中所有需要挂载到GameObject上，并参与游戏循环的脚本的基类。

成员函数：

Awake() 对象创建时调用一次。
Start() 在 Awake 之后，第一次 Update 之前调用一次。
Update() 每帧调用。
FixedUpdate() 固定时间步长调用（默认 0.02 秒）。
LateUpdate() 在所有 Update 之后调用。
OnEnable() 每次组件被启动时调用一次。
OnDisable() 每次组件被禁用或销毁时调用一次。
OnDestroy() 每次组件被销毁时调用一次。


成员变量：

transform 负责描述物体在场景中的位置（Position）、旋转（Rotation）、缩放（Scale），以及父子层级关系。当访问这个成员变量时，Unity 将自动返回该物体上那个 Transform 组件实例的引用，然后对那个组件实例进行访问。

## 相关

- [[CameraPivot]]
- [[SerializeField]]
- [[RequireComponent]]
- [[Prefab]]
- [[从零到一复刻 3C 系统]]
- [[Destroy]]
- [[Object 基类]]
- [[Behaviour]]
- [[Component]]
- [[UnityEngine]]

