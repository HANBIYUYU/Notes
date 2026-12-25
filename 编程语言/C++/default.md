---
title: default
aliases:
  - =default
  - =delete
  - 默认函数
tags:
  - 概念
  - aspect/语法与表层结构
created: 2026-11-29
updated: 2026-11-29
status: 可扩充
---


class A{

public:

private:
	A() = default;
	A(const A&) = delete;
	A& operator=(const A&) = delete;
}

default表示让编译器生成默认的函数，比如这里通过在private里编写默认的构造函数，以实现禁止在外部创建该类对象。

delete表示删除函数，直接明确禁用该函数，这里直接完全禁止通过拷贝构造和使用拷贝赋值运算符的方式复制和赋值该类对象。

## 相关

- [[单例模式]]
- [[初始化]]
