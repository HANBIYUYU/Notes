---
title: socket
tags:
  - 校内
  - 概念
created: 2026-12-22
updated: 2026-12-25
status: 可扩充
---

操作系统内核中的一个网络通信端点。创建/绑定/监听/管理连接。

内核里真实存在一个 socket 对象；用户态拿到的是指向它的文件描述符（fd）。

协议 + 本地IP + 本地端口 + 远端IP + 远端端口

bind() 给socket指定本地地址。IP地址+端口号

listen() 让socket开始监听。接受SYN。

connect() 指定远端地址。

read() 

write()

close()


未完成连接队列

已完成连接队列

## 相关

- [[TCP]]
- [[IP]]
- [[文件描述符]]
- [[计算机网络评估报告]]
- [[环回地址]]
