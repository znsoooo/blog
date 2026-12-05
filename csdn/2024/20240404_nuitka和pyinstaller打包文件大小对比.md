# nuitka和pyinstaller打包文件大小对比

> 原文链接：https://blog.csdn.net/weixin_39804265/article/details/137260111
>
> 创建时间：2024-04-04 11:07:09
>
> 修改时间：2024-04-04 11:23:56

---

最近看到一篇文章，介绍nuitka打包Python程序：[比较PyInstaller和Nuitka](https://zhuanlan.zhihu.com/p/463597594)

听说Nuitka打包文件会获得更小的文件体积，我准备测试一下。

### 1、用两种方式打包程序

写一个简单的wxPython程序：

```python
# demo.py

import wx

app = wx.App()
frame = wx.Frame(None, -1, 'Test Window')
frame.Center
```

