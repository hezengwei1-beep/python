---
feishu_doc_id: D9PEd1tSVoMC8nxO149cHPEbnRc
feishu_node_token: O1rMwOJZAi4MB3khsu5cvpbznIb
feishu_path: 0 Inbox（临时收集）/ChatGPT-Mac 文件与文件夹系统化管理（整体方案）.md
tags:
- inbox
- ChatGPT-Mac 文件与文件夹系统化管理 整体方案
type: moc
---
# 目标与原则

- 可发现性优先（Search-first）：用 Spotlight（聚焦搜索）+ Smart Folder（智能文件夹）+ Tag（标签）> 过深的多层目录。
- 单一真相源（Single Source of Truth）：工作与个人各一套主架构，杜绝同一文件多处存放。
- 轻量治理（Lightweight Governance）：每天 10 分钟收件箱清空，每周 30 分钟归档复盘。
- 命名即元数据（Name-as-Metadata）：用日期、类型、版本，确保一眼识别与排序稳定。


# 顶层目录架构（建议“双空间 + PARA”）

```plaintext
~/Work/                  # 工作
  10_Projects/           # 项目（Projects）
  20_Areas/              # 领域/职责（Areas）
  30_Resources/          # 资源/素材（Resources）
  40_Archive/            # 归档（Archive）

~/Life/                  # 个人
  10_Projects/
  20_Areas/
  30_Resources/
  40_Archive/

~/Assets/                # 通用资产库（设计模板、品牌物料、PPT母版、签名等）
~/Admin/                 # 行政与证照（Finance/Legal/HR/IDs）
~/Inbox/                 # 收件箱（统一落地）
~/Media/                 # 照片/视频（RAW、JPG、成片）
```

**放置建议：**

- 浏览器下载目录 → 指向 ~/Inbox/（避免 Downloads 变垃圾场）。
- 桌面 Desktop 仅放临时文件，启用 Stacks（堆栈）临时聚合。


# 命名规范（Naming Convention）

- 通用格式：YYYY-MM-DD_[对象]_[主题]_[类型]_[v01].ext
- 项目文件夹：P-YYYY-客户或品牌-主题
- 财务单据：INV_供应商_发票号_YYYYMMDD.pdf
- 会议纪要：YYYY-MM-DD_[会议名]_NOTE.md
- 图片/素材：YYYY-MM-活动_地点_####.jpg（#### 为序号）


# 标签体系（Finder Tags）

- 颜色（状态，Color Tags）
- 文字标签（Topic Tags）


# 智能文件夹（Smart Folder）清单（可直接创建）

- 未归档 7 天内文件：created:7 days ago .. now AND (tag:To-Process OR path:~/Inbox/)
- 合同待签（CTR 未 vFinal）：name:CTR AND NOT name:vFinal
- 发票待报销：name:INV OR tag:finance AND NOT tag:reimbursed
- 桌面>3 天未动：path:~/Desktop AND last opened date:< 3 days ago
- 大型文件 >1GB：size:>1 GB
- RAW 未出片：extension:CR3,NEF,ARW AND NOT tag:Developed
- 重复文件候选：name matches:"*copy*" OR name matches:"*副本*"


# 流程（SOP，Standard Operating Procedure 标准作业流程）

**每日（10 分钟）**

1. 打开 ~/Inbox/：
1. 清空桌面（Desktop）：留存 ≤10 个临时项
1. 检查“发票待报销”“合同待签”两个 Smart Folder

**每周（30 分钟，周五）**

1. 10_Projects/ 项目健康度盘点：更新里程碑文档
1. 20_Areas/ 维护 SOP/指标报表
1. 归档（Archive）：冻结完成项目 → 移动至 40_Archive/
1. 媒体 RAW → 成片，未处理加 tag:Develop 待下周

**每月（60 分钟）**

1. 存储与重复清理（Large & Duplicates）
1. 财务归档与凭证盘点（Admin/Finance）
1. 备份复核（Time Machine + 云端 + 异地）


# 自动化（Automation）

### A. 原生工具（No 3rd-party）

- Shortcuts（快捷指令）：
- Quick Actions（快速操作）：右键菜单中添加“批量重命名/加标签/转 PDF/压缩为 ZIP”。
- Folder Actions（文件夹操作，Automator/AppleScript）：监听 ~/Inbox/ 触发脚本处理。

### B. 第三方（如需更强）

- Hazel（文件规则引擎）：更强的“按内容/正则”匹配与动作编排。
- Alfred/Raycast（启动器）：文件定位、模糊搜索、批量动作。
- DaisyDisk（存储分析）/dupeGuru（重复查找）：容量治理与去重。


# 备份与同步（Backup & Sync）

- 3-2-1 原则：3 份副本、2 种介质、1 份异地。
- FileVault（磁盘加密）：打开，保护整盘数据。


# Finder 设置（Finder Preferences）

- 新建窗口打开位置：~/Work/10_Projects/
- 显示路径栏/状态栏/文件扩展名
- 视图默认：列表（List View）+ 显示“修改时间、大小、标签”列
- 启用 Desktop Stacks（堆栈）


# 安全与合规

- 工作/个人分离：敏感工作文件仅存 ~/Work/ 与企业云；个人仅在 ~/Life/。
- 合同/财务：关键件统一 ~/Admin/Legal、~/Admin/Finance；必要时用 Encrypted DMG。
- 密码与证照：用 1Password（密码管理器）保存，不要放明文在磁盘。


# 一次性落地步骤（1–2 小时）

1. 创建目录（见下方脚本）→ 设置 Downloads 指向 ~/Inbox/；Finder 视图与偏好设置。
1. 导入现有文件：以“年/项目/类型”逐批迁移；先迁 20% 形成手感。
1. 建立 3 个关键 Smart Folder（未归档 7 天、合同待签、发票待报销）。
1. 做 2 条 Shortcuts（发票归档、桌面清扫）。
1. 开启 Time Machine + FileVault；选定一个云盘作为“唯一”同步源。

# 初始化脚本（zsh，可直接粘贴到「终端 Terminal」）

```c
# 1) 目录
mkdir -p ~/Work/{10_Projects,20_Areas,30_Resources,40_Archive}
mkdir -p ~/Life/{10_Projects,20_Areas,30_Resources,40_Archive}
mkdir -p ~/Assets ~/Admin/{Finance/{Invoices/{2025,2026},Reports},Legal,HR,IDs}
mkdir -p ~/Inbox ~/Media/{Photos,Videos} ~/Media/Photos/{RAW,Exported}

# 2) 读我文件
echo "# 使用说明
- Inbox 每日清空：重命名→标签→移动至 PARA
- 每周五：项目复盘+归档
- 发票命名：INV_供应商_发票号_YYYYMMDD.pdf
" > ~/README_File_System.md

# 3) 修改截图保存位置（可选）
mkdir -p ~/Inbox/Screenshots
defaults write com.apple.screencapture location ~/Inbox/Screenshots && killall SystemUIServer
```


# 常用 Spotlight（聚焦搜索）语法示例

- kind:pdf name:CTR date:this month（本月合同 PDF）
- tag:finance kind:pdf（带 finance 标签的 PDF）
- modified:<=2025-08-01 name:*v0?（8 月 1 日前的早期版本文件）


# 成功标准（KPI）

- Inbox=0/天, Desktop ≤10 个临时项目
- 项目目录一致性 ≥95%（随机抽 20 个文件，命名/位置/标签达标≥19 个）
- 恢复演练：任意一份关键文件 < 30 秒可定位；Time Machine 恢复演练每季度 1 次。

## Contents

- [[Part1 贴合你现状的 iCloud 版重构方案]]
