---
title: get 访问器
aliases:
  - get访问器
  - get
  - set
  - 属性访问器
tags:
  - 概念
  - aspect/对象模型
created: 2026-11-30
updated: 2026-11-30
status: 可扩充
---

c#属性的访问器。

public static T A{
    get{......}
}

当有人读取这个c#属性时调用。

c#属性不是字段，也不是方法。他是方法的外衣。类似于js中将函数当成一个变量的操作，但并不是同一种东西。

const obj = {
    hp = 100,
    get hp(),
    set hp(),
}

obj.set(2);

c#中的函数变量叫做委托。

## 相关

- [[自动属性]]
- [[getter 与 setter]]
- [[null 条件运算符]]
