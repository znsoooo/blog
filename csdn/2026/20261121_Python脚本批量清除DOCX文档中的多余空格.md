# Python脚本批量清除DOCX文档中的多余空格

> 原文链接：https://blog.csdn.net/weixin_39804265/article/details/171135819
>
> 创建时间：2026-11-21 08:37:01
>
> 修改时间：2026-11-21 08:37:21

---

## 1、需求背景

最近让AI写了好多文档，但是AI写的文档总是会在一个英文单词和另一个英文单词/中文间加一个空格，所以AI味就特别明显。

为了迅速解决这个问题，我提出处理规则，让AI写了个程序，可以批量处理这些空格，确定要删掉的删掉、确定不删掉的不删掉、不确定的报告，等待用户解决。

处理规则：

- **确定保留：** 英文和英文之间的空格，例如英文句子。
- **确定保留：** 连续空格，AI只会加1个空格，多个空格不是AI加的。
- **确定删除：** 中文与英文之间的空格，例如 **“最近让 AI 写了好多文档”**，**“AI”** 前后的空格是AI加的，可以删除。
- **其他情况：** 打印空格所属段落和位置前后20个字的上下文，用户需要自行处理。例如 **“1. 需求背景”** 就是不应该删除的，但是 **“78.3% 的内容”** 中百分号后的空格就是可以去掉的，这些需要用户自己判断后处理。

当然，也有少量虽然处于英文和英文之间的空格也是可以倍删除的，例如 **“100 W”** （功率），但是无法判断，这个用户自己处理吧。

设计亮点：

- 扫描覆盖Word文档的正文、页眉、页脚、脚注、尾注、批注等所有含段落的部件。
- 删除空格不改变原有样式、字体、图片、表格、批注等结构。
- 先按段落拼接各文本块后再做判断，因此被格式分段打断的空格也能正确处理。
- 保存结果不覆盖原文件，输出结果另存为 **原文件名+“.trim”** 后另存。

## 2、程序代码

运行代码需要安装 `lxml` 库：

```bash
pip install lxml
```

使用方法：

```bash
python script.py DOC1.docx DOC2.docx...
```

程序代码：

