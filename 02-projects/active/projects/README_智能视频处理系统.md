# 🎬 智能视频处理系统

## 功能特性

### 1. 智能镜头检测
- 基于直方图分析的镜头切换检测
- 自动过滤过短或过长的片段
- 可配置的检测敏感度

### 2. 精彩片段选择
- 基于亮度和运动量的质量评分
- 自动选择最佳片段
- 支持自定义选择规则

### 3. 自动配乐系统
- 智能音乐长度适配（循环/裁剪）
- 音量控制和淡入淡出效果
- 支持多种音频格式

### 4. 批量处理
- 支持目录批量处理
- 自动生成输出文件
- 进度显示和错误处理

## 使用方法

### 单文件处理
```bash
# 基本处理
python smart_video_processor.py --input DJI_0067.MP4

# 添加背景音乐
python smart_video_processor.py --input DJI_0067.MP4 --music 范玮琪-全世界失眠.mp3

# 自定义输出文件名
python smart_video_processor.py --input DJI_0067.MP4 --output my_highlight --music bgm.mp3
```

### 批量处理
```bash
# 批量处理目录中的所有视频
python smart_video_processor.py --input ./videos --batch

# 批量处理并添加背景音乐
python smart_video_processor.py --input ./videos --music bgm.mp3 --batch
```

### 使用配置文件
```bash
# 使用自定义配置
python smart_video_processor.py --input video.mp4 --config config.json
```

## 配置文件说明

`config.json` 文件包含以下配置项：

```json
{
  "shot_detection": {
    "threshold": 0.5,        // 镜头切换敏感度 (0.1-1.0)
    "min_length": 1.5,       // 最短片段时长(秒)
    "max_length": 25.0       // 最长片段时长(秒)
  },
  "highlight_selection": {
    "min_brightness": 15,    // 最小亮度阈值
    "max_clips": 15,         // 最多保留片段数
    "prefer_motion": true    // 是否偏好运动片段
  },
  "audio": {
    "bgm_volume": 0.7,       // 背景音乐音量 (0.0-1.0)
    "fade_in": 1.5,          // 淡入时长(秒)
    "fade_out": 2.0          // 淡出时长(秒)
  },
  "output": {
    "resolution": [1920, 1080], // 输出分辨率
    "fps": 30,               // 输出帧率
    "codec": "libx264"       // 编码器
  }
}
```

## 输出文件

- 处理后的视频保存在 `output/` 目录
- 文件名格式：`原文件名_highlight.mp4`
- 带配乐版本：`原文件名_highlight_with_bgm.mp4`

## 高级功能

### 1. 自定义质量评分
可以修改 `analyze_clip_quality` 方法来实现更复杂的质量评分算法。

### 2. 多种输出风格
- 快速剪辑：保留所有检测到的片段
- 精选合集：只保留高质量片段
- 节奏剪辑：根据音乐节拍调整片段长度

### 3. 扩展功能
- 自动字幕生成
- 转场效果添加
- 多轨道音频混合
- 色彩校正和滤镜

## 性能优化

- 使用多线程处理大文件
- 内存优化，避免大文件内存溢出
- 支持断点续传和增量处理

## 故障排除

### 常见问题
1. **NumPy版本冲突**：确保使用 `numpy==1.26.4`
2. **内存不足**：减少 `max_clips` 或降低分辨率
3. **处理速度慢**：调整 `threshold` 参数或使用更快的编码器

### 调试模式
```bash
# 启用详细日志
python smart_video_processor.py --input video.mp4 --config config.json -v
```

## 扩展开发

系统采用模块化设计，可以轻松扩展：
- 添加新的镜头检测算法
- 实现AI驱动的片段选择
- 集成更多音视频处理库
- 开发Web界面或GUI应用
