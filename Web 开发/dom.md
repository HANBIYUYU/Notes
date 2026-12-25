---
title: dom
tags:
  - 概念
created: 2026-12-20
updated: 2026-12-25
status: 可扩充
---

document object model
文档对象模型

浏览器把html文件解析成一棵树。节点就是html里面的对象。并为js提供了修改这些对象的api。

```html
<html>
  <head>
    <title>Hi</title>
  </head>
  <body>
    <h1 id="title">Hello</h1>
    <p>world</p>
  </body>
</html>
```


Document
 └─ html (document.documentElement)
     ├─ head
     │   └─ title
     │       └─ #text "Hi"
     └─ body
         ├─ h1#title
         │   └─ #text "Hello"
         └─ p
             └─ #text "world"


document.documentElement指<html>，即这棵树的根节点。

document.body

document.getElementById('title')


css对应的CSSOM也同理。

## 相关

- [[浏览器]]
- [[WebView]]
