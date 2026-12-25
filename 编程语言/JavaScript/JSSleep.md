---
title: JSSleep
aliases:
  - jsSleep
tags:
  - 概念
  - aspect/执行模型与并发
created: 2026-12-17
updated: 2026-12-18
status: 可扩充
---

本身是一个回调。

function sleep(ms){
    return new Promise(resolve => 
        {setTimeout(resolve,ms)})
}

## 相关

- [[等待]]
- [[promise]]
- [[异步函数]]
- [[微任务]]
