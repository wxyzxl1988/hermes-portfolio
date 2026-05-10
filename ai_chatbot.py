#!/usr/bin/env python3
"""
AI 智能客服系统
功能：基于大语言模型的自动问答系统，支持多平台接入

使用场景：
- 网站在线客服
- 微信/WhatsApp 客服
- Telegram 机器人
- 邮件自动回复
"""

import json
import time
import requests
from datetime import datetime
from typing import Dict, List, Optional

class AICustomerService:
    """AI客服系统"""
    
    def __init__(
        self, 
        api_key: str, 
        model: str = "deepseek-chat",
        base_url: str = "https://api.deepseek.com/v1"
    ):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self.conversation_history: List[Dict] = []
        
        # 预设问答库（可扩展）
        self.faq = {
            "价格": "感谢您的咨询！我们的服务价格根据项目复杂度定制：\n"
                   "• 小型项目：$200-500\n"
                   "• 中型项目：$500-2000\n"
                   "• 大型项目：$2000+\n"
                   "请告诉我您的具体需求，我可以给出精确报价。",
                   
            "交付时间": "根据项目规模，交付时间如下：\n"
                       "• 小型项目：3-5个工作日\n"
                       "• 中型项目：1-2周\n"
                       "• 大型项目：2-4周\n"
                       "复杂项目会提前沟通具体时间线。",
                       
            "质量保证": "我们提供完善的质量保证：\n"
                       "• 免费修改直到满意\n"
                       "• 交付后30天技术支持\n"
                       "• 代码文档完整",
                       
            "联系方式": "您可以通过以下方式联系我们：\n"
                       "• 邮件：your@email.com\n"
                       "• Upwork：私信\n"
                       "• WhatsApp：+1234567890",
        }
        
    def get_ai_response(self, user_message: str) -> str:
        """调用AI API获取回复"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            messages = [
                {"role": "system", "content": """你是一个专业的客户服务代表。
                请用友好、专业的语气回答客户问题。
                如果不确定答案，请坦诚说明并建议进一步咨询。
                回答控制在100字以内，简洁明了。"""},
                {"role": "user", "content": user_message}
            ]
            
            # 添加历史对话
            messages = self.conversation_history[-5:] + messages
            
            data = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 200
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=15
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                return self._get_fallback_response(user_message)
                
        except Exception as e:
            print(f"API错误: {e}")
            return self._get_fallback_response(user_message)
    
    def _get_fallback_response(self, user_message: str) -> str:
        """从预设问答库获取回复"""
        user_message = user_message.lower()
        
        for keyword, response in self.faq.items():
            if keyword in user_message:
                return response
                
        return "感谢您的留言！请告诉我您的具体需求（项目类型、预算、时间要求），我会尽快回复您。"
    
    def chat(self, user_input: str) -> str:
        """处理用户对话"""
        timestamp = datetime.now().isoformat()
        
        # 记录用户消息
        self.conversation_history.append({
            "role": "user",
            "content": user_input,
            "time": timestamp
        })
        
        # 获取AI回复
        response = self.get_ai_response(user_input)
        
        # 记录AI回复
        self.conversation_history.append({
            "role": "assistant", 
            "content": response,
            "time": timestamp
        })
        
        return response
    
    def export_conversation(self, filename: str = "conversation.json"):
        """导出对话记录"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.conversation_history, f, ensure_ascii=False, indent=2)
        print(f"📝 对话已保存到 {filename}")
    
    def reset_conversation(self):
        """重置对话历史"""
        self.conversation_history = []


def main():
    """交互式测试"""
    print("=" * 50)
    print("🤖 AI 客服系统")
    print("=" * 50)
    print("输入 'quit' 退出，输入 'reset' 重置对话\n")
    
    # 初始化（替换为你的API Key）
    api_key = "sk-c785f4628aa8466ca19273550f07b3db"  # 替换为真实Key
    bot = AICustomerService(api_key=api_key)
    
    print("💬 开始对话：\n")
    
    while True:
        try:
            user_input = input("你: ")
            
            if user_input.lower() == 'quit':
                bot.export_conversation()
                print("👋 再见！")
                break
                
            if user_input.lower() == 'reset':
                bot.reset_conversation()
                print("✅ 对话已重置\n")
                continue
                
            response = bot.chat(user_input)
            print(f"客服: {response}\n")
            
        except KeyboardInterrupt:
            print("\n👋 再见！")
            break


if __name__ == "__main__":
    main()