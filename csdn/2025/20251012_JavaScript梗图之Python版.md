# JavaScript梗图之Python版

> 原文链接：https://blog.csdn.net/weixin_39804265/article/details/153062949
>
> 创建时间：2025-10-12 12:34:55
>
> 修改时间：2025-10-12 16:48:09

---

## 一、前情提要

最近我发了一篇有关[吐槽JavaScript的回答](https://www.zhihu.com/question/1910388738661549773/answer/1958642412403528597)火了，是放了这两张图：

![img_001](imgs/20251012_123455/img_001.png) ![img_002](imgs/20251012_123455/img_002.png)

## 二、梗图Python版

于是我就在想，**类似的对比条件**在Python中会如何表现呢？

在对比前我会做出如下调整：

- 在Python中没有 `===` 符号，替换为Python中的 `is`。
- 在Python中没有 `undefined` 概念，故跳过；但Python中有类似于 `null` 的概念，替换为 `None`。

那么第一张图在Python中的运行效果为：

![img_003](imgs/20251012_123455/img_003.png)

第二张图的运行效果为：

![img_004](imgs/20251012_123455/img_004.png)

看起来好像也挺乱的哈。

然而在Python中有一些概念是完全一致的，我把重复的内容去掉，然后再调整一下顺序，效果就变成了：

![img_005](imgs/20251012_123455/img_005.png)

这下就整齐多了。

研究一下和JavaScript的梗图有什么不同：

- **不存在黄色**，即不存在大于等于且小于等于（`>= && <=`）、但不等于（`!=`）的情况。
- **浅红色区域**（`==`）全部集中在中线附近，即为JavaScript的相等判断条件更宽泛，在Python中被认为是不等的对象在JavaScript中更容易被认为是相等。
- **绿色**（`>=`）仅存在于左下区、而**蓝色**（`<=`）仅存在于右上区。换句话说Python的对象更容易被调整为一个递增序列（而JavaScript目前我还没有实现这个目标）。
- **灰色区域**（无法大小比较）的范围更广，即为Python不同类型的对象更多不被允许被比较，而JavaScript则不是。

## 三、生成代码

参考代码：

```python
import cv2
import numpy as np

tests = ['None', '[]', '[-1]', '[0]', '[1]', '[[]]',
         '""', '"0"', '"1"', '"False"', '"True"',
         'float("-inf")', '-1', '0', 'False', '1', 'True', 'float("+inf")', 'float("NaN")',
         'object()']

def test(t1, t2):
    t1, t2 = eval(t1), eval(t2)
    try:
        if   t1 is t2:       return 0
        elif t1 == t2:       return 1
        elif t1 >= t2 >= t1: return 2
        elif t1 >= t2:       return 3
        elif t1 <= t2:       return 4
        else:                return 5
    except Exception:        return 5

def CreateGridImage(table, top_labels, left_labels):
    # 参数配置
    cell_size     = 24   # 格子大小
    border_width  = 4    # 边框宽度
    top_margin    = 100  # 上边缘宽度
    left_margin   = 120  # 左边缘宽度
    bottom_margin = 20   # 下边缘宽度
    right_margin  = 200  # 右边缘宽度
    font_scale    = 0.4  # 字号大小

    colors = [
        (32, 43, 144),    # 深红
        (95, 105, 235),   # 浅红
        (15, 196, 241),   # 浅黄
        (113, 204, 46),   # 浅绿
        (219, 152, 52),   # 浅蓝
        (199, 195, 189),  # 浅灰
    ]

    # 创建空白图像
    rows, cols = len(table), len(table[0])
    img_height = rows * cell_size + border_width * (rows + 1) + top_margin + bottom_margin
    img_width = cols * cell_size + border_width * (cols + 1) + left_margin + right_margin
    img = np.ones((img_height, img_width, 3), dtype=np.uint8) * 255

    # 绘制格子
    for i in range(rows):
        for j in range(cols):
            y_start = top_margin + i * cell_size + (i + 1) * border_width
            x_start = left_margin + j * cell_size + (j + 1) * border_width
            color = colors[table[i][j]]
            cv2.rectangle(img, (x_start, y_start), (x_start + cell_size, y_start + cell_size), color, -1)

    # 绘制顶部标签
    img = cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)
    for i, label in enumerate(reversed(top_labels)):
        label = label.rstrip(',')
        text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 1)[0]
        y_start = i * cell_size + (i + 1) * border_width + cell_size // 2 + right_margin + 2
        x_start = top_margin - text_size[0] - 5
        cv2.putText(img, label, (x_start, y_start), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), 1)
    img = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)

    # 绘制底部标签
    for i, label in enumerate(left_labels):
        label = label.rstrip(',')
        text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 1)[0]
        y_start = top_margin + i * cell_size + (i + 1) * border_width + cell_size // 2 + 2
        x_start = left_margin - text_size[0] - 5
        cv2.putText(img, label, (x_start, y_start), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), 1)

    # 参数配置2
    y_gap = 30
    block_width = 30
    block_height = 30
    text_offset_x = 40
    text_offset_y = 20
    spacing = 20

    labels = ['is', '==', '>= and <=', '>=', '<=', 'else']
    start_x = left_margin + cols * (cell_size + border_width) + y_gap
    start_y = top_margin + border_width

    # 绘制图例
    for i, (color, label) in enumerate(zip(colors, labels)):
        x = start_x
        y = start_y + i * (block_height + spacing)
        cv2.rectangle(img, (x, y), (x + block_width, y + block_height), color, -1)
        cv2.putText(img, label, (x + text_offset_x, y + text_offset_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)

    return img

if __name__ == '__main__':
    table = [[test(t1, t2) for t2 in tests] for t1 in tests]
    img = CreateGridImage(table, tests, tests)

    cv2.imshow('meme', img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

    cv2.imwrite('grid_image.png', img)
    print('图片已保存为 grid_image.png')
```

顺便，JavaScript的代码我也重写了一遍：

```javascript
function MakeList() {
    return [
        null,
        undefined,
        false,
        "false",
        Boolean(false),
        [],
        [[]],
        "",
        String(""),
        0,
        Number(0),
        "0",
        String("0"),
        [0],
        true,
        "true",
        Boolean(true),
        1,
        Number(1),
        "1",
        String("1"),
        [1],
        -1,
        Number(-1),
        "-1",
        String("-1"),
        [-1],
        Infinity,
        -Infinity,
        Object(),
        NaN
    ];
}

function test(t1, t2) {
    try {
        if (t1 === t2)                 return 0;
        else if (t1 == t2)             return 1;
        else if (t1 >= t2 && t2 >= t1) return 2;
        else if (t1 >= t2)             return 3;
        else if (t1 <= t2)             return 4;
        else                           return 5;
    } catch (e) {                       return 5;
    }
}

const tests1 = MakeList();
const tests2 = MakeList();
const table = [];
for (let i = 0; i < tests1.length; i++) {
    const row = [];
    for (let j = 0; j < tests2.length; j++) {
        row.push(test(tests1[i], tests2[j]));
    }
    table.push(row);
}

console.log(table);
```

输出结果后再复制到Python中生成图片，即可复刻生成原版梗图。

然而如果按照Python的思路调整顺序，也就是去除相同的元素，将数组、字符串、和数字类分别聚类放到一起，可以将 `MakeList()` 的部分修改为：

```javascript
function MakeList() {
    return [
        null,
        undefined,
        [],
        [-1],
        [0],
        [1],
        [[]],
        "",
        "-1",
        "0",
        "1",
        "false",
        "true",
        -Infinity,
        -1,
        0,
        false,
        1,
        true,
        Infinity,
        NaN,
        Object()
    ];
}
```

生成的梗图会变成：

![img_006](imgs/20251012_123455/img_006.png)

可以看出，有且仅有（标框的部分）**数字列表区**、**字符串区**、和**数字类区**的大小比较关系有一定的可解释性。。

剩余的部分。。依然是一坨。

![img_007](imgs/20251012_123455/img_007.png)

