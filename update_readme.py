"""更新各网站目录下 README.md 的文章列表。

扫描每个网站目录中的文章，按创建时间提取日期，按年份分组、
按创建时间升序排列，生成带相对路径链接的 Markdown 列表。
"""

import os
import re

from util import SaveTextFile

# 网站目录名 -> README 中显示的中文名
SITE_NAMES = {
    'weixin': '微信',
    'csdn': 'CSDN',
    'zhihu': '知乎',
    'baidu': '百度',
    'renren': '人人',
}


def ExtractArticleMeta(file_path):
    """从文章 md 提取 (创建时间, 标题)；无创建时间时创建时间为空串。"""
    created_time = ''
    title = ''
    with open(file_path, encoding='utf-8') as file_handler:
        lines = file_handler.read().split('\n')
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('# ') and not title:
            title = stripped[2:].strip()
        matched = re.search(r'创建时间：(\d{4}-\d{2}-\d{2}[^<\n]*)', stripped)
        if matched:
            created_time = matched.group(1).strip()
    # 非抓取生成的文章没有标准一级标题，交给调用方用文件名兜底
    if not created_time:
        title = ''
    return created_time, title


def CollectArticles(site_dir):
    """收集网站目录下所有文章，返回文章信息字典列表。"""
    articles = []
    for root, dirs, files in os.walk(site_dir):
        dirs[:] = [item for item in dirs if item != 'imgs']
        for file_name in files:
            if not file_name.endswith('.md') or file_name.upper() == 'README.MD':
                continue
            file_path = os.path.join(root, file_name)
            created_time, title = ExtractArticleMeta(file_path)
            rel_path = os.path.relpath(file_path, site_dir).replace(os.sep, '/').replace(' ', '%20')
            articles.append({
                'created_time': created_time,
                'title': title or os.path.splitext(file_name)[0],
                'rel_path': rel_path,
            })
    return articles


def BuildReadmeContent(site_name, articles):
    """按年份分组、创建时间排序，生成 README 的 Markdown 内容。"""
    display_name = SITE_NAMES.get(site_name, site_name)
    lines = [f'# {display_name}文章列表', '']

    grouped = {}
    undated = []
    for article in articles:
        created_time = article['created_time']
        if not created_time:
            undated.append(article)
            continue
        year = created_time[:4]
        grouped.setdefault(year, []).append(article)

    for year in sorted(grouped):
        lines.append(f'## {year}年')
        lines.append('')
        for article in sorted(grouped[year], key=lambda item: item['created_time']):
            date_text = article['created_time'][:10]
            lines.append(f'- **{date_text}:** [{article["title"]}]({article["rel_path"]})')
        lines.append('')

    if undated:
        lines.append('## 未标注时间')
        lines.append('')
        for article in undated:
            lines.append(f'- [{article["title"]}]({article["rel_path"]})')
        lines.append('')

    return '\n'.join(lines).rstrip() + '\n\n'


def UpdateSiteReadme(site_dir, site_name):
    """更新单个网站目录的 README.md。"""
    articles = CollectArticles(site_dir)
    content = BuildReadmeContent(site_name, articles)
    readme_path = os.path.join(site_dir, 'README.md')
    SaveTextFile(content, readme_path)
    print(f'已更新：{readme_path}（{len(articles)} 篇文章）')


def UpdateAllReadmes(root_dir):
    """更新根目录下所有已知网站目录的 README.md。"""
    for site_name in SITE_NAMES:
        site_dir = os.path.join(root_dir, site_name)
        if os.path.isdir(site_dir):
            UpdateSiteReadme(site_dir, site_name)


def Main():
    """入口：更新项目根目录下各网站的 README.md。"""
    root_dir = os.path.dirname(os.path.abspath(__file__))
    UpdateAllReadmes(root_dir)


if __name__ == '__main__':
    Main()
