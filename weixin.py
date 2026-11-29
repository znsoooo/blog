"""微信公众号文章解析模块。"""

import re

from bs4 import BeautifulSoup

from util import ConvertArticle, FormatTimestamp


def ExtractScriptVar(html, var_name):
    """从页面脚本中提取 var xxx = "yyy" 形式的值。"""
    matched = re.search(rf'var\s+{re.escape(var_name)}\s*=\s*"([^"]*)"', html)
    return matched.group(1) if matched else ''


def ParseWeixin(html):
    """解析微信文章页，返回标题、创建时间、最后修改时间和正文节点。"""
    soup = BeautifulSoup(html, 'html.parser')

    title_tag = soup.select_one('#activity-name')
    article_title = title_tag.get_text(strip=True) if title_tag else ''

    created_time = FormatTimestamp(ExtractScriptVar(html, 'create_time'))
    modified_time = FormatTimestamp(ExtractScriptVar(html, 'modify_time')) or created_time

    content_node = soup.select_one('#js_content')
    return {
        'title': article_title,
        'created_time': created_time,
        'modified_time': modified_time,
        'content_node': content_node,
    }


def ConvertWeixin(article_url, output_root):
    """把一篇微信文章转换为 Markdown。"""
    return ConvertArticle(article_url, output_root, 'weixin', ParseWeixin)
