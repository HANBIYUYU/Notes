---
title: PythonProtocol
tags:
  - 概念
  - aspect/类型系统
created: 2026-12-08
updated: 2026-12-18
status: 可扩充
---

class A(protocol):
    def a(self):
        pass

def something(b: A):
    b.a()

class C():
    def a(self):
        ....

something(C())   √

这种类型能够以duck typing的方式，使得拥有这个类的方法的其他类在调用这个方法的时候，可以被自动类型隐含地判定为这个类，而无需显式继承。

## 相关

- [[动态类型]]
- [[Any 与 Callable]]
- [[类型注解]]
- [[Callable]]
