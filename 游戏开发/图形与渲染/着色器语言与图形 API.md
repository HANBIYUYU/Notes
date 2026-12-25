---
title: 着色器语言与图形 API
aliases:
  - 着色器语言与图形API
  - GLSL
  - HLSL
  - MSL
  - WGSL
  - Slang
  - 图形API
tags:
  - 概念
created: 2026-11-24
updated: 2026-11-24
status: 可扩充
---

着色器没有统一语言，每个图形api都有自己的实现。

常见着色器语言有GLSL（openGL，Vulkan，Flutter，WebGL），HLSL（微软，unity和ue）。

MSL（ios，macOS），WGSL（WebGPU），Slang（全平台）。

用这些语言写成的着色器可以被软件转译为各个平台的代码。


图形api是CPU和GPU之间的通信接口。

但是CPU和GPU之间的通信没那么简单直接，从底层角度看，通过图形api只是第一步，但他处于不是特别硬核和底层的一个位置。此后还有很多其他步骤。比如再经过内核态驱动，PCIe总线，GPU命令处理器等等。

## 相关

- [[着色器]]
- [[URP]]
