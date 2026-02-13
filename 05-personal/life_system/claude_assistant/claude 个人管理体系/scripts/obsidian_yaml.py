#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Obsidian YAML 处理脚本
用于批量处理 Front-matter 和文件操作
"""

import os
import sys
import re
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path
from ruamel.yaml import YAML
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ObsidianYAML:
    """Obsidian YAML 处理类"""
    
    def __init__(self, vault_path: Optional[str] = None):
        self.vault_path = vault_path or os.getenv('OBSIDIAN_VAULT_PATH')
        if not self.vault_path:
            raise ValueError("请配置 OBSIDIAN_VAULT_PATH 或传入 vault_path")
        
        self.yaml = YAML()
        self.yaml.preserve_quotes = True
        self.yaml.indent(mapping=2, sequence=4, offset=2)
    
    def read_file_frontmatter(self, file_path: str) -> Dict[str, Any]:
        """读取文件的 Front-matter"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 匹配 Front-matter
            frontmatter_match = re.match(r'^---\n(.*?)\n---\n', content, re.DOTALL)
            
            if frontmatter_match:
                yaml_content = frontmatter_match.group(1)
                frontmatter = self.yaml.load(yaml_content) or {}
                return frontmatter
            else:
                return {}
                
        except Exception as e:
            logger.error(f"读取文件 Front-matter 失败: {file_path}, {e}")
            return {}
    
    def write_file_frontmatter(self, file_path: str, frontmatter: Dict[str, Any], 
                              content: Optional[str] = None) -> bool:
        """写入文件的 Front-matter"""
        try:
            # 如果提供了内容，使用提供的内容；否则读取原文件内容
            if content is None:
                with open(file_path, 'r', encoding='utf-8') as f:
                    file_content = f.read()
            else:
                file_content = content
            
            # 移除现有的 Front-matter
            file_content = re.sub(r'^---\n.*?\n---\n', '', file_content, flags=re.DOTALL)
            
            # 生成新的 Front-matter
            yaml_content = self.yaml.dump(frontmatter)
            
            # 组合新内容
            new_content = f"---\n{yaml_content}---\n{file_content}"
            
            # 写入文件
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            logger.info(f"成功写入 Front-matter: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"写入文件 Front-matter 失败: {file_path}, {e}")
            return False
    
    def update_file_frontmatter(self, file_path: str, updates: Dict[str, Any]) -> bool:
        """更新文件的 Front-matter"""
        try:
            # 读取现有 Front-matter
            frontmatter = self.read_file_frontmatter(file_path)
            
            # 更新字段
            frontmatter.update(updates)
            
            # 写入更新后的 Front-matter
            return self.write_file_frontmatter(file_path, frontmatter)
            
        except Exception as e:
            logger.error(f"更新文件 Front-matter 失败: {file_path}, {e}")
            return False
    
    def create_one_pager_template(self, title: str, project: str, 
                                 template_type: str = "onepager") -> Dict[str, Any]:
        """创建 One-Pager 模板"""
        today = datetime.now()
        week_num = today.isocalendar()[1]
        
        template = {
            "id": f"OP-{today.year}-W{week_num:02d}-{self._generate_seq()}",
            "project": project,
            "status": "draft",
            "tags": [template_type, "ops"],
            "created": today.isoformat(),
            "updated": today.isoformat(),
            "type": "one-pager"
        }
        
        return template
    
    def create_decision_card_template(self, title: str, project: str) -> Dict[str, Any]:
        """创建决策卡片模板"""
        today = datetime.now()
        
        template = {
            "id": f"DC-{today.strftime('%Y%m%d')}-{self._generate_seq()}",
            "project": project,
            "status": "draft",
            "tags": ["decision", "ops"],
            "created": today.isoformat(),
            "updated": today.isoformat(),
            "type": "decision-card",
            "decision_date": today.isoformat(),
            "stakeholders": [],
            "alternatives": [],
            "criteria": []
        }
        
        return template
    
    def create_weekly_review_template(self, week_start: str) -> Dict[str, Any]:
        """创建周报模板"""
        week_start_date = datetime.strptime(week_start, "%Y-%m-%d")
        week_end_date = week_start_date.replace(day=week_start_date.day + 6)
        
        template = {
            "id": f"WR-{week_start_date.strftime('%Y%m%d')}",
            "type": "weekly-review",
            "status": "draft",
            "tags": ["review", "weekly"],
            "created": datetime.now().isoformat(),
            "updated": datetime.now().isoformat(),
            "week_start": week_start,
            "week_end": week_end_date.strftime("%Y-%m-%d"),
            "year": week_start_date.year,
            "week": week_start_date.isocalendar()[1]
        }
        
        return template
    
    def generate_one_pager_content(self, title: str, project: str) -> str:
        """生成 One-Pager 内容"""
        content = f"""# One-Pager — {title}

## 摘要
<!-- 一句话总结核心观点 -->

## 关键论点
<!-- 3-5个核心论点 -->

## 证据/引用
<!-- 支持论点的数据和事实 -->

## 决策与行动（5）
<!-- 具体的行动项 -->

## 相关链接
- 项目: [[{project}]]
- 相关文档: 

---
*创建时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        return content
    
    def generate_decision_card_content(self, title: str, project: str) -> str:
        """生成决策卡片内容"""
        content = f"""# 决策卡片 — {title}

## 背景
<!-- 决策的背景和上下文 -->

## 问题陈述
<!-- 需要解决的具体问题 -->

## 决策选项
<!-- 可选的解决方案 -->

## 决策标准
<!-- 评估选项的标准 -->

## 推荐方案
<!-- 推荐的解决方案及理由 -->

## 实施计划
<!-- 具体的实施步骤 -->

## 相关链接
- 项目: [[{project}]]
- 相关文档: 

---
*创建时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        return content
    
    def generate_weekly_review_content(self, week_start: str) -> str:
        """生成周报内容"""
        week_start_date = datetime.strptime(week_start, "%Y-%m-%d")
        week_end_date = week_start_date.replace(day=week_start_date.day + 6)
        
        content = f"""# 周报 — {week_start} 至 {week_end_date.strftime('%Y-%m-%d')}

## 本周完成
<!-- 本周完成的主要工作 -->

## 本周进展
<!-- 进行中的项目进展 -->

## 遇到的问题
<!-- 遇到的挑战和问题 -->

## 下周计划
<!-- 下周的重点工作 -->

## 关键指标
<!-- 本周的关键数据 -->

## 反思与改进
<!-- 本周的反思和改进点 -->

---
*创建时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        return content
    
    def create_file_with_template(self, file_path: str, frontmatter: Dict[str, Any], 
                                 content: str) -> bool:
        """使用模板创建文件"""
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # 写入文件
            return self.write_file_frontmatter(file_path, frontmatter, content)
            
        except Exception as e:
            logger.error(f"创建文件失败: {file_path}, {e}")
            return False
    
    def batch_update_frontmatter(self, directory: str, updates: Dict[str, Any], 
                                file_pattern: str = "*.md") -> int:
        """批量更新目录下文件的 Front-matter"""
        updated_count = 0
        
        try:
            dir_path = Path(directory)
            if not dir_path.exists():
                logger.error(f"目录不存在: {directory}")
                return 0
            
            for file_path in dir_path.rglob(file_pattern):
                if self.update_file_frontmatter(str(file_path), updates):
                    updated_count += 1
            
            logger.info(f"批量更新完成，共更新 {updated_count} 个文件")
            return updated_count
            
        except Exception as e:
            logger.error(f"批量更新失败: {e}")
            return updated_count
    
    def search_files_by_frontmatter(self, directory: str, criteria: Dict[str, Any], 
                                   file_pattern: str = "*.md") -> List[str]:
        """根据 Front-matter 条件搜索文件"""
        matching_files = []
        
        try:
            dir_path = Path(directory)
            if not dir_path.exists():
                logger.error(f"目录不存在: {directory}")
                return matching_files
            
            for file_path in dir_path.rglob(file_pattern):
                frontmatter = self.read_file_frontmatter(str(file_path))
                
                # 检查是否匹配所有条件
                matches = True
                for key, value in criteria.items():
                    if key not in frontmatter or frontmatter[key] != value:
                        matches = False
                        break
                
                if matches:
                    matching_files.append(str(file_path))
            
            logger.info(f"搜索完成，找到 {len(matching_files)} 个匹配文件")
            return matching_files
            
        except Exception as e:
            logger.error(f"搜索文件失败: {e}")
            return matching_files
    
    def add_bidirectional_links(self, file_path: str, links: List[str]) -> bool:
        """添加双向链接"""
        try:
            frontmatter = self.read_file_frontmatter(file_path)
            
            # 获取现有链接
            existing_links = frontmatter.get("links", [])
            
            # 添加新链接（去重）
            for link in links:
                if link not in existing_links:
                    existing_links.append(link)
            
            # 更新 Front-matter
            frontmatter["links"] = existing_links
            frontmatter["updated"] = datetime.now().isoformat()
            
            return self.write_file_frontmatter(file_path, frontmatter)
            
        except Exception as e:
            logger.error(f"添加双向链接失败: {file_path}, {e}")
            return False
    
    def _generate_seq(self) -> str:
        """生成序列号"""
        return datetime.now().strftime("%H%M%S")
    
    def create_project_structure(self, project_name: str) -> bool:
        """创建项目目录结构"""
        try:
            project_dir = Path(self.vault_path) / "20_PROJECTS" / project_name
            
            # 创建项目目录
            project_dir.mkdir(parents=True, exist_ok=True)
            
            # 创建项目索引文件
            index_file = project_dir / "README.md"
            if not index_file.exists():
                frontmatter = {
                    "id": f"PROJ-{project_name.upper()}",
                    "type": "project",
                    "status": "active",
                    "created": datetime.now().isoformat(),
                    "updated": datetime.now().isoformat()
                }
                
                content = f"""# {project_name}

## 项目概述
<!-- 项目的基本信息 -->

## 目标
<!-- 项目目标 -->

## 关键里程碑
<!-- 重要的时间节点 -->

## 相关文档
<!-- 项目相关文档链接 -->

---
*创建时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
                
                self.create_file_with_template(str(index_file), frontmatter, content)
            
            logger.info(f"项目结构创建成功: {project_dir}")
            return True
            
        except Exception as e:
            logger.error(f"创建项目结构失败: {e}")
            return False

# 工具函数
def create_quick_note(title: str, content: str, tags: List[str] = None, 
                     vault_path: Optional[str] = None) -> str:
    """快速创建笔记"""
    try:
        obsidian = ObsidianYAML(vault_path)
        
        # 生成文件名
        safe_title = re.sub(r'[^\w\s-]', '', title).strip()
        safe_title = re.sub(r'[-\s]+', '-', safe_title)
        filename = f"{safe_title}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        
        # 文件路径
        file_path = Path(obsidian.vault_path) / "40_LOGS" / filename
        
        # Front-matter
        frontmatter = {
            "title": title,
            "type": "note",
            "created": datetime.now().isoformat(),
            "updated": datetime.now().isoformat()
        }
        
        if tags:
            frontmatter["tags"] = tags
        
        # 创建文件
        if obsidian.create_file_with_template(str(file_path), frontmatter, content):
            return str(file_path)
        else:
            return ""
            
    except Exception as e:
        logger.error(f"快速创建笔记失败: {e}")
        return ""

if __name__ == "__main__":
    # 测试代码
    try:
        obsidian = ObsidianYAML()
        
        # 测试创建 One-Pager
        frontmatter = obsidian.create_one_pager_template("测试项目", "核心项目")
        content = obsidian.generate_one_pager_content("测试项目", "核心项目")
        
        print("One-Pager 模板:")
        print(frontmatter)
        print("\n内容:")
        print(content)
        
    except Exception as e:
        print(f"测试失败: {e}")
