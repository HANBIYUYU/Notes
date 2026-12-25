---
title: Git 常用命令
aliases:
  - Git常用命令
  - Git
  - Git commands
tags:
  - 实践
created: 2026-11-25
updated: 2026-11-25
status: 可扩充
---

git pull
git push
git commit
git clone
git rebase
git reset
git remote

git reset --soft HEAD～1 撤销一次本地commit。 当这个commit没有父提交时无法使用。此时应该使用 git update-ref -d HEAD 。

如果想不撤回，且改变原来的commit信息，可以在暂存新改动之后，使用git commit --amend --no-edit 将新的改动直接追加到上一次提交中。


## 相关

- [[跨设备文件级实时同步]]
- [[CI和CD]]
- [[GitHubFork]]
- [[git 分支]]
- [[gitattributes]]
- [[gitkeep]]
- [[Shell 指令]]
