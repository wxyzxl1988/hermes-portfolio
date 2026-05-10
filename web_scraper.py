#!/usr/bin/env python3
"""
AI 自动化数据采集工具
功能：自动采集目标网站数据，支持代理轮换、异步并发、数据存储

使用场景：
- 竞品价格监控
- 市场数据采集
- 新闻资讯抓取
- 职位信息收集
"""

import asyncio
import aiohttp
import json
import csv
from datetime import datetime
from typing import List, Dict
import random
import re

class SmartScraper:
    """智能网页采集器"""
    
    def __init__(self, proxies: List[str] = None):
        self.results = []
        self.proxies = proxies or ["http://127.0.0.1:10808"]
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
    async def fetch(self, session, url: str, retries: int = 3) -> Dict:
        """获取单个页面"""
        for attempt in range(retries):
            try:
                proxy = random.choice(self.proxies) if self.proxies else None
                async with session.get(
                    url, 
                    proxy=proxy,
                    headers=self.headers,
                    timeout=aiohttp.ClientTimeout(total=15)
                ) as response:
                    if response.status == 200:
                        text = await response.text()
                        return {
                            'url': url,
                            'status': response.status,
                            'content': text[:5000],  # 限制内容长度
                            'timestamp': datetime.now().isoformat()
                        }
                    else:
                        print(f"⚠️ {url} 返回状态码: {response.status}")
            except Exception as e:
                print(f"❌ {url} 错误: {str(e)[:50]}")
        return {'url': url, 'status': 0, 'error': 'Failed after retries'}
    
    async def scrape(self, urls: List[str], max_concurrent: int = 5) -> List[Dict]:
        """并发采集多个URL"""
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def bounded_fetch(session, url):
            async with semaphore:
                return await self.fetch(session, url)
        
        async with aiohttp.ClientSession() as session:
            tasks = [bounded_fetch(session, url) for url in urls]
            results = await asyncio.gather(*tasks)
            self.results = [r for r in results if r.get('status') == 200]
            return self.results
    
    def extract_emails(self, text: str) -> List[str]:
        """提取邮箱"""
        pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        return list(set(re.findall(pattern, text)))
    
    def extract_phones(self, text: str) -> List[str]:
        """提取电话"""
        pattern = r'\b\d{10,15}\b'
        return list(set(re.findall(pattern, text)))
    
    def save_to_json(self, filename: str = "scraped_data.json"):
        """保存为JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)
        print(f"✅ 数据已保存到 {filename}")
    
    def save_to_csv(self, filename: str = "scraped_data.csv"):
        """保存为CSV"""
        if not self.results:
            print("⚠️ 没有数据可保存")
            return
            
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['url', 'status', 'timestamp'])
            writer.writeheader()
            for item in self.results:
                writer.writerow({
                    'url': item.get('url', ''),
                    'status': item.get('status', ''),
                    'timestamp': item.get('timestamp', '')
                })
        print(f"✅ 数据已保存到 {filename}")


async def main():
    """示例用法"""
    scraper = SmartScraper(proxies=["http://127.0.0.1:10808"])
    
    urls = [
        "https://example.com",
        "https://example.org",
        # 添加更多URL...
    ]
    
    print("🚀 开始采集...")
    results = await scraper.scrape(urls, max_concurrent=3)
    
    print(f"✅ 成功采集 {len(results)} 个页面")
    scraper.save_to_json("data.json")
    scraper.save_to_csv("data.csv")


if __name__ == "__main__":
    asyncio.run(main())