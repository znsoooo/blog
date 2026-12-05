# 使用自定义NamedTable类实现按行列的表头值索引单元格或行列数据

> 原文链接：https://blog.csdn.net/weixin_39804265/article/details/153463904
>
> 创建时间：2025-10-26 08:29:28
>
> 修改时间：2025-10-26 08:50:37

---

最近有个人希望我帮他处理一下Excel表格，其中有很多根据表头定位行列的规则。我认为这是一个很好的需求，适合写成一个自定义类实现，方便以后有需要的时候复用。

自定义 `NamedTable` 类：

```python
class NamedTable(list):
    def __getitem__(self, key):
        if isinstance(key, str):
            return self[key, :]
        elif isinstance(key, tuple):
            row_key, col_key = key
            if isinstance(row_key, str):
                row_key = self[:, 0].index(row_key)
            if isinstance(col_key, str):
                col_key = self[0].index(col_key)
            rows_data = self[row_key]
            if isinstance(row_key, int):
                return rows_data[col_key]
            elif isinstance(row_key, slice):
                result = [row[col_key] for row in rows_data]
                return NamedTable(result) if isinstance(col_key, slice) else result
        result = super().__getitem__(key)
        return NamedTable(result) if isinstance(key, slice) else result

    def __invert__(self):
        return NamedTable([[row[c] for row in self] for c in range(len(self[0]))])

    def __repr__(self):
        return '[%s]' % ',\n '.join(map(str, self))
```

以及测试代码：

```python
data = [
    ['Name', 'Age', 'City', 'Salary'],
    ['Alice', 25, 'Beijing', 8000],
    ['Bob', 30, 'Shanghai', 10000],
    ['Charlie', 35, 'Guangzhou', 12000]
]

table = NamedTable(data)

print('\n格式化显示:')
print(table)

print('\n整行访问:')
print(table[0])      # 第1行
print(table[0:2])    # 第1到第2行
print(table['Bob'])  # 'Bob'所在行

print('\n列访问:')
print(table[:, 0])      # 第1列
print(table[:, 0:2])    # 第1到第2列
print(table[:, 'Age'])  # 'Age'所在列

print('\n单元格访问:')
print(table[0, 1])  # 第1行第2列

print('\n行列范围访问:')
print(table[0:2, 0:2])  # 第1到第2行，第1到第2列

print('\n按表头访问:')
print(table[1,       2     ])  # 第2行第3列
print(table['Alice', 'City'])  # 第2行第3列
print(table[1,       'City'])  # 第2行第3列
print(table['Alice', 2     ])  # 第2行第3列

print('\n转置表格:')
print(~table)

print('\n转置子表1:')
print(~table[:2])

print('\n转置子表2:')
print(~table[:2, :2])
```

以及我在写这段代码的时候还用了一下AI辅助，生成的代码可以运行，但是实在是太啰嗦了，最终还是自己重写了一遍。

其中代码中我并没有进行一些类型（如传参类型）或条件（如索引越界）检查，而是尽量利用Python自身的报错机制，当传入无法处理的索引规则时会自动产生报错。

我考虑了一下要不要同时实现 `__setitem__` 方法，但是我暂时没有这个需求，等以后有需求的时候再做补充吧（懒。

