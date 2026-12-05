# 个人博客收录

汇总我在各门户网站发布的文章，按网站来源分类整理，已保存成 Markdown 格式，图片保存本地，可进入链接导航。

## 文章分类

- [微信公众号](weixin/README.md)
- [CSDN](csdn/README.md)
- [知乎](zhihu/README.md)
- [百度](baidu/README.md)
- [人人](renren/README.md)

## 使用方法

安装依赖：

```bash
pip install requests beautifulsoup4 playwright
```

下载文章：

```bash
python main.py
```

刷新文章列表：

```bash
python update_readme.py
```

## 实现功能

- **保存内容**：保存每篇文章为 Markdown 格式，包含标题、原文链接、创建时间、修改时间和正文，正文中的图片下载到本地。
- **目录结构**：文章按 `网站/年份/` 存放，文件名存为 `创建日期_文章名.md`；图片放在同级的 `imgs/创建日期_时间/` 下，保留原始图片后缀名。
- **文章列表**：每个网站的 `README.md` 按年份分组、创建时间排序，提供文章的相对链接。

