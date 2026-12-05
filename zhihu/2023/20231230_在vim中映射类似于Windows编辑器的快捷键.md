# 在vim中映射类似于Windows编辑器的快捷键

> 原文链接：http://zhuanlan.zhihu.com/p/675364113
>
> 创建时间：2023-12-30 21:45
>
> 修改时间：2024-03-17 16:35

---

vim编辑器的历史比较久，继承于vi，这个编辑器就更早了。可能拜于年代所赐，里面的快捷键设计似乎不是那么“现代化”，和很多现在的编辑器的热键设计出入很大，里面的命令更不是一般人能记得住的。

但是又确实有一些时候是需用到vim的，比如ssh到服务器或者开发板，只有vim能用的时候。。

我一直知道vim可以remap重定义键盘映射，但是这个vim开局140个文档。。恕我实在是找不到。

感谢 [@吴咏炜](//www.zhihu.com/people/fe05174410abacfd9e82009a6754e79e) 同学提醒，vim内置了名为"mswin.vim"的映射，可以将热键定义为类似于一般文本编辑器的操作体验。

**应用设置步骤如下：**

可以确认下是否存在这个文件，输入命令：

> find / -name mswin.vim 2>/dev/null

会得到一个路径，例如：

> /usr/share/vim/vim80/mswin.vim

然后打开vim，进入命令模式，按下冒号（:）键，输入命令：

> source $VIMRUNTIME/mswin.vim

**我把这个文件的内容输给ChatGPT问了一下，大意是还原了这些热键的功能：**

Ctrl-X / Ctrl-C / Ctrl-V：剪切 / 复制 / 粘贴

Ctrl-Z / Ctrl-Y：撤销 / 重做

Ctrl-A：全选

Ctrl-F：查找

并且支持Shift+光标选中文本。

并且移动光标终于可以支持连续移动了，之前光标移动到行尾继续按右就不会再动了，现在可以跨行移动。

然后再配合上vim原有的i（insert）命令，易用度就比较高了。

（还有一些注释中提到的内容，Ctrl-S 保存、Ctrl-F4 关闭、Ctrl-Tab 切换窗口，不知道为什么没有测试成功，还是用 :wq 来写入和退出文件吧）

**需要注意的是，上面的source每次进入vim都要重新输入。**

如果希望永久设置的话，可以创建一个"~/.vimrc"文件，然后将上面这行代码复制进去保存即可。

**也可以输入一行代码自动完成设置：**

> echo "source \$VIMRUNTIME/mswin.vim" > ~/.vimrc

至于为什么不用nano、或者别的编辑器，因为开发板上的Linux上没有nano：

![img_001](imgs/20231230_214500/img_001.png)

经测试，在一台电脑上的VMware上能使用Ctrl-C/X/V这些快捷键，另一台电脑上的VMware上则不行。用Moba软件ssh到华为开发板上的vim上也不行。

推测原因可能是vim剪切板和系统剪切板不互通，找到一个替代解决办法，使用vim内置的1号剪切板进行交互，可以在**vim内部**使用Ctrl-C/X/V这些快捷键，但是无法和系统剪切板交互：

打开vim配置文件：

> vim ~/.vimrc

仿照mswin.vim中的映射命令，在source命令**之后**添加4行，其中数字1的意思是通过剪切板1进行交互。修改完的全部内容应为：

> source $VIMRUNTIME/mswin.vimvnoremap <C-X> "1xvnoremap <C-C> "1ynoremap  <C-V> "1gPinoremap <C-V> <C-R>1

另外前面提到的Ctrl-S无法使用，是因为Ctrl-S键会触发XOFF信号，暂停屏幕上的输出，按Ctrl-Q键可以恢复。这跟vim没有关系，在shell中按下Ctrl-S键也会卡住。

所以我映射了**在命令模式下** Q / Shift-Q / W / Shift-W 这几个按键的作用，Q就是Quit退出（未保存会提醒），Shift-Q是强制退出，W是Write保存（保存成功会有提醒），Shift-W是保存退出。

在文件最后添加如下代码即可：

> noremap q :q<CR>noremap Q :q!<CR>noremap w :w<CR>noremap W :wq<CR>

20240317更新：

文中提到**剪切板无法使用时无法使用映射快捷键**的问题已提交pr，现已合并至vim仓库主干（✌）：

不过需要更新到vim最新版（v9.1）才会有变化。。

如果想要在包管理器里安装的vim（v8.0或v9.0）中生效这个配置，可以单独下载这个mswin.vim文件，原位替换即可：

