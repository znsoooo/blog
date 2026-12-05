# 使用C++配合goto语法实现类似于Python的生成器函数功能

> 原文链接：https://blog.csdn.net/weixin_39804265/article/details/147344495
>
> 创建时间：2025-04-20 11:55:18
>
> 修改时间：2025-04-20 11:55:20

---

#### 目录

- [Python的生成器](#Python_2)
- [C++的迭代器](#C_28)
- [自己实现C++迭代器](#C_71)
- - [设计思路](#_73)
- [实现函数](#_93)
- [运行过程](#_183)
- [需要注意的点](#_201)
- [用C语言实现迭代器](#C_209)

## Python的生成器

Python的生成器和一般的C语言函数的区别在于，生成器的结果是惰性计算的，计算出一个结果返回一个，而不是计算出所有的结果，然后最后返回一个列表。

如果计算速度较快，那两种方式没有什么区别。

但是有时候需求生成器无限递归、或运行一个结果速度较慢、或后续逻辑处理可能需要中途停止，那么就适合用成生成器实现功能了。

**一个简单的Python生成器：**

```python
def MyIter(n):
    for i in range(n):
        if 2 <= i <= 5:
            yield i * 10

for num in MyIter(10):
    foo(num)
```

如果想要不使用生成器实现同样的效果，可以将 `foo(num)` 函数挪到 `yield i` 的那一部分。

但是如果 `MyIter(...)` 函数很复杂、或者 `MyIter(...)` 过程曾被多次多处调用，频繁复制雷同代码就不是那么让人舒服了。

这也是Python的生成器存在的意义。

## C++的迭代器

**现代C++语言也提供了类似于Python迭代器的写法：**

```cpp
std::vector<int> nums = { 1, 2, 3, 4, 5};
for (auto num : nums) {
    std::cout << num << std::endl;
}
```

**如果是自己实现的迭代器，可以写成：**

```cpp
for (auto num : MyIter(10)) {
    std::cout << num << std::endl;
}
```

**而这种写法等价于：**

```cpp
auto nums = MyIter(10);
for (auto it = nums.begin(); it != nums.end(); ++it) {
    auto num = *it;
    std::cout << num << std::endl;
}
```

从这里可以看出，迭代器之所以可以使用，本质上是 `nums` 对象提供了 `begin()` 和 `end()` 方法，以及 `begin()` 函数的返回值 `it` 的类型支持**前置自增**运算符重载、**解引用**重载、和与 `end()` 的返回值类型的**不等于**运算符重载。

**然后 `for` 循环又可以再次等效变换为：**

```cpp
auto nums = MyIter(10);
auto it = nums.begin()
while (it != nums.end()) {
    auto num = *it;
    std::cout << num << std::endl;
    ++it;
}
```

## 自己实现C++迭代器

### 设计思路

**数据类型选择：**

要实现迭代器功能，不可避免地需要保留**当前运算数据**和**函数运行位置**的信息。因为存在数据残留，所以不可避免地需要使用面向对象的设计，使用C++的类对象可以实现类似的效果。

**类结构设计：**

网上很多实现C++迭代器的设计，会在 `MyIter` 类中再包裹一层 `Iterator` 类。这是为了使 `MyIter(...)` 的返回值 `nums`、和 `nums.begin()` 的返回值不是一个类型。

这也许是出于类型安全的考虑，但我觉得是不必要的。因为如果你很清楚你的函数用法，或只有在for语句中一种调用方式，那么就可以写得简单点。

可以设计 `MyIter` 类的成员函数均返回自己，这样 `begin()` 函数返回的 `it` 对象可以继续使用 `++`、`!=`、`*` 等成员函数，避免了在类中套娃。

**存储和还原运行状态：**

迭代器函数在返回一次数据后需要再次“返回”函数，如果正向地设计一个根据暂存状态继续计算的逻辑，代码可能变得**非常复杂**，而且和原始的迭代器代码毫无对应，破坏原有的设计思路。

所以我打算**合理使用** `goto`，配合**内部状态参数**记录和恢复函数退出时的位置。

### 实现函数

**对于目标实现的生成器函数（伪代码）：**

```cpp
void MyIter(int num) {
    for (int idx = 0; idx < num; idx++) {
        if (2 <= idx && idx <= 5) {
            // yield idx * 10;
        }
    }
}
```

**可以用C++的类对象实现：**

```cpp
class MyIter {
private:
    // 状态参数
    bool resume = false;
    bool finished = false;
    int result;  // 和迭代输出类型一致

    // 传入参数
    const int num;

    // 内部参数
    int idx;

public:
    MyIter(const int num) : num(num) { }

    MyIter& operator++() {
        if (resume) goto resume;
        for (idx = 0; idx < num; idx++) {
            if (2 <= idx && idx <= 5) {
                result = idx * 10;
                return *this;
                resume:;
            }
        }
        finished = true;
        return *this;
    }

    auto operator*() {
        return result;
    }

    bool operator!=(const MyIter& other) const {
        return !finished;
    }

    MyIter& begin() {
        ++*this;
        resume = true;
        return *this;
    }

    MyIter& end() {
        return *this;
    }
};
```

可以看到，原有的迭代器函数和 `MyIter& operator++()` 函数基本一致。

主要的变化是需要**根据函数运行状态跳转到标签**、**记录函数是否运行结束**、**存储函数输出结果**、以及将所有的局部变量**修改为类属性内的全局变量**。

而 `MyIter` 类的其他部分基本是模板，无需做太多变化。

**函数调用：**

```cpp
int main() {
    for (auto num : MyIter(10)) {
        std::cout << num << " ";
    }
}
```

**输出结果：**

```
20 30 40 50
```

结果符合预期。

### 运行过程

1、进入构造函数，记录所有的传入参数。

2、进入 `begin()` 函数，调用 `operator++()` 函数，通过 `resume` 变量记录运行状态。

2.1、进入 `operator++()` 函数，当 `resume` 参数未被设置时，函数顺序执行，到达出口前将本次运行结果记录到 `result` 参数。

3、判断中止条件 `it != nums.end()`（迭代器有可能一个结果也不输出，所以中止条件是先判断的），实际上是执行的是 `end()` 和 `operator!=(other)` 语句，返回 `finished` 参数的状态。而 `finished` 参数只有在程序末尾才被置位，所以在此之前，终止条件都会通过，迭代器循环运行。

4、进入 `operator*()` 函数，解引用得到 `result` 结果，**即为迭代器输出**。

5、再次进入 `operator++()` 函数，非第一次运行后 `resume` 参数已被置位，会通过 `goto` 语句**跳转到函数中间**。而函数中原本使用的局部变量已被设置为类属性，所以相比于上次退出时的状态**参数不会发生变化**。也就是函数函数运行位置和变量状态均被恢复，**达到类似于生成器输出的效果**。

5.2、如果程序运行到了 `operator++()` 函数末尾，将 `finished` 参数置位，标记程序运行完毕。而在随后的判断中止条件语句中不通过，结束迭代器循环。这也实现了**迭代器可以在最后一个结果输出后再次运行一段任务**，这和Python的生成器表现一致。

6、除了迭代器内部的判断终止条件停止迭代器输出，**也可以在外部调用的for循环中主动break退出**，不会造成多余的计算浪费，这也和Python生成器的表现一致。

### 需要注意的点

1、`result` 类型需要设置为和迭代器的输出类型一致，如果迭代器输出多个数值，可以用结构体，也可以用 `std::tuple` 一次记录多个数据。

2、`goto` 对应的标签必须附着一条语句，也就是 `label:` 之后不能紧跟一个 `}`。当然解决也很容易，在冒号后面加一个分号就可以。

3、如果生成器有多处 `yield` 出口，则不能通过一个 `resume` 标签记录跳转位置。但可以通过在不同的 `return` 出口前记录退出位置，然后再次进入函数时判断状态参数，跳转到对应的退出位置即可还原现场。

## 用C语言实现迭代器

众所周知，C语言只是没有类对象，但是不是不能面向对象编程。

所以，C语言也可以创建一个结构体，用于存储内部流转信息，然后通过多个小函数实现C++中需要实现的成员函数。

注意在调用函数时，需要将结构体指针传入函数，通过修改结构体的内部数据记录运行状态，实现C语言面向对象的编程方法。

**大致的形式可能是：**

```c
for (MyIter* it = MyIter_init(10); !it->finished; MyIter_next(it)) {
    int num = it->result;
    printf("Result: %d\n", num);
}
```

唯一需要注意的事情，是可能需要自己清理内存。

具体怎么实现可留给读者作为课后习题。

