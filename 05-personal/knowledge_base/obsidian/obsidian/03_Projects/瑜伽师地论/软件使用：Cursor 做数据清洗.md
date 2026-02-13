---
feishu_doc_id: Qvved2giwoXQiwx4lf8cYLwPncN
feishu_node_token: NZM5wKj3fiAAsakqXM1caEjAnBe
synced_at: '2026-02-10 00:24:25'
title: 软件使用：Cursor 做数据清洗
feishu_path: 1. Projects 项目/项目：瑜伽师地论/历史资料/学习指南-音频资料/软件使用：Cursor 做数据清洗.md
tags:
- projects
- 瑜伽师地论
- 历史资料
- 学习指南-音频资料
---

可以！**Cursor** 其实是基于 VS Code 的二次开发（把 AI Copilot 深度集成进去），所以它继承了 VS Code 的全部「查找-替换 + 正则 + 多文件批处理」功能。你只要把上面那 4 条正则搬过来，用 Cursor 的全局搜索面板操作即可。下面给一份 **逐步点击版** + **AI 提升效率版**，两种做法任选。


## 方案 1｜纯 GUI 操作（和 VS Code 几乎一样）


## 方案 2｜“让 AI 帮我批量清洗”——Cursor Chat

Cursor 最大亮点是侧边 **Chat** 面板能直接操作当前选定文件或整个工作区。
 如果你不想手动敲正则，可以让 AI 自动跑。

1. 打开 Chat：右侧边栏点击 “Chat”。
1. Prompt（一次发完）：

```plaintext
对整个工作区运行以下清洗：
1) 删除所有“嗯”“啊”“对吧”等口头禅
2) 删除含有“互动”二字的方括号标记
3) 在中文句号/问号/感叹号后自动换行
4) 合并 3 行以上的空行为 1 行

请给出批量修改列表并自动保存。需要用正则保证精确匹配。
```

1. 确认：AI 会先展示 Diff 预览。点击 “Apply Changes” 即刻批量改文件。
1. Git 版本回溯：同样建议先 Initialize Repo，确保操作可撤销。


## 黑盒与可控性的平衡

- GUI 手动 → 100 % 知道自己改了什么，但要敲 4 次表达式。
- AI Batch → 只写自然语言，省事；如果文件上百个，Diff 预览也能快速比对。

根据你的舒适度任选其一——本质都是 **Cursor 的 VS Code 底层搜索引擎** 在执行，所以准确度与 VS Code 完全一致。


### 立即可做的小测试

1. 在 Cursor 中随便新建 dummy.txt，写 3 行含“嗯、对吧”并乱打标点的文字。
1. 用方案 1 或 2 跑一次正则 / Chat。
1. 若结果满意，再对真正的 transcripts_raw/*.md 全量执行。

有任何报错（比如正则无效、替换范围异常），把错误信息贴给我——我会给出对症调整。祝清洗顺利！