---
title: SYN攻击
tags:
  - type/概念
created: 2026-12-22
updated: 2026-12-25
---

攻击者短时间伪造不同 IP 地址的 SYN 报⽂，服务端每接收到⼀个 SYN 报⽂，就进⼊ SYN_RCVD 状态，但服务端发送出去的 ACK + SYN 报⽂，⽆法得到未知 IP 主机的
ACK 应答，久⽽久之就会占满服务端的SYN 接收队列，使得服务器不能为正常⽤户服务。

## 相关

- [[TCP]]
