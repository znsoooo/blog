"""公用工具函数：网页抓取、图片下载、HTML 转 Markdown、文件保存。

命名约定：函数名使用大头峰（PascalCase），变量名使用下划线（snake_case）。
"""

import os
import ntpath
import re
import urllib3
from datetime import datetime

import requests
from bs4 import BeautifulSoup, NavigableString, Tag

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

REQUEST_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

BLOCK_TOKENS = (
    '请进行安全验证',
    'Security Verification',
    '请求参数异常',
    '您当前请求存在异常',
    '访问限制',
)

# Windows 文件名不允许的字符 -> 对应全角字符
WINDOWS_ILLEGAL_CHARS = {
    '<': '＜',
    '>': '＞',
    ':': '：',
    '"': '＂',
    '/': '／',
    '\\': '＼',
    '|': '｜',
    '?': '？',
    '*': '＊',
}


def SanitizeFileName(file_name):
    """把 Windows 文件名中不允许的字符替换为对应的全角字符。"""
    result = file_name
    for half_width, full_width in WINDOWS_ILLEGAL_CHARS.items():
        result = result.replace(half_width, full_width)
    # 控制字符没有全角对应，直接去除；文件名末尾的空格和点也不允许
    result = re.sub(r'[\x00-\x1f]', '', result).rstrip(' .')
    return result


def ExtractDateParts(created_time):
    """从创建时间字符串提取 (年份, YYYYMMDD)；解析失败返回空串。"""
    matched = re.search(r'(20\d{2})-(\d{1,2})-(\d{1,2})', created_time or '')
    if not matched:
        return '', ''
    year = matched.group(1)
    date_compact = f'{year}{int(matched.group(2)):02d}{int(matched.group(3)):02d}'
    return year, date_compact


def BuildImageFolderName(created_time):
    """从创建时间提取 日期_时间 文件夹名，如 20261129_133305；解析失败返回空串。"""
    matched = re.search(
        r'(20\d{2})-(\d{1,2})-(\d{1,2})[ T](\d{1,2}):(\d{1,2})(?::(\d{1,2}))?',
        created_time or '',
    )
    if not matched:
        return ''
    year, month, day, hour, minute, second = matched.groups()
    return (
        f'{year}{int(month):02d}{int(day):02d}_'
        f'{int(hour):02d}{int(minute):02d}{int(second or 0):02d}'
    )


def FetchHtml(article_url, prefer_browser=False):
    """抓取文章页 HTML。prefer_browser 为真或请求被反爬拦截时改用无头浏览器。"""
    if not prefer_browser:
        html = FetchHtmlByRequest(article_url)
        if not IsBlockedHtml(html):
            return html
        print('  普通请求被拦截，改用浏览器渲染')
    return FetchHtmlByBrowser(article_url)


def FetchHtmlByRequest(article_url):
    """用 requests 抓取网页，返回 HTML 字符串。"""
    try:
        response = requests.get(article_url, headers=REQUEST_HEADERS, timeout=30, verify=False)
        raw_content = response.content
        charset_match = re.search(rb'charset=["\']?([\w-]+)', raw_content[:3000], re.I)
        if charset_match:
            charset = charset_match.group(1).decode('ascii', 'ignore')
        else:
            charset = response.encoding or 'utf-8'
        try:
            return raw_content.decode(charset, errors='replace')
        except LookupError:
            return raw_content.decode('utf-8', errors='replace')
    except Exception as error:
        print(f'  请求抓取失败：{error}')
        return ''


def IsBlockedHtml(html):
    """判断响应是否为反爬拦截页。"""
    if not html or len(html) < 2000:
        return True
    return any(token in html for token in BLOCK_TOKENS)


def GetBrowserExecutablePath():
    """探测当前系统可用的 Chromium 系浏览器可执行文件。

    Windows 优先使用系统自带的 Edge（Application\\msedge.exe 为主入口），
    Linux 依次尝试 chromium / google-chrome。找不到时返回空串，交给
    playwright 的 channel 机制兜底。
    """
    if os.name == 'nt':  # Windows
        edge_candidates = [
            ntpath.join(
                os.environ.get('ProgramFiles(x86)', r'C:\Program Files (x86)'),
                r'Microsoft\Edge\Application\msedge.exe',
            ),
            ntpath.join(
                os.environ.get('ProgramFiles', r'C:\Program Files'),
                r'Microsoft\Edge\Application\msedge.exe',
            ),
        ]
        for browser_path in edge_candidates:
            if os.path.exists(browser_path):
                return browser_path
        return ''
    # Linux / macOS
    for browser_path in (
        '/usr/bin/chromium',
        '/usr/bin/google-chrome',
        '/usr/bin/chromium-browser',
    ):
        if os.path.exists(browser_path):
            return browser_path
    return ''


