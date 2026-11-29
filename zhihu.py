"""知乎专栏文章解析模块。"""

import re

from bs4 import BeautifulSoup

from util import ConvertArticle


def ExtractTimeText(html):
    """从页面文本中提取“发布于 yyyy-mm-dd hh:mm”形式的时间。"""
    matched = re.search(r'发布于\s*(20\d{2}-\d{2}-\d{2}(?:\s+\d{2}:\d{2})?)', html)
    return matched.group(1) if matched else ''


def ParseZhihu(html):
    """解析知乎文章页，返回标题、创建时间、最后修改时间和正文节点。"""
    soup = BeautifulSoup(html, 'html.parser')

    title_tag = soup.select_one('h1.Post-Title') or soup.select_one('.Post-title')
    article_title = title_tag.get_text(strip=True) if title_tag else ''

    time_tag = soup.select_one('.ContentItem-time')
    time_text = time_tag.get_text(' ', strip=True) if time_tag else ''
    created_time = ExtractTimeText(time_text)
    modified_time = created_time

    content_node = soup.select_one('.Post-RichText')
    return {
        'title': article_title,
        'created_time': created_time,
        'modified_time': modified_time,
        'content_node': content_node,
    }


def ConvertZhihu(article_url, output_root):
    """把一篇知乎文章转换为 Markdown。"""
    return ConvertArticle(article_url, output_root, 'zhihu', ParseZhihu, prefer_browser=True)
