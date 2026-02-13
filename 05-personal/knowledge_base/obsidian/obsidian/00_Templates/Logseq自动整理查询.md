---
created: {{date:YYYY-MM-DD}}
tags: [logseq, 查询, 整理]
---

# Logseq 自动整理查询模板

## 📋 待整理内容查询

### 收件箱中的未整理文件
```clojure
#+BEGIN_QUERY
{:title "📥 收件箱待整理"
 :query [:find (pull ?b [*])
         :where
         [?b :block/path ?p]
  [(contains? ?p "01_Inbox")]]
 :result-transform (fn [result]
                     (sort-by (fn [h]
                                (get h :block/created-at)) > result))
 :collapsed? false}
#+END_QUERY
```

### 超过 90 天未更新的项目
```clojure
#+BEGIN_QUERY
{:title "📦 待归档项目（超过 90 天）"
 :query [:find (pull ?b [*])
         :where
         [?b :block/path ?p]
         [(contains? ?p "03_Projects")]
         [?b :block/created-at ?created]
         [(> (- (now) ?created) (* 90 86400000))]]
 :result-transform (fn [result]
                     (sort-by (fn [h]
                                (get h :block/created-at)) > result))
 :collapsed? false}
#+END_QUERY
```

### 缺少标签的页面
```clojure
#+BEGIN_QUERY
{:title "🏷️ 缺少标签的页面"
 :query [:find (pull ?p [*])
         :where
         [?p :block/page? true]
         (not [?p :block/tags _])]
 :result-transform (fn [result]
                     (sort-by (fn [h]
                                (get h :block/name)) result))
 :collapsed? false}
#+END_QUERY
```

### 孤立页面（无链接）
```clojure
#+BEGIN_QUERY
{:title "🔗 孤立页面（无引用）"
 :query [:find (pull ?p [*])
         :where
         [?p :block/page? true]
         (not-join [?p]
                   [?b :block/refs ?p])]
 :result-transform (fn [result]
                     (sort-by (fn [h]
                                (get h :block/name)) result))
 :collapsed? false}
#+END_QUERY
```

### 待办事项统计
```clojure
#+BEGIN_QUERY
{:title "✅ 待办事项统计"
 :query [:find (pull ?b [*])
         :where
         [?b :block/marker ?m]
         [(contains? #{"TODO" "DOING" "NOW" "LATER" "WAITING"} ?m)]]
 :result-transform (fn [result]
                     (group-by (fn [h]
                                (get h :block/marker)) result))
 :collapsed? false}
#+END_QUERY
```

### 本周创建的页面
```clojure
#+BEGIN_QUERY
{:title "📅 本周创建的页面"
 :query [:find (pull ?b [*])
         :where
         [?b :block/created-at ?created]
         [(> ?created (- (now) (* 7 86400000)))]]
 :result-transform (fn [result]
                     (sort-by (fn [h]
                                (get h :block/created-at)) > result))
 :collapsed? false}
#+END_QUERY
```

### 标签使用统计
```clojure
#+BEGIN_QUERY
{:title "🏷️ 标签使用统计"
 :query [:find ?tag (count ?b)
         :where
         [?b :block/tags ?tag]]
 :result-transform (fn [result]
                     (sort-by second > result))
 :collapsed? false}
#+END_QUERY
```

## 🔄 定期整理任务

### 每日整理
- [ ] 检查收件箱，整理新文件
- [ ] 更新待办事项状态
- [ ] 添加缺失的标签

### 每周整理
- [ ] 归档超过 90 天的项目
- [ ] 清理孤立页面
- [ ] 更新索引页面

### 每月整理
- [ ] 审查标签使用情况
- [ ] 合并重复内容
- [ ] 优化知识图谱连接
