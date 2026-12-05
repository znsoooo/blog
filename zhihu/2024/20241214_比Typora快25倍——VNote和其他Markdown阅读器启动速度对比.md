# 比Typora快25倍——VNote和其他Markdown阅读器启动速度对比

> 原文链接：http://zhuanlan.zhihu.com/p/12559057940
>
> 创建时间：2024-12-14 19:04
>
> 修改时间：2024-12-16 19:40

---

国产软件Typora使用Markdown编辑体验很好，但是Typora选用了万恶之源的Electron框架，打开一个文件启动速度需要5秒钟，启动速度实在是太慢了！！！

[知乎上的提问](https://www.zhihu.com/question/6356620496)也没人回答，我干脆一口气下了16款Markdown编辑器，横向对比了一下究竟哪个Markdown编辑器的启动速度最快。

**测试环境：**

8代i7电脑、16GB内存。

![img_001](imgs/20241214_190400/img_001.png)

**测试Markdown编辑器（共16款）：**

BoostNote、Cmd、Inkdrop、Laverna、MarkdownPad2、MarkText、Notable、Notepad++、Obsidian、PyCharm、Simplenote、Typora、VNote、VSCode、Zettlr。

**测试方法：**

打开一个10KB的md文件，其中包含标题、表格等样式。

做了一个显示计时功能的小控件，录屏记录用编辑器打开md文件各阶段的时间。其中包括**点下启动到显示出窗口**的时间、和**启动到完成加载md文件**并渲染正确的时间。

其中“显示出窗口”的时间是直接给人“卡顿”的感觉，因为如果双击之后窗口不显示，给人的感觉就是“没反应”。

而后者是整体完成启动的时间，全部加载完成才能“开始查看”。

**Typora和VNote启动速度对比：**

Typora使用的是Electron框架，所以启动速度非常慢。VNote也是国产软件，但使用Qt框架实现，所以比Electron框架快了很多。

![img_002](imgs/20241214_190400/img_002.jpg)

Typora和VNote启动速度对比

VNote在启动过程中有“闪烁”的现象，这个问题可以在“设置 - 通用”中打开“最小化到系统托盘”开关来消除：

![img_003](imgs/20241214_190400/img_003.png)

原理是第一次启动之后关闭VNote将最小化到系统托盘而非完全退出，所以再次打开文件页面没有重新加载布局，因此就不会闪烁。但是Typora中没有类似的设置。

另一方面最小化到系统托盘之后的VNote打开已经打开过的md文件，实际上只是将页面呼出到前台，自然显示速度非常快。所以为了公平对比，我分别测试了完全关闭、页面内关闭md文件、和最小化到后台后再次呼出，分别的时间计算。

**汇总结论：**

![img_004](imgs/20241214_190400/img_004.png)

Typora和VNote启动速度对比

**其他几款编辑器的启动速度对比：**

![img_005](imgs/20241214_190400/img_005.jpg)

02:20

13款Markdown阅读器启动速对比

**汇总结论：**

![img_006](imgs/20241214_190400/img_006.png)

13款Markdown阅读器启动速对比

可以看到，VNote在从托盘启动打开文件时，速度和基于C++编写且**无渲染**的Notepad++处于一个数量级，可以说启动速度非常快了。

VSCode和Typora都是基于Electron开发，VSCode速度垫底，比Typora速度还慢我是没想到的。而且VSCode打开文件之后还要手动启用渲染，又要耗时1.13秒，总时长就7秒了，可以说是非常慢了。

**其他测试的Markdown阅读器：**

Cmd、Inkdrop、Laverna、MarkdownPad2、Notable、Obsidian、Simplenote。

其他几款不好用我就直接就卸载了，其中MarkdownPad2渲染有问题无法显示表格和代码块、Obsidian启动速度既慢还无法单独打开一个文件查看、Notable打开之后需要手动导入md文件。

另外几个要么打不开、要么需要登录才能使用，不符合我的需求。

**下载链接：**

[VNote-3.18.2](https://link.zhihu.com/?target=https%3A//github.com/vnotex/vnote/releases/tag/continuous-build)（带windows7后缀或者不带的zip文件都可以使用）

[Typora-0.9.98](https://link.zhihu.com/?target=https%3A//typoraio.cn/windows/dev_release.html)（最后的免费版，但是里面的下载链接似乎已经失效）

[Typora-1.9.5](https://link.zhihu.com/?target=https%3A//typoraio.cn/releases/all)（最新更新版）
