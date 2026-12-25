---
title: promise
tags:
  - 概念
  - aspect/执行模型与并发
created: 2026-12-17
updated: 2026-12-18
status: 可扩充
---

一个状态容器。把一个将来会有结果的操作包装成一个可以.then()/await的值。

Promise(method)

Promise传入一个用户自定义的函数method，以及默认传入resolve()和reject()，method内部调用resolve()/reject()函数，给出运行结果。

若resolve则继续，并返回函数的返回值。

否则停止。

Promise避免了多层嵌套的回调，即回调地狱。

step1()
    .then(x=> step2(x))
    .then(y=> step3(y))
    .then(z=> step4(z))
    .catch(handleError)

中间任何一步返回的Promise的结果为reject或throw，直接进catch。



其他语言中的Future。

## 相关

- [[等待]]
- [[异步函数]]
- [[JSSleep]]
- [[链式调用]]
- [[微任务]]
- [[回调]]
