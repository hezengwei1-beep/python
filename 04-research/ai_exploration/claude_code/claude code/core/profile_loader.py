"""
ProfileLoader - 个人档案加载器
负责加载、解析和监控个人档案文件，为AI Agent提供个性化上下文
"""

import os
import yaml
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
import re


class ProfileLoader:
    """个人档案加载器"""
    
    def __init__(self, profile_dir: str = "profile/"):
        """
        初始化档案加载器
        
        Args:
            profile_dir: 档案文件目录路径
        """
        self.profile_dir = Path(profile_dir)
        self.profiles = {}
        self.last_updated = {}
        
        # 确保profile目录存在
        self.profile_dir.mkdir(exist_ok=True)
        
        # 档案文件映射
        self.profile_files = {
            'personal': '个人概况.md',
            'style': '风格概况.md', 
            'health': '健康概况.md',
            'goals': '目标概况.md',
            'concept': '构想.md'
        }
    
    def load_all_profiles(self) -> Dict[str, Any]:
        """
        加载所有个人档案文件
        
        Returns:
            包含所有档案信息的字典
        """
        self.profiles = {}
        
        for profile_key, filename in self.profile_files.items():
            try:
                profile_data = self._load_single_profile(filename)
                if profile_data:
                    self.profiles[profile_key] = profile_data
                    self.last_updated[profile_key] = datetime.now()
                    print(f"✅ 成功加载档案: {filename}")
                else:
                    print(f"⚠️  档案文件为空或不存在: {filename}")
            except Exception as e:
                print(f"❌ 加载档案失败 {filename}: {str(e)}")
                self.profiles[profile_key] = {}
        
        return self.profiles
    
    def _load_single_profile(self, filename: str) -> Dict[str, Any]:
        """
        加载单个档案文件
        
        Args:
            filename: 档案文件名
            
        Returns:
            解析后的档案数据
        """
        file_path = self.profile_dir / filename
        
        if not file_path.exists():
            print(f"档案文件不存在: {file_path}")
            return {}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 解析Markdown格式的档案文件
            parsed_data = self._parse_markdown_profile(content)
            parsed_data['_metadata'] = {
                'filename': filename,
                'last_modified': file_path.stat().st_mtime,
                'file_size': file_path.stat().st_size
            }
            
            return parsed_data
            
        except Exception as e:
            print(f"读取档案文件错误 {filename}: {str(e)}")
            return {}
    
    def _parse_markdown_profile(self, content: str) -> Dict[str, Any]:
        """
        解析Markdown格式的档案内容
        
        Args:
            content: Markdown文件内容
            
        Returns:
            结构化的档案数据
        """
        data = {}
        current_section = None
        current_subsection = None
        
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            
            if not line:
                continue
                
            # 一级标题 (# 标题)
            if line.startswith('# '):
                current_section = 'title'
                data['title'] = line[2:].strip()
                
            # 二级标题 (## 标题)  
            elif line.startswith('## '):
                current_section = self._clean_section_name(line[3:].strip())
                data[current_section] = {}
                current_subsection = None
                
            # 三级标题 (### 标题)
            elif line.startswith('### '):
                if current_section:
                    current_subsection = self._clean_section_name(line[4:].strip())
                    data[current_section][current_subsection] = {}
                    
            # 列表项 (- 内容)
            elif line.startswith('- '):
                item_content = line[2:].strip()
                self._add_list_item(data, current_section, current_subsection, item_content)
                
            # 键值对 (key: value)
            elif ':' in line and not line.startswith('*'):
                self._add_key_value(data, current_section, current_subsection, line)
        
        return data
    
    def _clean_section_name(self, name: str) -> str:
        """清理章节名称，转换为有效的字典键"""
        # 移除特殊字符，转换为小写，用下划线替换空格
        cleaned = re.sub(r'[^\w\s]', '', name)
        cleaned = cleaned.lower().replace(' ', '_').replace('（', '').replace('）', '')
        return cleaned
    
    def _add_list_item(self, data: Dict, section: str, subsection: str, content: str):
        """添加列表项到数据结构"""
        if not section:
            return
            
        target = data.get(section, {})
        if subsection and subsection in target:
            target = target[subsection]
            
        # 如果是列表项，添加到列表中
        if 'items' not in target:
            target['items'] = []
        target['items'].append(content)
    
    def _add_key_value(self, data: Dict, section: str, subsection: str, line: str):
        """添加键值对到数据结构"""
        if ':' not in line:
            return
            
        key, value = line.split(':', 1)
        key = self._clean_section_name(key.strip())
        value = value.strip()
        
        # 清理值中的方括号提示
        if value.startswith('[') and value.endswith(']'):
            value = value[1:-1].strip()
        
        if not section:
            data[key] = value
            return
            
        if section not in data:
            data[section] = {}
            
        target = data[section]
        if subsection and subsection in target:
            target = target[subsection]
            
        target[key] = value
    
    def get_agent_context(self, agent_type: str) -> Dict[str, Any]:
        """
        为特定Agent获取相关的档案上下文
        
        Args:
            agent_type: Agent类型 (NewsAgent, FashionAgent等)
            
        Returns:
            该Agent相关的档案数据
        """
        # Agent与档案的关联映射
        context_mapping = {
            'NewsAgent': ['personal', 'goals'],
            'FashionAgent': ['style', 'personal'],
            'CoachAgent': ['health', 'goals', 'personal'],
            'ReporterAgent': ['goals', 'personal'],
            'ReflectionAgent': ['goals', 'personal', 'health', 'style']
        }
        
        relevant_profiles = context_mapping.get(agent_type, ['personal'])
        context = {}
        
        for profile_key in relevant_profiles:
            if profile_key in self.profiles:
                context[profile_key] = self.profiles[profile_key]
        
        return context
    
    def check_updates(self) -> Dict[str, bool]:
        """
        检查档案文件是否有更新
        
        Returns:
            各档案文件的更新状态
        """
        updates = {}
        
        for profile_key, filename in self.profile_files.items():
            file_path = self.profile_dir / filename
            
            if file_path.exists():
                current_mtime = file_path.stat().st_mtime
                stored_mtime = self.profiles.get(profile_key, {}).get('_metadata', {}).get('last_modified', 0)
                updates[profile_key] = current_mtime > stored_mtime
            else:
                updates[profile_key] = False
        
        return updates
    
    def reload_updated_profiles(self) -> List[str]:
        """
        重新加载已更新的档案文件
        
        Returns:
            已重新加载的档案列表
        """
        updates = self.check_updates()
        reloaded = []
        
        for profile_key, is_updated in updates.items():
            if is_updated:
                filename = self.profile_files[profile_key]
                try:
                    profile_data = self._load_single_profile(filename)
                    if profile_data:
                        self.profiles[profile_key] = profile_data
                        self.last_updated[profile_key] = datetime.now()
                        reloaded.append(profile_key)
                        print(f"🔄 重新加载档案: {filename}")
                except Exception as e:
                    print(f"❌ 重新加载失败 {filename}: {str(e)}")
        
        return reloaded
    
    def get_profile_summary(self) -> Dict[str, Any]:
        """
        获取档案概要信息
        
        Returns:
            档案概要数据
        """
        summary = {
            'total_profiles': len(self.profiles),
            'loaded_profiles': list(self.profiles.keys()),
            'last_updated': self.last_updated,
            'profile_sizes': {}
        }
        
        for key, data in self.profiles.items():
            if isinstance(data, dict):
                summary['profile_sizes'][key] = len(str(data))
        
        return summary
    
    def validate_profiles(self) -> Dict[str, List[str]]:
        """
        验证档案完整性
        
        Returns:
            验证结果，包含缺失字段等信息
        """
        validation_results = {}
        
        # 定义每个档案的必需字段
        required_fields = {
            'personal': ['基本信息', '生活作息', '兴趣偏好'],
            'style': ['基本体型信息', '风格定位', '色彩偏好'],
            'health': ['基础健康信息', '运动状况', '饮食习惯'],
            'goals': ['人生愿景', '年度目标', '月度目标']
        }
        
        for profile_key, fields in required_fields.items():
            missing_fields = []
            if profile_key in self.profiles:
                profile_data = self.profiles[profile_key]
                for field in fields:
                    field_key = self._clean_section_name(field)
                    if field_key not in profile_data:
                        missing_fields.append(field)
            else:
                missing_fields = fields
                
            validation_results[profile_key] = missing_fields
        
        return validation_results


def main():
    """测试ProfileLoader功能"""
    loader = ProfileLoader()
    
    print("📁 开始加载个人档案...")
    profiles = loader.load_all_profiles()
    
    print(f"\n📊 档案概要:")
    summary = loader.get_profile_summary()
    for key, value in summary.items():
        print(f"  {key}: {value}")
    
    print(f"\n🔍 档案验证:")
    validation = loader.validate_profiles()
    for profile_key, missing_fields in validation.items():
        if missing_fields:
            print(f"  {profile_key}: 缺失字段 {missing_fields}")
        else:
            print(f"  {profile_key}: ✅ 完整")
    
    # 测试Agent上下文获取
    print(f"\n🤖 Agent上下文测试:")
    for agent_type in ['NewsAgent', 'FashionAgent', 'CoachAgent']:
        context = loader.get_agent_context(agent_type)
        print(f"  {agent_type}: {list(context.keys())}")


if __name__ == "__main__":
    main()