```python
import os
import re
import sys
import zipfile

from lxml import etree

# ---------------------------------------------------------------------------
# 判定工具
# ---------------------------------------------------------------------------

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
W = f'{ { { W_NS}}}'
XML_SPACE = '{http://www.w3.org/XML/1998/namespace}space'

# docx 中可能出现段落文本的主要部件
PART_RE = re.compile(r'^word/(document|header\d*|footer\d*|footnotes|endnotes|comments)\.xml$')

KEEP = 'keep'              # 保留：英文/数字之间
SKIP_SPACE = 'skip_space'  # 保留：连续空格
DELETE = 'delete'          # 删除：中文与英文/数字之间
REPORT = 'report'          # 保留并报告：其他情况

def IsEnOrDigit(ch):
    """英文 ASCII 字母或数字：A-Z a-z 0-9"""
    return ch.isascii() and ch.isalnum()

def IsChineseChar(ch):
    """中文汉字"""
    cp = ord(ch)
    return (
        0x3400 <= cp <= 0x4DBF      # CJK 扩展 A
        or 0x4E00 <= cp <= 0x9FFF   # CJK 基本区
        or 0xF900 <= cp <= 0xFAFF   # CJK 兼容汉字
        or 0x20000 <= cp <= 0x2FA1F # CJK 扩展 B-F
    )

def Classify(prev, nxt):
    """根据空格左右紧邻的字符决定处理方式"""
    if prev == ' ' or nxt == ' ':
        return SKIP_SPACE
    if prev is not None and nxt is not None:
        if IsEnOrDigit(prev) and IsEnOrDigit(nxt):
            return KEEP
        if (IsEnOrDigit(prev) and IsChineseChar(nxt)) or (
            IsChineseChar(prev) and IsEnOrDigit(nxt)
        ):
            return DELETE
    return REPORT  # 包括空格位于段落开头/结尾的情况

# ---------------------------------------------------------------------------
# 核心处理
# ---------------------------------------------------------------------------

def ParagraphTextNodes(p_el):
    """取该段落直属的 w:t 节点；排除文本框内嵌套段落的 w:t，避免重复处理"""
    nodes = []
    for t in p_el.iter(f'{ W}t'):
        owner = next(t.iterancestors(f'{ W}p'), None)
        if owner is p_el:
            nodes.append(t)
    return nodes

def ProcessParagraph(p_el, part_name, para_no, reports):
    """处理一个段落，返回各分类的计数"""
    counts = { KEEP: 0, DELETE: 0, SKIP_SPACE: 0, REPORT: 0}

    nodes = ParagraphTextNodes(p_el)
    texts = [t.text or '' for t in nodes]
    full = ''.join(texts)
    if ' ' not in full:
        return counts

    # 每个 w:t 文本在原段落中的起始偏移，用于把删除位置映射回具体 run
    starts = []
    pos = 0
    for s in texts:
        starts.append(pos)
        pos += len(s)

    to_delete = [False] * len(full)

    for i, ch in enumerate(full):
        if ch != ' ':
            continue
        prev = full[i - 1] if i > 0 else None
        nxt = full[i + 1] if i + 1 < len(full) else None
        action = Classify(prev, nxt)
        counts[action] += 1

        if action == DELETE:
            to_delete[i] = True
        elif action == REPORT:
            before = full[max(0, i - 10):i]
            after = full[i + 1:i + 11]
            reports.append((part_name, para_no, i, before, after))

    if counts[DELETE]:
        for node, s, start in zip(nodes, texts, starts):
            new_text = ''.join(
                ch for j, ch in enumerate(s) if not to_delete[start + j]
            )
            if new_text != s:
                node.text = new_text
                # 剩余文本若带首尾空白，补上 xml:space='preserve' 防止被 Word 吃掉
                if new_text and new_text != new_text.strip():
                    node.set(XML_SPACE, 'preserve')

    return counts

def ProcessDocx(src, dst):
    """读取 src，处理后另存为 dst，返回总计数与报告列表"""
    totals = { KEEP: 0, DELETE: 0, SKIP_SPACE: 0, REPORT: 0}
    reports = []
    new_items = []

    with zipfile.ZipFile(src, 'r') as zin:
        for info in zin.infolist():
            data = zin.read(info.filename)

            if PART_RE.match(info.filename) and data:
                try:
                    root = etree.fromstring(data)
                except etree.XMLSyntaxError:
                    new_items.append((info, data))
                    continue

                part_counts = { KEEP: 0, DELETE: 0, SKIP_SPACE: 0, REPORT: 0}
                for para_no, p_el in enumerate(root.iter(f'{ W}p'), start=1):
                    c = ProcessParagraph(p_el, info.filename, para_no, reports)
                    for k in totals:
                        part_counts[k] += c[k]

                for k in totals:
                    totals[k] += part_counts[k]

                # 只在确有删除时才重新序列化，其他情况保持原始字节
                if part_counts[DELETE]:
                    data = etree.tostring(
                        root,
                        encoding='UTF-8',
                        xml_declaration=True,
                        standalone=True,
                    )

            new_items.append((info, data))

    dst_dir = os.path.dirname(os.path.abspath(dst))
    if dst_dir and not os.path.isdir(dst_dir):
        os.makedirs(dst_dir)
    with zipfile.ZipFile(dst, 'w') as zout:
        for info, data in new_items:
            zout.writestr(info, data)

    return totals, reports

# ---------------------------------------------------------------------------
# 程序入口
# ---------------------------------------------------------------------------

def GetTrimPath(src):
    """把输入路径转换为 FILENAME.trim.docx"""
    base, _ = os.path.splitext(src)
    return f'{ base}.trim.docx'

def PrintResult(src, dst, totals, reports):
    """输出统计结果"""
    print('==========')
    print(f'输入："{ os.path.basename(src)}"')
    print('待确认：')
    for part_name, para_no, i, before, after in reports:
        snip = f'{ before} { after}'
        print(f'  { part_name} 第{ para_no}段 偏移{ i}: "{ snip}"')
    print(
        f'统计：共删除中英文间空格{ totals[DELETE]}处，'
        f'保留英文之间空格{ totals[KEEP]}处，'
        f'保留连续空格{ totals[SKIP_SPACE]}处，'
        f'其他情况保留并报告{ totals[REPORT]}处。'
    )
    print(f'输出："{ os.path.basename(dst)}"')

if __name__ == '__main__':
    for src in sys.argv[1:]:
        dst = GetTrimPath(src)
        totals, reports = ProcessDocx(src, dst)
        PrintResult(src, dst, totals, reports)
```

## 3、运行效果

以我这次处理的一篇140页的Word文档，全文总共有3191个空格，用程序共删除了中英文间空格2499处，保留英文之间空格373处，保留连续空格100处，其他情况保留并报告219处。

也就是78.3%的空格被正确删除，14.8%的空格被正确保留，6.9%还需手动确认处理，已经极大地降低了工作量。