def FetchHtmlByBrowser(article_url):
    """用无头浏览器抓取（可执行站点的 JS 反爬校验）。"""
    from playwright.sync_api import sync_playwright

    browser_path = GetBrowserExecutablePath()
    launch_options = {
        'headless': True,
        'args': ['--disable-blink-features=AutomationControlled'],
    }
    if browser_path:
        launch_options['executable_path'] = browser_path
    elif os.name == 'nt':
        # 未探测到固定路径时，让 playwright 自动查找系统安装的 Edge
        launch_options['channel'] = 'msedge'
    else:
        launch_options['args'].insert(0, '--no-sandbox')

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(**launch_options)
        context = browser.new_context(user_agent=REQUEST_HEADERS['User-Agent'])
        context.add_init_script(
            "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"
        )
        page = context.new_page()
        try:
            page.goto(article_url, wait_until='domcontentloaded', timeout=60000)
            page.wait_for_timeout(5000)
            return page.content()
        finally:
            browser.close()


def FormatTimestamp(timestamp_text):
    """把 Unix 秒级时间戳转为 'YYYY-MM-DD HH:MM:SS'。"""
    if not timestamp_text:
        return ''
    try:
        return datetime.fromtimestamp(int(timestamp_text)).strftime('%Y-%m-%d %H:%M:%S')
    except (ValueError, OSError, TypeError):
        return str(timestamp_text)


def GetImageUrl(image_tag):
    """取图片真实地址：优先 src，其次 data-src、data-original。"""
    for attribute in ('src', 'data-src', 'data-original'):
        value = image_tag.get(attribute)
        if value and str(value).startswith('http'):
            return value
    return ''


def ExtractImageUrls(content_node, url_filter=None):
    """按出现顺序提取正文中的图片地址并去重。"""
    image_urls = []
    seen_urls = set()
    if content_node is None:
        return image_urls
    for image_tag in content_node.find_all('img'):
        image_url = GetImageUrl(image_tag)
        if not image_url or image_url in seen_urls:
            continue
        if url_filter is not None and not url_filter(image_url):
            continue
        seen_urls.add(image_url)
        image_urls.append(image_url)
    return image_urls


def GuessExtension(image_url):
    """根据 URL 或查询参数推断图片扩展名。"""
    clean_url = re.sub(r'\?.*$', '', image_url)
    matched = re.search(r'\.(jpg|jpeg|png|gif|webp|bmp)$', clean_url, re.I)
    if matched:
        extension = matched.group(1).lower()
    else:
        fmt = re.search(r'wx_fmt=(\w+)', image_url)
        extension = fmt.group(1).lower() if fmt else 'jpg'
    if extension == 'jpeg':
        extension = 'jpg'
    return '.' + extension


def DetectImageExtension(content):
    """根据图片内容的 magic bytes 检测真实格式，返回带点扩展名；无法识别返回空串。"""
    signatures = (
        (b'\xff\xd8\xff', '.jpg'),
        (b'\x89PNG', '.png'),
        (b'GIF8', '.gif'),
        (b'BM', '.bmp'),
        (b'II*\x00', '.tiff'),
        (b'MM\x00*', '.tiff'),
        (b'\x00\x00\x01\x00', '.ico'),
    )
    for signature, extension in signatures:
        if content.startswith(signature):
            return extension
    if content.startswith(b'RIFF') and content[8:12] == b'WEBP':
        return '.webp'
    return ''


def DownloadFile(file_url, save_path):
    """下载文件并按真实内容格式保存，成功返回实际保存路径，失败返回空串。"""
    if not file_url:
        return ''
    try:
        response = requests.get(file_url, headers=REQUEST_HEADERS, timeout=40, verify=False)
        if response.status_code != 200 or not response.content:
            print(f'  图片状态码异常：{response.status_code}')
            return ''
        real_extension = DetectImageExtension(response.content)
        if real_extension:
            save_path = os.path.splitext(save_path)[0] + real_extension
        with open(save_path, 'wb') as file_handler:
            file_handler.write(response.content)
        return save_path
    except Exception as error:
        print(f'  下载失败 {file_url[:60]}：{error}')
        return ''


def SaveImages(image_urls, image_dir, folder_name=''):
    """下载图片到 image_dir/folder_name，命名 img_001…；扩展名取真实格式，返回 {原地址: 相对 imgs 的路径}。"""
    target_dir = os.path.join(image_dir, folder_name) if folder_name else image_dir
    os.makedirs(target_dir, exist_ok=True)
    url_to_path = {}
    for index, image_url in enumerate(image_urls, start=1):
        file_name = f'img_{index:03d}{GuessExtension(image_url)}'
        save_path = os.path.join(target_dir, file_name)
        saved_path = DownloadFile(image_url, save_path)
        if saved_path:
            file_name = os.path.basename(saved_path)
            relative_path = f'{folder_name}/{file_name}' if folder_name else file_name
            url_to_path[image_url] = relative_path
            print(f'  图片 {index} 已保存：{relative_path}')
        else:
            print(f'  图片 {index} 下载失败：{image_url[:60]}')
    return url_to_path


