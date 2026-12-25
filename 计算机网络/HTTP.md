---
title: HTTP
tags:
  - 校内
  - 概念
created: 2026-12-21
updated: 2026-12-25
status: 可扩充
---

超文本传输协议。

超文本就是包含文本，图片，视频等等格式的数据。

协议内容就是通过HTTP请求在两点间进行通信。也就是通过一个规定的格式来打包/解包/传输数据。

http→tcp→ip→MAC

HTTP状态码。2xx 成功 3xx 重定向 4xx 客户端发送的报文有误 5xx 服务器内部错误。

字段。Host，服务器的域名。Content-Length，服务器回复的数据长度。Connection 连接类型 Content-Type 服务器回复的数据格式。Content-Encoding 编码格式。

Get/Post  读取/提交。
幂等，安全。

http1.1报文格式简单，灵活，应用广泛，支持长连接和管道传输，但是他无状态，且明文传输，也无法验证服务端权威和报文完整性。

https解决了上述问题。

https→SSL/TLS→tcp→ip→MAC

加入ssl/tls，提供了加密传输（混合加密），报文完整性校验（摘要算法），身份证书（CA）。
公钥，私钥。

http2和http3进行了进一步的性能优化。

## 相关

- [[TCP]]
- [[cookie]]
- [[SSL，TLS]]
- [[幂等]]
- [[计算机网络评估报告]]
- [[DNS域名解析]]
- [[长连接]]
