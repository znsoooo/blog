# mini-editor - 一个仅用 ASCII 控制键、键盘驱动的极简终端文本编辑器

> 原文链接：http://zhuanlan.zhihu.com/p/2106145469751739983
>
> 创建时间：2026-11-28 08:54
>
> 修改时间：2026-11-28 08:54

---

## 一、Vim的键位能不能改

前几年的时候和Vim爱好者争吵过一个问题，我说hjkl表示上下左右这个设计不好，不如设计成ijkl。还有很多的快捷键也没有规律，很难记忆。

然后他们就说了，“你知道hjkl是什么历史渊源吗？”，哦，我当然知道，但是历史归历史，现在归现在。Vim不是有史以来的第一个计算机文本编辑器，也不是最后一个。

Vim的前身是ed编辑器，Vim的键位和ed的编辑器键位并不一样，但是并没有人批评Vim破坏了ed的“传统”。

从微软开始把Ctrl-Z/X/C/V键位发扬光大，因为靠近左手Ctrl区，所以操作也很方便，后来大多数编辑器开始跟进。然后Vimer开始不开心了，u/Ctrl-r/dd/y/Y/p/P才是正统！微软违背了祖宗的决定！我……

甚至连QWERTY键盘本身，在手机时代键位也发生了变化——变成了9宫格、符号键位变成了在字母上方。

习惯是有惯性的，但是有惯性不意味着永远不会停下来、永远不会转变方向。

## 二、键位是否必须是单词的缩写

我曾提出不如将ijkl设计为方向键的上下左右功能，而不是原有的hjkl，至于原有的i（插入）放到哪里，想放到哪里放到哪里，甚至和h替换都可以，而我设想的是放到Esc，按一次Esc可以在编辑模式和显示模式之间切换。

但是Vimer又开始说了，“你把i用掉了那插入怎么办？i可是insert的意思，换成别的字母那意思可就不一样了！”

听到Vim的快捷键是英文缩写我就觉得好笑，Vim中确实有不少快捷键是英文单词的缩写，但是这可称不上的是“有规律”。首先hjkl显然不是缩写；然后g是缩写，但是gg是什么的缩写？G又是什么的缩写？在哪里体现了“头”和“尾”的含义？u是undo，r是redo还可以，但是为什么r需要加一个Ctrl，但是u就不需要？A为什么是行尾，o和O为什么是新行？又在哪里体现了“上方”和“下方”的概念？为什么Y等价于yy，但是D不等价于dd？

## 三、我的设计思路

当然Vim也有优点，它在不离开键盘核心区的前提下就可以完成全部编辑功能操作，这一点确实很极客。Vim经常被在ssh时使用，带Ctrl的快捷键经常被占用，Vim可以避开大部分冲突。

所以我的设计思路是将现在常见编辑器的Ctrl-Z/X/C/V替换为z/Z/x/c/v，也就是不按Ctrl，同理还有a全选、u/U切换大小写、d/D复制行/删除行、t/T缩进。

而按Esc是在编辑功能和控制功能之间切换，还增加了b/B前后删除，[/]翻页，</>Home/End。同时按住Shift+ijkl或其他光标控制键，就等价于选区文本。

所有功能全部使用ASCII字符实现，同样不用离开键盘核心区就可以完成编辑功能，也不会被终端误识别为别的含义的组合按键。

然而Vimer还是喷，说You can you up，你有本事自己写一个，写不出来就是口嗨。对不起，我不是专业的程序员，对我来说复杂度还是太高了，我确实写不出来。。

## 四、替代的解决办法

在和Vim爱好者争吵的过程中，也有一些网友认可我认为Vim的快捷键确实比较难记（也有一些网友认为记不住Vim快捷键完全是你自己的问题，“我能记住你怎么就记不住”），然后尝试帮我解决这个问题，他提醒我Vim是可以支持配置的。

然后我发现Vim配置了之后就可以支持Ctrl-Z/X/C/V快捷键了。。我设想支持的z/x/c/v不带Ctrl的操作映射也基本能实现。。

