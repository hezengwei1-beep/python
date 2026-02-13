# 🎬 Python视频编辑学习指南

## 概述

虽然我不能直接剪辑视频文件，但我可以帮您：
- 编写视频处理脚本
- 创建自动化视频编辑工具
- 提供视频处理的技术指导

## 安装依赖

首先安装必要的Python库：

```bash
pip install moviepy opencv-python numpy Pillow
```

或者使用项目中的requirements.txt：

```bash
pip install -r requirements.txt
```

## 基础视频操作

### 1. 视频信息查看

```python
from moviepy.editor import VideoFileClip

def show_video_info(video_path):
    clip = VideoFileClip(video_path)
    print(f"时长: {clip.duration}秒")
    print(f"分辨率: {clip.size}")
    print(f"FPS: {clip.fps}")
    print(f"有音频: {clip.audio is not None}")
    clip.close()
```

### 2. 视频裁剪

```python
def trim_video(input_path, output_path, start_time, end_time):
    clip = VideoFileClip(input_path)
    trimmed = clip.subclip(start_time, end_time)
    trimmed.write_videofile(output_path)
    clip.close()
    trimmed.close()
```

### 3. 调整视频尺寸

```python
def resize_video(input_path, output_path, width, height):
    clip = VideoFileClip(input_path)
    resized = clip.resize((width, height))
    resized.write_videofile(output_path)
    clip.close()
    resized.close()
```

### 4. 调整播放速度

```python
def change_speed(input_path, output_path, speed_factor):
    clip = VideoFileClip(input_path)
    speed_clip = clip.speedx(speed_factor)
    speed_clip.write_videofile(output_path)
    clip.close()
    speed_clip.close()
```

### 5. 添加音频

```python
def add_audio(video_path, audio_path, output_path):
    video = VideoFileClip(video_path)
    audio = AudioFileClip(audio_path)
    final_video = video.set_audio(audio)
    final_video.write_videofile(output_path)
    video.close()
    audio.close()
    final_video.close()
```

### 6. 提取音频

```python
def extract_audio(video_path, audio_path):
    clip = VideoFileClip(video_path)
    if clip.audio:
        clip.audio.write_audiofile(audio_path)
    clip.close()
```

### 7. 合并视频

```python
from moviepy.editor import concatenate_videoclips

def merge_videos(video_paths, output_path):
    clips = [VideoFileClip(path) for path in video_paths]
    final_video = concatenate_videoclips(clips)
    final_video.write_videofile(output_path)
    
    for clip in clips:
        clip.close()
    final_video.close()
```

## 高级功能

### 1. 视频特效

```python
from moviepy.video.fx import resize, crop, speedx
from moviepy.audio.fx import volumex

# 裁剪视频区域
def crop_video(input_path, output_path, x1, y1, x2, y2):
    clip = VideoFileClip(input_path)
    cropped = clip.crop(x1=x1, y1=y1, x2=x2, y2=y2)
    cropped.write_videofile(output_path)
    clip.close()
    cropped.close()

# 调整音量
def adjust_volume(input_path, output_path, volume_factor):
    clip = VideoFileClip(input_path)
    if clip.audio:
        clip = clip.volumex(volume_factor)
    clip.write_videofile(output_path)
    clip.close()
```

### 2. 创建视频

```python
import numpy as np
from moviepy.editor import VideoClip

def create_color_video(output_path, duration=5):
    def make_frame(t):
        # 创建彩色帧
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        frame[:, :, 0] = int(128 + 127 * np.sin(t))  # 红色
        frame[:, :, 1] = int(128 + 127 * np.sin(t + 2*np.pi/3))  # 绿色
        frame[:, :, 2] = int(128 + 127 * np.sin(t + 4*np.pi/3))  # 蓝色
        return frame
    
    clip = VideoClip(make_frame, duration=duration)
    clip.write_videofile(output_path, fps=24)
    clip.close()
```

### 3. 批量处理

```python
import os
from pathlib import Path

def batch_resize_videos(input_folder, output_folder, width, height):
    """批量调整视频尺寸"""
    input_path = Path(input_folder)
    output_path = Path(output_folder)
    output_path.mkdir(exist_ok=True)
    
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv']
    
    for video_file in input_path.iterdir():
        if video_file.suffix.lower() in video_extensions:
            output_file = output_path / f"resized_{video_file.name}"
            resize_video(str(video_file), str(output_file), width, height)
            print(f"处理完成: {video_file.name}")
```

## 使用示例

### 命令行使用

```bash
# 裁剪视频
python video_editor.py input.mp4 --trim 10 30 --output trimmed.mp4

# 调整尺寸
python video_editor.py input.mp4 --resize 1280 720 --output resized.mp4

# 调整速度
python video_editor.py input.mp4 --speed 2.0 --output fast.mp4

# 添加音频
python video_editor.py input.mp4 --audio music.mp3 --output with_audio.mp4

# 提取音频
python video_editor.py input.mp4 --extract-audio audio.mp3
```

### 交互式使用

```bash
python simple_video_processor.py
```

## 常见问题

### 1. 内存不足
- 处理大视频时，考虑分段处理
- 降低输出分辨率
- 使用更高效的编码格式

### 2. 处理速度慢
- 使用GPU加速（如果可用）
- 降低输出质量
- 使用更快的编码器

### 3. 格式兼容性
- 确保输入格式受支持
- 使用通用输出格式（如MP4）
- 检查编解码器支持

## 进阶学习

### 1. OpenCV视频处理
```python
import cv2

def process_with_opencv(input_path, output_path):
    cap = cv2.VideoCapture(input_path)
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, 20.0, (640,480))
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        # 在这里添加处理逻辑
        processed_frame = cv2.resize(frame, (640, 480))
        
        out.write(processed_frame)
    
    cap.release()
    out.release()
```

### 2. 视频分析
```python
def analyze_video(video_path):
    clip = VideoFileClip(video_path)
    
    # 获取关键帧
    frames = []
    for t in range(0, int(clip.duration), 1):  # 每秒一帧
        frame = clip.get_frame(t)
        frames.append(frame)
    
    # 分析亮度变化
    brightness = [frame.mean() for frame in frames]
    
    clip.close()
    return brightness
```

## 项目文件说明

- `video_editor.py` - 完整的视频编辑器，支持命令行和交互式操作
- `simple_video_processor.py` - 简单的视频处理示例
- `VIDEO_EDITING_GUIDE.md` - 本学习指南

## 下一步

1. 安装依赖并运行示例
2. 尝试处理自己的视频文件
3. 学习更多高级功能
4. 创建自定义视频处理脚本

记住：视频处理可能需要较长时间，请耐心等待处理完成！
