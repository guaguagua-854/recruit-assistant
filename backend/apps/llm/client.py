"""
LLM 统一接口层
支持 OpenAI 兼容格式 和 Anthropic 兼容格式（MiniMax等）
provider=minimax 时自动使用 Anthropic SDK
"""
import json
import re
from django.conf import settings


class LLMClient:
    def __init__(self, provider=None, api_key=None, model=None, base_url=None):
        cfg = settings.LLM_CONFIG
        self.provider = provider or cfg.get('provider', 'deepseek')
        self.api_key = api_key or cfg.get('api_key', '')
        self.model = model or cfg.get('model', 'claude-sonnet-4-5')
        self.base_url = base_url or cfg.get('base_url', 'https://api.minimaxi.com/anthropic')
        self._client = None

    def _is_anthropic_provider(self):
        """判断是否使用 Anthropic 兼容接口"""
        return self.provider in ('minimax', 'anthropic') or 'anthropic' in self.base_url

    def _get_client(self):
        if not self._client:
            if self._is_anthropic_provider():
                import anthropic
                self._client = anthropic.Anthropic(
                    api_key=self.api_key,
                    base_url=self.base_url,
                )
            else:
                from openai import OpenAI
                self._client = OpenAI(
                    api_key=self.api_key,
                    base_url=self.base_url,
                )
        return self._client

    def chat(self, messages: list, temperature: float = 0.7, max_tokens: int = 4096) -> str:
        client = self._get_client()

        if self._is_anthropic_provider():
            # Anthropic 格式：system 消息单独传，其余为 user/assistant 交替
            system_prompt = ""
            filtered_messages = []
            for msg in messages:
                if msg['role'] == 'system':
                    system_prompt = msg['content']
                else:
                    filtered_messages.append(msg)

            kwargs = dict(
                model=self.model,
                max_tokens=max_tokens,
                messages=filtered_messages,
                thinking={"type": "disabled"},
            )
            if system_prompt:
                kwargs['system'] = system_prompt

            response = client.messages.create(**kwargs)
            # content 可能包含 ThinkingBlock（思考过程）和 TextBlock（实际回复）
            # 只提取 TextBlock 的文本，拼接返回
            text_parts = []
            for block in response.content:
                if hasattr(block, 'text'):
                    text_parts.append(block.text)
            return '\n'.join(text_parts) if text_parts else ''
        else:
            # OpenAI 兼容格式
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content

    def chat_json(self, messages: list, temperature: float = 0.3) -> dict:
        content = self.chat(messages, temperature=temperature)
        # 提取 JSON 内容（兼容 markdown 代码块）
        json_match = re.search(r'```(?:json)?\s*([\s\S]+?)\s*```', content)
        if json_match:
            content = json_match.group(1)
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # 尝试找到 JSON 对象
            obj_match = re.search(r'\{[\s\S]+\}', content)
            if obj_match:
                return json.loads(obj_match.group(0))
            raise ValueError(f'LLM 返回内容无法解析为 JSON: {content[:200]}')

    def get_info(self) -> dict:
        return {
            'provider': self.provider,
            'model': self.model,
            'base_url': self.base_url,
            'configured': bool(self.api_key),
        }


# 全局默认客户端
_default_client = None


def get_llm_client() -> LLMClient:
    global _default_client
    if _default_client is None:
        _default_client = LLMClient()
    return _default_client


def reset_llm_client():
    global _default_client
    _default_client = None
