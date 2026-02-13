# 微信聊天记录分析工具

这是一个用于分析和提取微信Mac版聊天记录中有价值信息的Python工具。

## 功能特性

1. **自动查找微信数据目录** - 自动定位Mac上微信的存储位置
2. **数据库结构分析** - 分析微信聊天记录数据库的结构（数据库已加密，需要特殊处理）
3. **文件统计分析** - 分析MessageTemp目录中的文件（文本、图片、视频、文档等）
4. **关键词提取** - 从文本文件中提取热门关键词
5. **生成分析报告** - 生成JSON格式的详细分析报告

## 使用方法

### 基本使用

```bash
python3 wechat_analyzer.py
```

### 分析所有用户目录

修改脚本中的 `analyze_all_users=True` 参数，或者直接编辑代码：

```python
analyzer = WeChatAnalyzer(analyze_all_users=True)
```

### 指定特定目录

```python
from pathlib import Path
analyzer = WeChatAnalyzer(base_path=Path("你的微信数据目录路径"))
```

## 输出说明

脚本会生成 `wechat_report.json` 文件，包含以下信息：

- **分析时间** - 分析执行的时间
- **数据库路径** - 微信数据目录路径
- **消息数据库数量** - 找到的消息数据库文件数量
- **联系人数量** - 提取的联系人数量（如果数据库未加密）
- **消息总数** - 提取的消息数量（如果数据库未加密）
- **文件统计** - MessageTemp目录中的文件统计信息
  - 总文件数
  - 文件类型分布
  - 总大小
  - 各类文件数量（文本、图片、视频等）
- **热门关键词** - 从消息中提取的关键词（如果可访问）
- **文件关键词** - 从文本文件中提取的关键词

## 注意事项

1. **数据库加密** - 微信Mac版的数据库使用WCDB格式加密，直接读取会失败。需要使用专门的解密工具或方法。

2. **权限要求** - 脚本需要读取微信数据目录的权限，可能需要授予终端或Python访问权限。

3. **数据安全** - 分析过程只读取数据，不会修改或删除任何文件。

4. **性能考虑** - 如果MessageTemp目录很大（如100GB+），分析可能需要较长时间。

## 微信数据目录位置

Mac系统上微信数据通常存储在：
```
~/Library/Containers/com.tencent.xinWeChat/Data/Library/Application Support/com.tencent.xinWeChat/2.0b4.0.9/
```

## 数据库解密

要解密微信数据库，可以使用以下方法：

1. **使用开源工具** - 如 `wechat-dump` 等工具
2. **从Keychain获取密钥** - 微信可能将密钥存储在系统Keychain中
3. **使用微信官方导出功能** - 通过微信设置中的备份功能导出数据

## 扩展功能

可以在此基础上添加：
- 聊天记录时间线分析
- 联系人活跃度统计
- 文件类型分布可视化
- 关键词云图生成
- 导出为Excel或CSV格式

## 依赖

- Python 3.6+
- 标准库：sqlite3, json, re, pathlib, collections, subprocess

## 许可证

MIT License
