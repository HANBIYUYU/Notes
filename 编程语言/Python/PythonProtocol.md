---
title: PythonProtocol
tags:
  - type/概念
status: stub
created: 2026-12-08
updated: 2026-12-08
---

> [!todo] 待补写
> 还没有任何内容。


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