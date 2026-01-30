"""
AI处理模块 - 支持Claude和OpenAI
负责重要性判定、结构化提取、中英文快讯生成
"""

import json
import logging
from typing import Dict, Optional, List

logger = logging.getLogger(__name__)


class AIProcessor:
    """AI处理器 - 支持Claude和OpenAI"""
    
    def __init__(self, api_key: str, provider: str = "openai", model: str = None):
        """
        初始化AI处理器
        provider: "openai" 或 "claude"
        model: 模型名称，如果不指定则使用默认值
        """
        self.provider = provider.lower()
        self.api_key = api_key
        
        if self.provider == "openai":
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=api_key)
                self.model = model or "gpt-4o"  # 默认使用GPT-4o
                logger.info(f"OpenAI处理器初始化: {self.model}")
            except ImportError:
                raise ImportError("请安装openai: pip install openai")
                
        elif self.provider == "claude":
            try:
                import anthropic
                self.client = anthropic.Anthropic(api_key=api_key)
                self.model = model or "claude-sonnet-4-20250514"
                logger.info(f"Claude处理器初始化: {self.model}")
            except ImportError:
                raise ImportError("请安装anthropic: pip install anthropic")
        else:
            raise ValueError(f"不支持的provider: {provider}，请使用 'openai' 或 'claude'")
    
    def _call_api(self, prompt: str, max_tokens: int = 1000) -> str:
        """统一的API调用接口"""
        try:
            if self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "你是一个专业的金融新闻编辑。"},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=max_tokens,
                    temperature=0.3
                )
                return response.choices[0].message.content
                
            elif self.provider == "claude":
                message = self.client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens,
                    messages=[{"role": "user", "content": prompt}]
                )
                return message.content[0].text
                
        except Exception as e:
            logger.error(f"API调用失败 ({self.provider}): {str(e)}")
            raise
    
    def process_news(self, news_item: Dict) -> Optional[Dict]:
        """
        处理单条新闻
        返回: 处理结果字典 或 None（如果不重要）
        """
        try:
            # 步骤1: 重要性判定
            is_important, reason = self._assess_importance(news_item)
            
            if not is_important:
                logger.debug(f"✗ AI判定不重要: {news_item['title'][:50]} - {reason}")
                return None
            
            # 步骤2: 结构化提取
            structured_data = self._extract_structure(news_item)
            
            if not structured_data:
                logger.warning(f"✗ 结构化提取失败: {news_item['title'][:50]}")
                return None
            
            # 步骤3: 生成中英文快讯
            brief_cn, brief_en = self._generate_briefing(news_item, structured_data)
            
            result = {
                'is_important': True,
                'structured_data': structured_data,
                'brief_cn': brief_cn,
                'brief_en': brief_en,
                'logic_signature': self._create_logic_signature(structured_data)
            }
            
            logger.info(f"✓ AI处理成功: {news_item['title'][:50]}")
            return result
            
        except Exception as e:
            logger.error(f"AI处理异常: {str(e)}")
            return None
    
    def _assess_importance(self, news_item: Dict) -> tuple[bool, str]:
        """
        重要性判定
        返回: (是否重要, 原因)
        """
        
        prompt = f"""你是一个加密货币和全球金融新闻编辑。请判断以下新闻是否重要到需要推送。

**新闻标题**: {news_item['title']}
**新闻来源**: {news_item['source_name']} ({news_item['source_tier']})
**内容**: {news_item.get('content', '')[:500]}

**判定标准**（满足任一即为重要）：
1. **权威性**: 是否为官方机构（SEC/Fed/ECB等）或市场核心角色（Binance/BlackRock等）发布？
2. **事件性**: 是否有明确动作（发行、批准、制裁、调整利率、上线产品、重大收购）？
3. **数据性**: 是否有超出预期的数据波动（价格>5%、TVL大幅变化、大额清算）？
4. **政策性**: 是否涉及监管政策变化？

**严格排除**：
- 分析评论、市场预测、专家观点
- 背景科普、教育内容
- 无事实支撑的猜测
- KOL个人观点
- 营销推广内容

请以JSON格式回复：
{{
  "important": true/false,
  "reason": "简短原因（不超过20字）",
  "confidence": 0-100
}}"""

        try:
            response_text = self._call_api(prompt, max_tokens=300)
            
            # 提取JSON
            response_text = self._extract_json(response_text)
            result = json.loads(response_text)
            
            return result.get('important', False), result.get('reason', '未知')
            
        except Exception as e:
            logger.error(f"重要性判定失败: {str(e)}")
            # Tier1来源默认重要
            if news_item.get('source_tier') == 'tier1':
                return True, "Tier1来源"
            return False, "判定失败"
    
    def _extract_structure(self, news_item: Dict) -> Optional[Dict]:
        """
        结构化提取
        返回: {subject, action, object, key_detail, tag}
        """
        
        prompt = f"""将以下新闻提取为结构化数据。

**新闻标题**: {news_item['title']}
**内容**: {news_item.get('content', '')[:800]}

请提取以下信息：
- **subject**: 主体/责任方（如：SEC、Binance、BlackRock、Powell）
- **action**: 动作（如：批准、发布、调整、上线、暂停）
- **object**: 客体（如：比特币ETF、利率、RWA产品、稳定币）
- **key_detail**: 关键数据（如：$65,000、+25个基点、$10亿规模）
- **tag**: 分类标签（从以下选择1-2个：RWA/Policy/Crypto/Macro/Binance）

以JSON格式回复：
{{
  "subject": "...",
  "action": "...",
  "object": "...",
  "key_detail": "...",
  "tag": "..."
}}"""

        try:
            response_text = self._call_api(prompt, max_tokens=500)
            response_text = self._extract_json(response_text)
            structured = json.loads(response_text)
            
            # 验证必填字段
            required_fields = ['subject', 'action', 'object']
            if not all(structured.get(f) for f in required_fields):
                return None
            
            return structured
            
        except Exception as e:
            logger.error(f"结构化提取失败: {str(e)}")
            return None
    
    def _generate_briefing(self, news_item: Dict, structured_data: Dict) -> tuple[str, str]:
        """
        生成中英文快讯
        返回: (中文快讯, 英文快讯)
        """
        
        prompt = f"""基于以下结构化数据，生成**极简快讯**。

**结构化数据**:
- 主体: {structured_data['subject']}
- 动作: {structured_data['action']}
- 客体: {structured_data['object']}
- 关键数据: {structured_data.get('key_detail', 'N/A')}
- 标签: {structured_data.get('tag', '')}

**原始标题**: {news_item['title']}

**生成要求**:
1. **中文快讯**: 100-180字，突出核心信息（主体+动作+数据），去除所有废话
2. **英文快讯**: 对应的英文版本，简洁有力
3. **风格**: 冷峻、客观、零情绪
4. **禁止**: "可能"、"或许"、"分析师认为"、"据悉"等模糊表达
5. **格式**: 直接说结果，不要前戏

**示例风格**:
❌ 错误: "在复杂的市场环境下，SEC经过慎重考虑后决定批准..."
✅ 正确: "SEC批准首个比特币现货ETF，规模$2.1亿"

以JSON格式回复：
{{
  "brief_cn": "中文快讯",
  "brief_en": "English brief"
}}"""

        try:
            response_text = self._call_api(prompt, max_tokens=800)
            response_text = self._extract_json(response_text)
            result = json.loads(response_text)
            
            brief_cn = result.get('brief_cn', '').strip()
            brief_en = result.get('brief_en', '').strip()
            
            return brief_cn, brief_en
            
        except Exception as e:
            logger.error(f"快讯生成失败: {str(e)}")
            # 降级：使用标题
            return news_item['title'], news_item['title']
    
    @staticmethod
    def _create_logic_signature(structured_data: Dict) -> str:
        """创建逻辑签名用于去重"""
        subject = structured_data.get('subject', '').lower()
        action = structured_data.get('action', '').lower()
        obj = structured_data.get('object', '').lower()
        return f"{subject}|{action}|{obj}"
    
    @staticmethod
    def _extract_json(text: str) -> str:
        """从文本中提取JSON"""
        # 移除markdown代码块标记
        text = text.replace('```json', '').replace('```', '').strip()
        
        # 尝试找到JSON对象
        start = text.find('{')
        end = text.rfind('}')
        
        if start != -1 and end != -1:
            return text[start:end+1]
        
        return text
    
    def batch_process(self, news_items: List[Dict], max_items: int = 10) -> List[Dict]:
        """
        批量处理新闻
        返回: 处理结果列表
        """
        results = []
        
        for i, news_item in enumerate(news_items[:max_items]):
            logger.info(f"处理 {i+1}/{min(len(news_items), max_items)}: {news_item['title'][:50]}")
            
            result = self.process_news(news_item)
            if result:
                result['original_news'] = news_item
                results.append(result)
        
        logger.info(f"批量处理完成: {len(results)}/{min(len(news_items), max_items)} 条重要")
        return results
