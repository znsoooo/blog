# C++和Python中namespace概念的设计差异

> 原文链接：http://zhuanlan.zhihu.com/p/678461137
>
> 创建时间：2024-01-18 10:37
>
> 修改时间：2024-01-22 09:46

---

今天和一个人讨论程序语言中namespace设计的概念，C语言中没有namespace，C++/Java/Python中都有namespace的概念。

Python/Java中的namespace概念设计是差不多的，C++则略有不同。

这是一段C++的代码：

```cpp
#include <stdio.h>
#include <string>
#include <iostream>

void bar(std::string text) {
    std::cout << "public: " << text << std::endl;
}

class A {
public:
    void foo(std::string text) {
        std::cout << "class: " << text << std::endl;
    }

    void test() {
        this->foo("hello1");
        A::foo("hello2");
        foo("hello3");
        bar("hello4");
    }
};

int main() {
    A a;
    a.test();
    return 0;
}
```

如果用Python来实现则是：

```python
def bar(text):
    print("public:", text)

class A:
    def foo(self, text):
        print("class:", text)

    def test(self):
        self.foo("hello1")
        bar("hello2")

if __name__ == "__main__":
    a = A()
    a.test()
```

可以看到，Python的程序可以清晰示出一个函数是否来自全局空间、或者是类方法。

但是C++则不能通过函数写法看出函数来自于哪里。而且调用类方法竟然有3种写法？？

另外容我再吐槽一句，C++的双冒号表示namespace实在是太难看了，我估计委员会将来早晚会支持Python这样点调用的方法。

