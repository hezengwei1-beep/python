---
id: OP-<% tp.date.now('YYYY-[W]WW') %>-<% tp.user.seq() %>
project: <% tp.file.folder(true).split('/').slice(-1)[0] %>
status: draft
tags: [onepager, ops]
created: <% tp.date.now('YYYY-MM-DDTHH:mm:ss') %>
updated: <% tp.date.now('YYYY-MM-DDTHH:mm:ss') %>
type: one-pager
---

# One-Pager — <% tp.file.title %>

## 摘要
<!-- 一句话总结核心观点 -->

## 关键论点
<!-- 3-5个核心论点 -->
- 
- 
- 

## 证据/引用
<!-- 支持论点的数据和事实 -->
- 
- 
- 

## 决策与行动（5）
<!-- 具体的行动项 -->
- [ ] 
- [ ] 
- [ ] 
- [ ] 
- [ ] 

## 相关链接
- 项目: [[<% tp.file.folder(true).split('/').slice(-1)[0] %>]]
- 相关文档: 

---
*创建时间: <% tp.date.now('YYYY-MM-DD HH:mm:ss') %>*
