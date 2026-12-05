# 在Windows上用MinGW编译OpenCV项目运行全流程

> 原文链接：https://blog.csdn.net/weixin_39804265/article/details/139133921
>
> 创建时间：2024-06-22 08:00:32
>
> 修改时间：2024-06-22 16:48:11

---

## 一、准备软件

- [OpenCV源码](https://github.com/opencv/opencv)

- [CMake工具](https://cmake.org/download/)

- [MinGW工具链](https://sourceforge.net/projects/mingw-w64/files/)（需要选用 posix 线程版本：[原因见此](https://blog.csdn.net/weixin_43455581/article/details/135692389)）

## 二、操作步骤

官网提供了[VC16构建版本的二进制包](https://github.com/opencv/opencv/releases)，但是[没有给出GCC编译的版本](https://www.zhihu.com/question/380525785)。所以如果使用MinGW进行构建，那就只能从源码开始构建了。

但是如果你愿意用MSVC的话，那就可以跳过编译的步骤（当然也可以不跳过），直接使用二进制文件，进行后面的软件设计：

