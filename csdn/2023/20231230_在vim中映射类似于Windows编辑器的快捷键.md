# 在vim中映射类似于Windows编辑器的快捷键

> 原文链接：https://blog.csdn.net/weixin_39804265/article/details/135310195
>
> 创建时间：2023-12-30 21:57:49
>
> 修改时间：2024-01-12 07:14:50

---

## 0、需求背景

vim编辑器的历史比较久，继承于vi，这个编辑器就更早了。可能拜于年代所赐，里面的快捷键设计似乎不是那么“现代化”，和很多现在的编辑器的热键设计出入很大，里面的命令更不是一般人能记得住的。

我一直知道vim可以remap重定义键盘映射，但是这个vim开局140个文档。。恕我实在是找不到。

后来经网友提醒，vim内置了名为 `mswin.vim` 的映射，可以将热键定义为类似于一般文本编辑器的操作体验。

## 1、映射全选撤销重做

打开vim，进入命令模式，按下冒号 `:` 键，输入命令：

> source $VIMRUNTIME/mswin.vim

**需要注意的是，这个命令每次进入vim都要重新输入**。如果希望永久设置的话，可以创建一个 `~/.vimrc` 文件，然后将这行代码复制进去保存即可。

**或者可以一行代码自动完成文件创建和设置：**

> echo “source \$VIMRUNTIME/mswin.vim” > ~/.vimrc

**经测试，这些映射还原了这些按键的功能：**

- Ctrl-X / Ctrl-C / Ctrl-V：剪切 / 复制 / 粘贴
- Ctrl-Z / Ctrl-Y：撤销 / 重做
- Ctrl-A：全选
- Ctrl-F：查找
- 支持Shift+光标选中文本
- 光标支持跨行连续移动（之前光标移动到行尾继续按右就不会再移动了）

另外注释中提到的其他内容，Ctrl-S 保存、Ctrl-F4 关闭、Ctrl-Tab 切换窗口，这些没有测试成功。

## 2、映射内置剪切板

经测试，部分电脑或软件不支持剪切板快捷键的操作映射，推测原因可能是vim剪切板和系统剪切板不互通。

找到一个替代解决办法，使用vim内置的1号剪切板进行交互，可以在vim内部使用 Ctrl+CXV 这些快捷键，但是无法和系统剪切板交互：

**打开vim配置文件：**

> vim ~/.vimrc

仿照 mswin.vim 中的映射命令，在 source 命令之后添加4行，其中数字1的意思是通过剪切板1进行交互。

**修改完的全部内容应为：**

> source $VIMRUNTIME/mswin.vim
> vnoremap <C-X> "1x
> vnoremap <C-C> "1y
> noremap <C-V> "1gP
> inoremap <C-V> <C-R>1

## 3、映射保存和退出

前面提到 Ctrl-S 无法使用，是因为 Ctrl-S 键会触发XOFF信号，暂停屏幕上的输出，按 Ctrl-Q 键可以恢复。这跟vim没有关系，在shell中按下 Ctrl-S 键也会卡住。

所以我映射了在命令模式下 `Q` / `Shift-Q` / `W` / `Shift-W` 这几个按键的作用，其中 `Q` 就是Quit退出（未保存会提醒），`Shift-Q` 是强制退出，`W` 是Write保存（保存成功会有提醒），`Shift-W` 是保存退出。

**在文件最后添加如下代码即可：**

> noremap q :q<CR>
> noremap Q :q!<CR>
> noremap w :w<CR>
> noremap W :wq<CR>

