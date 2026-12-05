# Python不使用GUI图形库弹出消息框和文件选择框和程序打包

> 原文链接：https://blog.csdn.net/weixin_39804265/article/details/123345534
>
> 创建时间：2022-05-28 14:58:19
>
> 修改时间：2022-05-28 15:00:35

---

#### 目录

- [需求背景](#_2)
- [开发命令行参数](#_7)
- [使用GUI界面输入参数](#GUI_14)
- [不使用GUI库开发用户交互界面](#GUI_29)
- - [多文件选择](#_176)
- [默认文件类型](#_185)
- [打包文件大小对比](#_190)

## 需求背景

Python作为一款容易上手的编程语言，经常用于编写一些简单又实用的程序功能。写好的代码源文件别人可以参考，对其中的内容进行修改，就可以结合自己的应用场景进行调用。

但是这么做**需要对方的电脑上安装Python的环境**，如果对方电脑没有使用环境，可以用`pyinstaller`将程序打包成`exe`可执行程序，这样在别人的电脑上就可以不需要依赖环境直接运行。

## 开发命令行参数

但是程序被打包成`exe`，就不能根据自己的需要修改代码。但是程序通常都是需要有一个`输入`，比如**对待处理的文件进行处理**，那么输入信息就是一个`路径`。

程序员喜欢开发命令行参数，运行程序的时候带参数启动，相当于为程序增加了一个外界参数的输入通道。

这个方法很好，但是不是人人都是程序员，**面向普通用户的时候带来了非常大的困难**，因为每次都要编写详细的使用说明，他们才能看得懂。

## 使用GUI界面输入参数

用户界面的伟大之处，在于**以图形化的方式，简单直观地展现了程序的使用方法**。在Python程序中设计GUI操作界面，可以指引用户配置需要的参数。

Python有内建的GUI库，可以使用`tkinter`编写简单的界面。好处是`tkinter`库是系统内建，不需要额外安装第三方库。

但是`tkinter`的语言简陋，**运行效率低、缺乏控件、语法晦涩难懂**。使用更高阶的GUI库，通常的选择是`wxPython`或者`PyQt`。

使用`pyinstaller`对`PyQt`编写的界面进行打包测试，一个简单的空界面需要**33MB**。而使用`wxPython`，大小只有**11MB**，仅略大于使用`tkinter`编写界面的**9MB**[1](#fn1)。

复杂的界面可以使用`wxPython`进行编写，但是大部分时候，使用Python的脚本**并不需要复杂的交互界面**。有时仅仅需要在启动的时候**选择需要处理的文件路径**、运行结束之后**选择需要保存的文件路径**，以及一些简单的**消息提示**就可以了。

这个时候使用使用功能丰富的GUI库，岂不是杀鸡要用牛刀？

而且不仅如此，即使体量最小的`tkinter`，**仍然比不包含界面的程序增大了不少**。而且最要命的是，用`tkinter`打包成单一文件的`exe`后，启动时需要解压出**800多个临时文件**，影响软件的冷启动速度，要3-4秒钟才能打开应用程序，**这实在是太糟糕了！**

## 不使用GUI库开发用户交互界面

难道就没有一种打开**简单的用户交互界面**，同时不会带来这么多糟糕影响的解决办法吗？

首先是解决**消息提示框**，实现调用`user32.dll`中的**Windows API**：

```python
import ctypes
messagebox = lambda info, title='Message', style=0: ctypes.windll.user32.MessageBoxW(0, str(info), str(title), style)
messagebox('Hello world!')
```

**窗口效果：**

![img_001](imgs/20220528_145819/img_001.png)

然后我在网上看到了一段神奇的程序调用方法[2](#fn2)，使用`ctypes`库实现**选择文件路径对话框**。经过简化修改为：

```python
import ctypes
from ctypes.wintypes import DWORD, WORD, LPARAM, LPVOID, HWND, HINSTANCE

comdlg32 = ctypes.windll.comdlg32
LPOFNHOOKPROC = ctypes.c_void_p
LPCSTR = LPSTR = ctypes.c_wchar_p

OFN_ENABLESIZING    = 0x00800000
OFN_PATHMUSTEXIST   = 0x00000800
OFN_OVERWRITEPROMPT = 0x00000002
OFN_NOCHANGEDIR     = 0x00000008
MAX_PATH            = 1024

class OPENFILENAME(ctypes.Structure):
    _fields_ = [('lStructSize',       DWORD),
                ('hwndOwner',         HWND),
                ('hInstance',         HINSTANCE),
                ('lpstrFilter',       LPCSTR),
                ('lpstrCustomFilter', LPSTR),
                ('nMaxCustFilter',    DWORD),
                ('nFilterIndex',      DWORD),
                ('lpstrFile',         LPSTR),
                ('nMaxFile',          DWORD),
                ('lpstrFileTitle',    LPSTR),
                ('nMaxFileTitle',     DWORD),
                ('lpstrInitialDir',   LPCSTR),
                ('lpstrTitle',        LPCSTR),
                ('Flags',             DWORD),
                ('nFileOffset',       WORD),
                ('nFileExtension',    WORD),
                ('lpstrDefExt',       LPCSTR),
                ('lCustData',         LPARAM),
                ('lpfnHook',          LPOFNHOOKPROC),
                ('lpTemplateName',    LPCSTR),
                ('pvReserved',        LPVOID),
                ('dwReserved',        DWORD),
                ('FlagsEx',           DWORD)]

def BuildOFN(title, filter, buf):
    ofn = OPENFILENAME()
    ofn.lStructSize = ctypes.sizeof(OPENFILENAME)
    ofn.lpstrTitle = title
    ofn.lpstrFile = ctypes.cast(buf, LPSTR)
    ofn.nMaxFile = MAX_PATH
    ofn.lpstrFilter = filter # 'All types (*.*)\0*.*\0'
    ofn.Flags = OFN_ENABLESIZING | OFN_PATHMUSTEXIST | OFN_OVERWRITEPROMPT | OFN_NOCHANGEDIR
    return ofn

def FileDialog(call, title, filter, path):
    filter = filter.replace('|', '\0')
    if filter and not filter.endswith('\0'):
        filter += '\0'
    buf = ctypes.create_unicode_buffer(path, MAX_PATH)
    ofn = BuildOFN(title, filter, buf)
    if call(ctypes.byref(ofn)):
        return buf[:].split('\0', 1)[0]

def OpenFileDialog(title=None, filter='', path=''):
    return FileDialog(comdlg32.GetOpenFileNameW, title, filter, path)

def SaveFileDialog(title=None, filter='', path=''):
    return FileDialog(comdlg32.GetSaveFileNameW, title, filter, path)

if __name__ == '__main__':
    path = OpenFileDialog()
    print(path)
    path = SaveFileDialog()
    print(path)
```

**窗口效果：**

![img_002](imgs/20220528_145819/img_002.png)

以及**选择文件夹路径对话框**[3](#fn3)，其中`SHBrowseForFolder`函数的返回值`pidl`是指针，在32位和64位操作系统之间有兼容性问题[4](#fn4)，需要设置成为`LPVOID`类型做兼容性修改：

```python
import ctypes
from ctypes.wintypes import LPSTR, LPCSTR, LPARAM, LPVOID, HWND

ole32 = ctypes.windll.ole32
shell32 = ctypes.windll.shell32

BIF_EDITBOX        = 0x0010
BIF_NEWDIALOGSTYLE = 0x0040
BIF_USENEWUI       = 0x0050
MAX_PATH           = 1024

class BROWSEINFO(ctypes.Structure):
    _fields_ = [
        ('hwndOwner',      HWND),
        ('pidlRoot',       LPVOID),
        ('pszDisplayName', LPSTR),
        ('lpszTitle',      LPCSTR),
        ('ulFlags',        ctypes.c_uint),
        ('lpfn',           LPVOID),
        ('lParam',         LPARAM),
        ('iImage',         ctypes.c_int)
    ]

def DirDialog(message=None):
    bi = BROWSEINFO()
    bi.pszDisplayName = ctypes.c_char_p(b'\0' * MAX_PATH)
    if message:
        bi.lpszTitle = message.encode('gbk')
    bi.ulFlags = BIF_USENEWUI

    shell32.SHBrowseForFolder.restype = LPVOID
    pidl = LPVOID(shell32.SHBrowseForFolder(ctypes.byref(bi)))
    if pidl:
        path = ctypes.c_char_p(b'\0' * MAX_PATH)
        shell32.SHGetPathFromIDList(pidl, path)
        ole32.CoTaskMemFree(pidl)
        result = path.value.decode('gbk')
        return result

if __name__ == '__main__':
    path = DirDialog()
    print(path)
```

**窗口效果：**

![img_003](imgs/20220528_145819/img_003.png)

还有更多的一些**通用对话框**的调用方法，文末附有链接[5](#fn5)，有兴趣的同学可以参考。

当然，要实现这样的功能，必须要在`Windows`平台的系统上运行。但是既然你已经选择了打包`exe`程序并发给其他人，那自然也必须是`Windows`平台了，**就不要考虑跨平台的兼容性了**。

### 多文件选择

使用上面的方法能同时选择多个文件，但是上述方法还是有文件数量的限制的[6](#fn6)。

请看MSDN上的说明：

> To allow the user to select multiple files, set the **OFN_ALLOWMULTISELECT** flag before calling **DoModal**. You need to supply your own filename buffer to accommodate the returned list of multiple filenames. Do this by replacing **m_ofn.lpstrFile** with a pointer to a buffer you have allocated, after constructing the **CFileDialog**, but before calling **DoModal**. Additionally, you must set **m_ofn.nMaxFile** with the number of characters in the buffer pointed to by **m_ofn.lpstrFile**.

由上可知，要实现多选，首先要设置`OFN_ALLOWMULTISELECT`标志，其次就是`filename` buffer的大小了，因为当添加的文件很多时，需要一个足够大的空间去存储。

### 默认文件类型

在`Python 3.6.8`平台上，设置默认文件类型`filter`始终得不到想要的结果，解决许久未果，后来发现这是一个bug[7](#fn7)，无法解决。。![img_004](imgs/20220528_145819/img_004.png)

不过这个问题在`Python 3.8`上已经得到了修复。

## 打包文件大小对比

对比空程序，和分别使用`ctypes`、`tkinter`、`wx`模块实现**文件路径选择、和消息弹出框功能**，打包文件的大小：

类别 | 文件大小 |空程序 | 4749 KB |
ctypes | 4751 KB |
tkinter | 7159 KB |
wxPython | 9001 KB |
PyQt5 | 34016 KB |

可以看出，通过使用`ctypes`库，调用系统API打开文件路径对话框和消息提示对话框，**打包文件大小只增加了2KB**。

- [tkinter、wxPython、PyQt，3种GUI库打包文件大小对比](https://blog.csdn.net/weixin_39804265/article/details/123347469) [↩︎](#fnref1)
- [win32 GetOpenFileName using ctypes](https://gist.github.com/nicomgd/1097a0b7ca3715da4e71) [↩︎](#fnref2)
- [DeDRM_tools - askfolder_ed.py](https://github.com/apprenticeharper/DeDRM_tools/blob/master/DeDRM_plugin/askfolder_ed.py) [↩︎](#fnref3)
- [Python x64下ctypes动态链接库出现access violation的原因分析](https://www.polarxiong.com/archives/Python-x64%E4%B8%8Bctypes%E5%8A%A8%E6%80%81%E9%93%BE%E6%8E%A5%E5%BA%93%E5%87%BA%E7%8E%B0access-violation%E7%9A%84%E5%8E%9F%E5%9B%A0%E5%88%86%E6%9E%90.html) [↩︎](#fnref4)
- [ProjectExist - EasyDialogsWin.py](https://github.com/Nolanlemahn/ProjectExist/blob/master/game/EasyDialogsWin.py) [↩︎](#fnref5)
- [弹出文件选择对话框（支持多选）](https://blog.csdn.net/wwkaven/article/details/36623807) [↩︎](#fnref6)
- [issue 32745: ctypes string pointer fields should accept embedded null characters](https://bugs.python.org/issue32745) [↩︎](#fnref7)