# 网页代码语言标识 -> Markdown 通用语言标识。
# 仅做标识符名称的标准化，不读取代码正文、绝不根据内容猜测语言。
LANGUAGE_ALIASES = {
    'py': 'python',
    'python3': 'python',
    'python': 'python',
    'c': 'c',
    'c++': 'cpp',
    'cpp': 'cpp',
    'cc': 'cpp',
    'cxx': 'cpp',
    'cs': 'csharp',
    'csharp': 'csharp',
    'sh': 'bash',
    'shell': 'bash',
    'bash': 'bash',
    'zsh': 'bash',
    'bat': 'bat',
    'cmd': 'bat',
    'js': 'javascript',
    'javascript': 'javascript',
    'ts': 'typescript',
    'typescript': 'typescript',
    'java': 'java',
    'html': 'html',
    'xml': 'xml',
    'css': 'css',
    'json': 'json',
    'sql': 'sql',
    'go': 'go',
    'golang': 'go',
    'rust': 'rust',
    'rs': 'rust',
    'php': 'php',
    'ruby': 'ruby',
    'swift': 'swift',
    'kotlin': 'kotlin',
    'md': 'markdown',
    'markdown': 'markdown',
    'yaml': 'yaml',
    'yml': 'yaml',
    'diff': 'diff',
    'text': '',
    'plaintext': '',
    'none': '',
}


def NormalizeLanguage(raw_language):
    """把网页原始语言标识标准化为通用标识。"""
    if not raw_language:
        return ''
    language = str(raw_language).strip().lower()
    return LANGUAGE_ALIASES.get(language, language)


def ExtractCodeLanguage(pre_node):
    """只依据网页标记提取代码块语言，绝不根据代码正文内容推导。

    按优先级依次查找：
    1. pre 标签自身 class 中的 language-xxx / lang-xxx；
    2. pre 内部 code 标签 class 中的 language-xxx / lang-xxx（CSDN、知乎）；
    3. pre 或 code 标签的 data-language 属性。
    找不到时返回空串（例如微信公众号页面本身不带语言信息）。
    """
    code_node = pre_node.find('code')
    for node in (pre_node, code_node):
        if node is None:
            continue
        for css_class in node.get('class', []):
            css_class = str(css_class)
            if css_class.startswith('language-'):
                return NormalizeLanguage(css_class[len('language-'):])
            if css_class.startswith('lang-'):
                return NormalizeLanguage(css_class[len('lang-'):])
        data_language = node.get('data-language')
        if data_language:
            return NormalizeLanguage(data_language)
    return ''


def ExtractCodeText(code_node):
    """提取代码文本：兼容普通 pre、<br> 换行、CSDN 行号表格三种结构。"""
    # CSDN 结构：<ol class="hljs-ln"><li>行号 + .hljs-ln-code 内容</li>...</ol>
    line_nodes = code_node.select('.hljs-ln-code .hljs-ln-line')
    if line_nodes:
        lines = [line.get_text() for line in line_nodes]
        return '\n'.join(lines).strip('\n')

    # 微信等结构：用 <br/> 换行
    pieces = []

    def walk(current):
        if isinstance(current, NavigableString):
            pieces.append(str(current))
            return
        if not isinstance(current, Tag):
            return
        if current.name == 'br':
            pieces.append('\n')
            return
        for child in current.children:
            walk(child)

    walk(code_node)
    code_text = ''.join(pieces)
    # 高亮 span 会把 cv2.imread 拆成 "cv2 . imread"，只收紧点号两侧空格
    code_text = re.sub(r'[ \t]*\.[ \t]+', '.', code_text)
    code_text = re.sub(r'[ \t]+\.', '.', code_text)
    code_text = re.sub(r'[ \t]+\n', '\n', code_text)
    return code_text.strip('\n')


