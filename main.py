"""示例运行：把微信公众号、CSDN、知乎的文章转换为 Markdown。"""

import os

from csdn import ConvertCsdn
from weixin import ConvertWeixin
from zhihu import ConvertZhihu


if __name__ == '__main__':
    output_root = os.path.dirname(os.path.abspath(__file__))
    ConvertWeixin('https://mp.weixin.qq.com/s/IMrU6cmEYPf09SNuHqt0bw', output_root)
    ConvertCsdn('https://blog.csdn.net/weixin_39804265/article/details/105127786', output_root)
    ConvertZhihu('http://zhuanlan.zhihu.com/p/595999335', output_root)
