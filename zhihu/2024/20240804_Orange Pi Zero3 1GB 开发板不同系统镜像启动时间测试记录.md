# Orange Pi Zero3 1GB 开发板不同系统镜像启动时间测试记录

> 原文链接：http://zhuanlan.zhihu.com/p/712529667
>
> 创建时间：2024-08-04 07:42
>
> 修改时间：2024-08-04 09:33

---

最近买了 Orange Pi Zero3 1GB 内存版本，价格99元：

![img_001](imgs/20240804_074200/img_001.png)

在[开发文档](https://link.zhihu.com/?target=http%3A//www.orangepi.cn/html/hardWare/computerAndMicrocontrollers/service-and-support/Orange-Pi-Zero-3.html)中，总共支持这些镜像：

![img_002](imgs/20240804_074200/img_002.png)

一开始测试了Ubuntu，启动速度有惊人的70+秒。。

我知道我的板子配置是差，但是这也太差了，所以干脆把所有镜像都测试了一遍。

没有下载安卓和Linux源码、Ubuntu和Debian只下载了无桌面的Server版，下载的文件和大小分别是：

![img_003](imgs/20240804_074200/img_003.png)

Talk is cheap，直接给出结论：

镜像 | 文件大小（解压后） | 启动时间 | 登录用户/密码 |
Orange Pi OS | 5.90 GB | 30 秒 | 文档里没给密码 |
Ubuntu-2020 | 1.92 GB | 78 秒 | orangepi |
Debian-11 | 2.08 GB | 75 秒 | orangepi |
OpenWRT | 126 MB | 35 秒 | 忘了，好像是自己创建 |
Armbian | 1.74 GB | 21 秒 | 自己创建 |
kali | 2.00 GB | 48 秒 | kali/kali |
raspberry-pi-os | 1.60 GB | 21 秒 | 需连接HDMI后设置 |

- 启动时间指从上电到完成进入账户的掐表计时时间。
- OpenWRT 系统里没有 gcc、Python，其他几个里我记得都有。
- RaspiOS 需要连接HDMI显示器才能新建用户和设置密码，所以我就没测试：

![img_004](imgs/20240804_074200/img_004.png)

使用 `systemd-analyze blame` 命令可以统计系统服务的启动时间。

Ubuntu 和 Debian 的 kernel 部分占时 47/45 秒左右， userspace 部分占 11 秒左右。但是加起来不等于系统启动的总时间，前面我说了启动计时是掐表时间。

kernel 部分占了较多，怕把系统搞崩了，我也不敢优化。以上都是除了初始化以外不做任何设置的第N次系统启动的时间计时。

有没有大佬有OrangePi开发板系统启动时间优化经验的？求交流。

