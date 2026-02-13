---
id: DC-<% tp.date.now('YYYYMMDD') %>-<% tp.user.seq() %>
project: <% tp.file.folder(true).split('/').slice(-1)[0] %>
status: draft
tags: [decision, ops]
created: <% tp.date.now('YYYY-MM-DDTHH:mm:ss') %>
updated: <% tp.date.now('YYYY-MM-DDTHH:mm:ss') %>
type: decision-card
decision_date: <% tp.date.now('YYYY-MM-DDTHH:mm:ss') %>
stakeholders: []
alternatives: []
criteria: []
---

# 决策卡片 — <% tp.file.title %>

## 背景
<!-- 决策的背景和上下文 -->

## 问题陈述
<!-- 需要解决的具体问题 -->

## 决策选项
<!-- 可选的解决方案 -->
- **选项A**: 
  - 优点: 
  - 缺点: 
- **选项B**: 
  - 优点: 
  - 缺点: 
- **选项C**: 
  - 优点: 
  - 缺点: 

## 决策标准
<!-- 评估选项的标准 -->
- 
- 
- 

## 推荐方案
<!-- 推荐的解决方案及理由 -->

## 实施计划
<!-- 具体的实施步骤 -->
- [ ] 
- [ ] 
- [ ] 

## 相关链接
- 项目: [[<% tp.file.folder(true).split('/').slice(-1)[0] %>]]
- 相关文档: 

---
*创建时间: <% tp.date.now('YYYY-MM-DD HH:mm:ss') %>*
