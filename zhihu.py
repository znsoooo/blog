"""知乎专栏文章解析模块。"""

import re
from datetime import datetime

from bs4 import BeautifulSoup

from util import ConvertArticle

# 页面内嵌 JSON 中，文章对象的 created/updated 后面紧跟 author；
# 评论里的同名字段后面是 commentPermission，据此区分，避免误取评论时间。
TIME_PAIR_PATTERN = re.compile(r'"created":(\d{10}),"updated":(\d{10}),"author":')


def FormatZhihuTimestamp(timestamp_text):
    """把秒级时间戳转为 'YYYY-MM-DD HH:MM'，与旧规则输出格式一致。"""
    try:
        return datetime.fromtimestamp(int(timestamp_text)).strftime('%Y-%m-%d %H:%M')
    except (ValueError, OSError, TypeError):
        return ''


def ExtractJsonTimes(html):
    """从内嵌 JSON 提取文章的 (创建时间, 修改时间)；找不到返回 ('', '')。"""
    matched = TIME_PAIR_PATTERN.search(html)
    if not matched:
        return '', ''
    return FormatZhihuTimestamp(matched.group(1)), FormatZhihuTimestamp(matched.group(2))


def ExtractTextTime(text):
    """回退规则：从文本中提取'发布于'或'编辑于'后跟的时间。"""
    matched = re.search(r'(?:发布于|编辑于)\s*(20\d{2}-\d{2}-\d{2}(?:\s+\d{2}:\d{2})?)', text)
    return matched.group(1) if matched else ''


def ParseZhihu(html):
    """解析知乎文章页，返回标题、创建时间、修改时间和正文节点。"""
    soup = BeautifulSoup(html, 'html.parser')

    title_tag = soup.select_one('h1.Post-Title') or soup.select_one('.Post-title')
    article_title = title_tag.get_text(strip=True) if title_tag else ''

    # 优先用页面内嵌 JSON 的时间戳（覆盖所有文章）；失败则回退到页面文本
    created_time, modified_time = ExtractJsonTimes(html)
    time_tag = soup.select_one('.ContentItem-time')
    time_text = time_tag.get_text(' ', strip=True) if time_tag else ''
    if not created_time:
        created_time = ExtractTextTime(time_text)
    if not modified_time:
        modified_time = ExtractTextTime(time_text) or created_time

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
