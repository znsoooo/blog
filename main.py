"""示例运行：把微信公众号、CSDN、知乎的文章转换为 Markdown。"""

import os

from csdn import ConvertCsdn
from weixin import ConvertWeixin
from zhihu import ConvertZhihu


def GetUrls(path):
    with open(path) as f:
        return f.read().splitlines()


if __name__ == '__main__':
    output_root = os.path.dirname(os.path.abspath(__file__))
    for url in GetUrls('weixin/urls.txt'):
        ConvertWeixin(url, output_root)
    for url in GetUrls('csdn/urls.txt'):
        ConvertCsdn(url, output_root)
    for url in GetUrls('zhihu/urls.txt'):
        ConvertZhihu(url, output_root)
