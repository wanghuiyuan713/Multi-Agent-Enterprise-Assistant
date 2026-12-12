from openai import OpenAI
from app.config import settings

class ModelError(RuntimeError):
    pass

class DeepSeekClient:
    def __init__(self):
        self.client = None

    @property
    def ready(self):
        return bool(settings.api_key)

    def chat(self, system_prompt, user_prompt, temperature=0.2):
        if not self.ready:
            raise ModelError("尚未配置 DEEPSEEK_API_KEY。请复制 .env.example 为 .env 并填写 Key。")
        try:
            if self.client is None:
                self.client = OpenAI(api_key=settings.api_key, base_url=settings.base_url, timeout=90)
            response = self.client.chat.completions.create(
                model=settings.model,
                temperature=temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            text = response.choices[0].message.content
            if not text:
                raise ModelError("模型返回内容为空。")
            return text.strip()
        except ModelError:
            raise
        except Exception as exc:
            raise ModelError(f"模型请求失败：{type(exc).__name__}: {exc}") from exc