def _NodeToMarkdown(node, image_mapping):
    """递归把正文节点转换为 Markdown 文本。"""
    if isinstance(node, NavigableString):
        return str(node)
    if not isinstance(node, Tag):
        return ''

    tag_name = node.name
    if tag_name in ('script', 'style', 'noscript', 'iframe'):
        return ''
    if tag_name == 'img':
        image_url = GetImageUrl(node)
        relative_path = image_mapping.get(image_url, '')
        if not relative_path:
            return ''
        image_label = os.path.splitext(os.path.basename(relative_path))[0]
        return f'![{image_label}](imgs/{relative_path})'

    children_text = ''.join(
        _NodeToMarkdown(child, image_mapping) for child in node.children
    ).strip()
    if not children_text:
        return ''

    if tag_name in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
        return f'\n\n{"#" * int(tag_name[1])} {children_text}\n\n'
    if tag_name in ('strong', 'b'):
        return f'**{children_text}**'
    if tag_name in ('em', 'i'):
        return f'*{children_text}*'
    if tag_name == 'code' and not (node.parent and node.parent.name == 'pre'):
        return f'`{children_text}`'
    if tag_name == 'pre':
        language = ExtractCodeLanguage(node)
        code_node = node.find('code') or node
        code_text = ExtractCodeText(code_node)
        return f'\n\n```{language}\n{code_text}\n```\n\n'
    if tag_name == 'a':
        href = node.get('href', '')
        # 知乎自动生成的搜索跳转链接带超长 token，转成纯文本避免污染正文
        if 'zhida.zhihu.com/search' in href:
            return children_text
        return f'[{children_text}]({href})' if href else children_text
    if tag_name == 'br':
        return '\n'
    if tag_name == 'li':
        return f'- {children_text}\n'
    if tag_name == 'blockquote':
        quoted = '\n'.join('> ' + line for line in children_text.split('\n'))
        return f'\n\n{quoted}\n\n'
    if tag_name in ('td', 'th'):
        return children_text + ' | '
    if tag_name == 'tr':
        return children_text + '\n'
    if tag_name in ('p', 'div', 'section', 'article', 'ul', 'ol', 'table', 'header', 'footer'):
        return f'\n\n{children_text}\n\n'
    return children_text


def NodeToMarkdown(content_node, image_mapping):
    """把正文节点转换成 Markdown 正文。"""
    if content_node is None:
        return ''
    return _NodeToMarkdown(content_node, image_mapping)


def NormalizeBlankLines(text):
    """规范化空行：正文中最多保留连续一个空行。"""
    normalized = text.replace('\r\n', '\n').replace('\r', '\n')
    lines = [line.rstrip() for line in normalized.split('\n')]
    result = []
    blank_count = 0
    for line in lines:
        if line == '':
            blank_count += 1
            if blank_count <= 1:
                result.append('')
        else:
            blank_count = 0
            result.append(line)
    return '\n'.join(result).strip() + '\n\n'


def BuildMarkdown(article_data, body_markdown):
    """组装最终 Markdown：标题、原文链接、创建时间、修改时间、正文。"""
    article_title = article_data.get('title') or '未命名文章'
    source_url = article_data.get('source_url') or ''
    created_time = article_data.get('created_time') or '未知'
    modified_time = article_data.get('modified_time') or created_time
    header = f'# {article_title}\n\n'
    if source_url:
        header += f'> 原文链接：{source_url}\n>\n'
    header += (
        f'> 创建时间：{created_time}\n'
        '>\n'
        f'> 修改时间：{modified_time}\n\n'
        '---\n\n'
    )
    return NormalizeBlankLines(header + body_markdown)


def SaveTextFile(text, file_path):
    """以 UTF-8 保存文本文件。"""
    with open(file_path, 'w', encoding='utf-8') as file_handler:
        file_handler.write(text)


def ConvertArticle(article_url, output_root, site_name, parser, prefer_browser=False):
    """通用转换流程：抓取 → 解析 → 下载图片 → 生成 Markdown。

    存储结构：output_root/网站/年份/创建日期_文章名.md
    图片结构：output_root/网站/年份/imgs/YYYYMMDD_HHMMSS/img_001.png
    """
    print(f'开始处理：{article_url}')
    html = FetchHtml(article_url, prefer_browser)
    if not html:
        raise RuntimeError(f'网页抓取失败：{article_url}')
    article_data = parser(html)
    article_data['source_url'] = article_url

    created_time = article_data.get('created_time') or ''
    year, date_compact = ExtractDateParts(created_time)
    image_folder_name = BuildImageFolderName(created_time)
    safe_title = SanitizeFileName(article_data.get('title') or '未命名文章')
    if date_compact:
        markdown_name = f'{date_compact}_{safe_title}.md'
    else:
        markdown_name = f'{safe_title}.md'

    year_dir = os.path.join(output_root, site_name, year)
    image_dir = os.path.join(year_dir, 'imgs')

    content_node = article_data.get('content_node')
    image_urls = ExtractImageUrls(content_node, article_data.get('image_filter'))
    print(f'  正文图片 {len(image_urls)} 张')
    image_mapping = SaveImages(image_urls, image_dir, image_folder_name)

    body_markdown = NodeToMarkdown(content_node, image_mapping)
    markdown_text = BuildMarkdown(article_data, body_markdown)
    markdown_path = os.path.join(year_dir, markdown_name)
    os.makedirs(year_dir, exist_ok=True)
    SaveTextFile(markdown_text, markdown_path)
    print(f'  完成：{markdown_path}\n')
    return markdown_path
