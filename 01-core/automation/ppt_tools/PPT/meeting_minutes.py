from typing import Optional
import os


class SimpleMeetingMinutesGenerator:
    """简单的本地会议纪要生成器（无需API）"""

    @staticmethod
    def generate_minutes(
        transcription: str,
        meeting_type: str = "general"
    ) -> dict:
        """
        基于规则的简单会议纪要生成

        Args:
            transcription: 转写文本
            meeting_type: 会议类型

        Returns:
            简单的会议纪要
        """
        lines = [line.strip() for line in transcription.split("\n") if line.strip()]

        # 简单分析
        speakers = []
        action_items = []
        topics = []

        # 提取发言人（如果有冒号）
        for line in lines:
            if "：" in line or ":" in line:
                speaker = line.split("：")[0].split(":")[0].strip()
                if speaker and len(speaker) < 10:
                    if speaker not in speakers:
                        speakers.append(speaker)

        # 提取可能的行动项关键词
        action_keywords = ["需要", "应该", "必须", "要", "will", "should", "must", "need to"]
        for line in lines:
            if any(kw in line for kw in action_keywords):
                if len(line) > 10 and len(line) < 200:
                    action_items.append(line.strip())

        # 提取话题（较长句子）
        for line in lines:
            if len(line) > 20 and "。" in line or "！" in line or "？" in line:
                topics.append(line.strip())

        content = f"""# 会议纪要

## 会议类型
{meeting_type}

## 参会人员
{', '.join(speakers) if speakers else '未识别到发言人'}

## 会议内容摘要
{transcription[:500]}...

## 主要议题
"""

        for i, topic in enumerate(topics[:5], 1):
            content += f"{i}. {topic}\n"

        content += """
## 行动项
"""
        if action_items:
            for i, item in enumerate(action_items[:5], 1):
                content += f"- [ ] {item}\n"
        else:
            content += "未识别到明确的行动项\n"

        return {
            "content": content,
            "format": "simple",
            "speakers": speakers,
            "topics": topics,
            "action_items": action_items
        }


class MeetingMinutesGenerator:
    """会议纪要生成器（支持本地和API模式）"""

    def __init__(self, api_key: Optional[str] = None, use_local: bool = True):
        """
        初始化会议纪要生成器

        Args:
            api_key: OpenAI API密钥
            use_local: 是否优先使用本地模式（无需API）
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.use_local = use_local and bool(self.api_key)
        self.simple_generator = SimpleMeetingMinutesGenerator()

        if self.api_key and not self.use_local:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.api_key)
        else:
            self.client = None

    def _ensure_client(self):
        """确保有API客户端"""
        if not self.client:
            raise ValueError(
                "OPENAI_API_KEY 未设置。\n"
                "请设置环境变量: export OPENAI_API_KEY='your-key'\n"
                "或传入 api_key 参数"
            )

    def generate_minutes(
        self,
        transcription: str,
        meeting_type: str = "general",
        output_format: str = "detailed"
    ) -> dict:
        """
        根据转写文本生成会议纪要
        """
        if self.use_local and self.client:
            self._ensure_client()
            prompt = self._build_prompt(meeting_type, output_format)

            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": "你是一个专业的会议纪要整理助手。请仔细分析会议内容，提取关键信息，生成结构清晰的会议纪要。"
                    },
                    {
                        "role": "user",
                        "content": f"{prompt}\n\n以下是会议转写内容：\n{transcription}"
                    }
                ],
                temperature=0.3
            )

            return self._parse_response(response.choices[0].message.content or "", output_format)
        else:
            # 使用本地简单生成器
            print("  使用本地简单生成器（无需API密钥）")
            return self.simple_generator.generate_minutes(transcription, meeting_type)

    def _build_prompt(self, meeting_type: str, output_format: str) -> str:
        """构建提示词"""
        base_prompt = """
请分析以下会议内容，生成会议纪要。

会议纪要应包含：
1. 会议基本信息（时间、参会人员、主题）
2. 讨论的主要议题
3. 关键决策和结论
4. 行动项（负责人、截止时间）
5. 待跟进事项
"""

        type_specific = {
            "brainstorming": "\n特别注意：\n- 列出所有提出的想法和创意\n- 标注创意来源\n- 标注初步评估",
            "decision": "\n特别注意：\n- 清晰列出需要决策的事项\n- 记录各方案的利弊分析\n- 明确最终决策",
            "weekly": "\n特别注意：\n- 上周工作回顾\n- 本周工作计划\n- 遇到的阻碍"
        }

        format_instructions = {
            "detailed": "请使用详细格式，包含完整段落描述。",
            "compact": "请使用紧凑格式。",
            "bullet": "请使用要点格式，每个要点用•开头。"
        }

        prompt = base_prompt
        prompt += type_specific.get(meeting_type, "")
        prompt += f"\n{format_instructions.get(output_format, '')}"

        return prompt

    def _parse_response(self, content: str, output_format: str) -> dict:
        """解析AI响应"""
        return {
            "content": content,
            "format": output_format,
            "raw": content
        }

    def generate_action_items(self, transcription: str) -> list[dict]:
        """提取行动项"""
        if self.use_local and self.client:
            self._ensure_client()
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": "你是一个专业的会议记录助手，专门提取会议中的行动项。"
                    },
                    {
                        "role": "user",
                        "content": f"""请从以下会议内容中提取所有行动项（JSON格式）：

{transcription}"""
                    }
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )

            import json
            result = json.loads(response.choices[0].message.content or "{}")
            return result.get("action_items", [])
        else:
            # 本地简单提取
            lines = [line.strip() for line in transcription.split("\n") if line.strip()]
            action_items = []
            action_keywords = ["需要", "应该", "必须", "要", "will", "should", "must"]

            for line in lines:
                if any(kw in line for kw in action_keywords):
                    action_items.append({
                        "task": line,
                        "assignee": None,
                        "deadline": None,
                        "priority": "中",
                        "status": "待开始"
                    })

            return action_items

    def generate_summary(self, transcription: str, max_words: int = 500) -> str:
        """生成会议摘要"""
        if self.use_local and self.client:
            self._ensure_client()
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": "你是一个专业的会议记录助手，负责生成简洁的会议摘要。"
                    },
                    {
                        "role": "user",
                        "content": f"请为以下会议内容生成{max_words}字以内的摘要：\n\n{transcription}"
                    }
                ],
                temperature=0.3
            )

            return response.choices[0].message.content or ""
        else:
            # 本地简单摘要
            return transcription[:max_words] + ("..." if len(transcription) > max_words else "")
