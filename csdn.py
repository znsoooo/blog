"""CSDN 博客文章解析模块。"""

import re

from bs4 import BeautifulSoup

from util import ConvertArticle


def IsContentImage(image_url):
    """过滤 CSDN 正文中的装饰图标，只保留真正的文章配图。"""
    decor_tokens = ('csdnimg.cn/release', '/icon', 'arrow', 'loading', 'spacer', 'logo')
    return not any(token in image_url.lower() for token in decor_tokens)


def ExtractMetaContent(soup, meta_name):
    """读取 meta 标签的 content 值。"""
    meta_tag = soup.find('meta', attrs={'name': meta_name}) or soup.find(
        'meta', attrs={'property': meta_name}
    )
    return meta_tag.get('content', '') if meta_tag else ''


def ParseCsdn(html):
    """解析 CSDN 文章页，返回标题、创建时间、最后修改时间和正文节点。"""
    soup = BeautifulSoup(html, 'html.parser')

    title_tag = soup.select_one('h1.title-article') or soup.select_one('.blog-title-box h1')
    article_title = title_tag.get_text(strip=True) if title_tag else ''

    created_time = ExtractMetaContent(soup, 'article:published_time').replace('T', ' ')
    modified_time = ExtractMetaContent(soup, 'article:modified_time').replace('T', ' ')
    created_time = re.sub(r'\+.*$', '', created_time).strip()
    modified_time = re.sub(r'\+.*$', '', modified_time).strip() or created_time

    content_node = soup.select_one('#content_views')
    return {
        'title': article_title,
        'created_time': created_time,
        'modified_time': modified_time,
        'content_node': content_node,
        'image_filter': IsContentImage,
    }


def ConvertCsdn(article_url, output_root):
    """把一篇 CSDN 文章转换为 Markdown。"""
    return ConvertArticle(article_url, output_root, 'csdn', ParseCsdn, prefer_browser=True)
