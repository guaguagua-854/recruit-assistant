"""
面经爬虫模块
- 搜索牛客网面经
- 搜索小红书（通过搜索引擎结果页获取）
"""
import requests
from bs4 import BeautifulSoup
import time
import re

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept-Language': 'zh-CN,zh;q=0.9',
}

TIMEOUT = 10


def search_nowcoder(keyword: str, max_pages: int = 2) -> str:
    """搜索牛客网面经"""
    results = []
    try:
        query = f'site:nowcoder.com {keyword} 面经'
        url = f'https://www.bing.com/search?q={requests.utils.quote(query)}'
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        soup = BeautifulSoup(resp.text, 'html.parser')
        links = []
        for a in soup.select('li.b_algo h2 a')[:5]:
            href = a.get('href', '')
            if 'nowcoder.com' in href:
                links.append(href)

        for link in links[:3]:
            try:
                time.sleep(0.5)
                page_resp = requests.get(link, headers=HEADERS, timeout=TIMEOUT)
                page_soup = BeautifulSoup(page_resp.text, 'html.parser')
                # 提取正文
                content_div = page_soup.find('div', class_='nc-post-content') or \
                              page_soup.find('div', {'id': 'nc_post_content'}) or \
                              page_soup.find('div', class_='post-content')
                if content_div:
                    text = content_div.get_text('\n', strip=True)
                    results.append(f'[牛客] {text[:1500]}')
            except Exception:
                continue
    except Exception:
        pass

    return '\n\n'.join(results) if results else ''


def search_web_interview(company: str, position: str) -> str:
    """通过必应搜索公司面经信息"""
    results = []
    queries = [
        f'{company} {position} 面经 2024',
        f'{company} {position} 面试题 技术',
        f'{company} 面试流程 {position}',
    ]
    for query in queries[:2]:
        try:
            url = f'https://www.bing.com/search?q={requests.utils.quote(query)}'
            resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            soup = BeautifulSoup(resp.text, 'html.parser')
            for item in soup.select('li.b_algo')[:3]:
                title_el = item.select_one('h2 a')
                desc_el = item.select_one('.b_caption p')
                if title_el and desc_el:
                    results.append(f'标题: {title_el.text}\n摘要: {desc_el.text}')
            time.sleep(0.3)
        except Exception:
            continue

    return '\n\n'.join(results) if results else ''


def collect_interview_materials(company: str, position: str) -> str:
    """整合爬取的面试材料"""
    parts = []

    nowcoder_content = search_nowcoder(f'{company} {position}')
    if nowcoder_content:
        parts.append(f'=== 牛客网面经 ===\n{nowcoder_content}')

    web_content = search_web_interview(company, position)
    if web_content:
        parts.append(f'=== 网络搜索结果 ===\n{web_content}')

    if not parts:
        parts.append(f'未找到 {company} {position} 的具体面经，将基于JD和简历生成通用面试题。')

    return '\n\n'.join(parts)