并且nano也支持快捷键配置（nano的键位其实也不是Ctrl-Z/X/C/V键位，但是为什么没有人吐槽像vim一样难用呢？因为nano下方自带提示）。

现在按键就不那么难记了，所以很长时间我这个开发计划也就搁置了。

已经做出来的映射分享一下：

**vimrc映射分享：**

```
" ~/.vimrc

" 全局设置
set number
set autoindent
set expandtab
set tabstop=4
set shiftwidth=4

" 基础设置
set whichwrap+=h,l,b,s,<,>,[,]
set backspace=indent,eol,start
set virtualedit+=block,onemore
noremap <BS> X
noremap <CR> i<CR><Esc>
noremap <Space> i<Space><Esc>
nnoremap <Tab> i
inoremap <Tab> <Esc>l
nnoremap <Esc> i
inoremap <Esc> <Esc>l
nnoremap b <C-V>

" 退出/保存
noremap q :q<CR>
noremap Q :q!<CR>
noremap s :w<CR>
noremap S :wq<CR>

" 光标操作
noremap a ggvG$
nnoremap i k
nnoremap k j
nnoremap j h
nnoremap l l
nnoremap I vk
nnoremap K vj
nnoremap J vh
nnoremap L v
vnoremap i <Esc>k
vnoremap k <Esc>j
vnoremap j <Esc>h
vnoremap l <Esc>l
vnoremap I k
vnoremap K j
vnoremap J h
vnoremap L l

nnoremap [ b
nnoremap ] w
nnoremap { vb
nnoremap } vw
vnoremap [ <Esc>b
vnoremap ] <Esc>w
vnoremap { b
vnoremap } w

nnoremap - <C-U>
nnoremap = <C-D>
nnoremap _ v<C-U>
nnoremap + v<C-D>
vnoremap - <Esc><C-U>
vnoremap = <Esc><C-D>
vnoremap _ <C-U>
vnoremap + <C-D>

" 撤销/重做/拷贝/剪切/粘贴
noremap z u
noremap Z <C-R>
nnoremap c yy
nnoremap v Pl
vnoremap x x
vnoremap c y
vnoremap v Pl

" 缩进/重复行/删除行/转大小写
nnoremap t >>
nnoremap T <<
vnoremap t >
vnoremap T <
noremap d yyP
noremap D dd
nnoremap u guw
nnoremap U gUw
vnoremap u gu
vnoremap U gU
```

**nanorc映射分享：**

```
# ~/.nanorc

# ---- 基础行为 ----
set autoindent
set tabsize 4
set tabstospaces
set linenumbers
set historylog
set mouse
set nohelp

# ---- 常用键位 ----
bind ^X  cut        main
bind ^C  copytext   main
bind ^V  uncut      all
bind ^Z  undo       main
bind ^Y  redo       main
bind ^S  savefile   all
bind ^Q  exit       all

# ---- 搜索替换 ----
bind ^F  whereis      all
bind F3  findnext     all
bind F2  findprevious all
bind ^R  replace      all
bind ^G  gotoline     all
```

## 五、AI Agent帮我实现了

迫于我的能力受限，我一直未能按照我的想法设计出来一个全新的编辑器。

并且由于我知道了vim和nano也可以配置，可以配置成Ctrl-Z/X/C/V键位后，操作也很方便了，自己造轮子的需求已经不太强烈了。

但是现在有了AI Agent帮我Vibe Coding，反正闲着也是闲着，我终于还是把这个功能实现了。

现在这个编辑器还是一个玩具的状态，它不支持打开多个文件、不支持闪退恢复、对中文字符选区支持不是很好、也不支持配置（只能改代码然后重新编译），但是它能用了。

我不推荐你依赖这个编辑器，甚至不推荐你在此基础上二次开发，但是你可以试一试。

项目地址：[https://github.com/znsoooo/mini-editor](https://link.zhihu.com/?target=https%3A//github.com/znsoooo/mini-editor)

我觉得还是挺好玩的。

