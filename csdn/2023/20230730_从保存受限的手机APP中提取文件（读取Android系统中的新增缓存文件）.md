# 从保存受限的手机APP中提取文件（读取Android系统中的新增缓存文件）

> 原文链接：https://blog.csdn.net/weixin_39804265/article/details/131938116
>
> 创建时间：2023-07-30 09:25:42
>
> 修改时间：2023-07-30 09:36:18

---

这个手机APP的权限可能设置了**无法在应用内保存文件**，但是这个文件实际上一定存在于本地的某个地方，本文的方法通过遍历**最后修改日期**在**今天**的文件，很容易就可以找到它。

首先安装一个`QPython`，这个软件可以允许你在**安卓手机**上运行Python程序：

![img_001](imgs/20230730_092542/img_001.png)

然后新建一个脚本，运行如下代码：

```python
import os, time

MIN_DATE = time.localtime()[:3]
MIN_SIZE = 1e6

result = []
os.chdir('..')
print('Dir:', os.getcwd())
for root, _, files in os.walk('.'):
    for file in files:
        path = os.path.join(root, file)
        size = os.stat(path).st_size
        mtime = time.localtime(os.stat(path).st_mtime)
        if mtime > MIN_DATE and size > MIN_SIZE:
            result.append((size, mtime[3:6], path))

for item in sorted(result):
    print(*item)

print('Total:', len(result))
```

其中`MIN_DATE`用于过滤显示**最后修改时间**在指定时间**之后**的文件，这里自动获取的**今天**的日期。

其中`MIN_SIZE`用于过滤显示**文件大小**大于设定大小的文件，这里的`1e6`就是**1MB**的大小。

最后结果按照文件大小排序，并返回文件大小、文件修改日期的时分秒、和文件路径的3元组数据：

![img_002](imgs/20230730_092542/img_002.png)

为了缩小范围，可以先在运行前清除APP的缓存，然后重新在APP中访问文件。这样文件会重新下载，在更加可知的时间范围内创建本地缓存，缩小检索范围。

看到路径、文件名、文件格式，觉得差不多的都可以试一下。

然后根据文件路径在文件浏览器中找一下即可：

![img_003](imgs/20230730_092542/img_003.png)

比方说翎信，在APP内提示无法保存文件，但是在缓存目录中可以找到加载过的文件：

> ~/Android/data/com.htkx.wxwork/files/tencent/LocalWeixinWork/com.htkx.wxwork/filecache/

