# 增加宏定义开发兼容Windows和Linux的C语言TCP编程代码

> 原文链接：https://blog.csdn.net/weixin_39804265/article/details/160238355
>
> 创建时间：2026-05-03 20:45:41
>
> 修改时间：2026-05-04 05:52:16

---

## 1、设计思路

通过宏定义屏蔽了Windows和Linux在TCP编程上的细节不同，逻辑代码按照Windows的TCP编程即可，宏定义可以在Linux下自动翻译成可以运行的版本。

代码是C++的，但是注意到有关网络处理的代码都是C语言的，所以理论上代码也可以写成C语言版本。

测试发送了一个13字节长度的数据 “Hello world!”，在Windows10和Ubuntu22.04.5上运行测试通过。

如果发送任意长度的数据，可以自己设计握手协议。例如先传递一个4字节的int类型长度信息，然后再接收这个长度的数据。如果接收文件，可以先接收文件路径字符串，再接收文件长度、和文件具体内容。

## 2、代码示例

```cpp
// localsend.cpp

#include <iostream>
#include <vector>
#include <stdexcept>
#include <cstring>

#ifdef _WIN32
    #include <winsock2.h>
    #include <ws2tcpip.h>
    #include <windows.h>
    #pragma comment(lib, "ws2_32.lib")
#else
    #include <sys/socket.h>
    #include <arpa/inet.h>
    #include <unistd.h>
    #include <errno.h>

    #define SOCKET int
    #define INVALID_SOCKET -1
    #define SOCKET_ERROR -1
    #define closesocket close
    #define accept(sock, addr, addrlen) accept(sock, addr, (socklen_t*)(addrlen))

    #define WSAStartup(a, b) 0
    #define WSACleanup()
    #define WSAGetLastError() errno
    typedef struct { } WSADATA;
#endif

#define BUFFER_SIZE 4096
#define SERVER_PORT 9295

char TEST_TEXT[] = "Hello world!";

void send_data(SOCKET sock, const char* data, size_t length) {
    size_t total_sent = 0;
    while (total_sent < length) {
        ssize_t sent = send(sock, data + total_sent, length - total_sent, 0);
        if (sent < 0) {
            throw std::runtime_error("Failed to send data");
        }
        total_sent += static_cast<size_t>(sent);
    }
}

void recv_data(SOCKET sock, char* data, size_t length) {
    size_t total_received = 0;

    while (total_received < length) {
        ssize_t received = recv(sock, data + total_received, length - total_received, 0);
        if (received < 0) {
            throw std::runtime_error("Failed to receive data");
        }
        if (received == 0) {
            throw std::runtime_error("Connection closed by peer while receiving data");
        }
        total_received += static_cast<size_t>(received);
    }
}

void server_mode() {
    WSADATA wsa_data;
    SOCKET server_sock, client_sock;
    struct sockaddr_in server_addr, client_addr;
    int client_len = sizeof(client_addr);

    // Initialize Winsock
    if (WSAStartup(MAKEWORD(2, 2), &wsa_data) != 0) {
        std::cerr << "Failed to initialize Winsock" << std::endl;
        return;
    }

    // Create socket
    server_sock = socket(AF_INET, SOCK_STREAM, 0);
    if (server_sock == INVALID_SOCKET) {
        std::cerr << "Failed to create socket" << std::endl;
        WSACleanup();
        return;
    }

    // Set up server address
    memset(&server_addr, 0, sizeof(server_addr));
    server_addr.sin_family = AF_INET;
    server_addr.sin_addr.s_addr = INADDR_ANY;
    server_addr.sin_port = htons(SERVER_PORT);

    // Bind socket
    if (bind(server_sock, (struct sockaddr*)&server_addr, sizeof(server_addr)) == SOCKET_ERROR) {
        std::cerr << "Failed to bind socket" << std::endl;
        closesocket(server_sock);
        WSACleanup();
        return;
    }

    // Listen for connections
    if (listen(server_sock, 1) == SOCKET_ERROR) {
        std::cerr << "Failed to listen on socket" << std::endl;
        closesocket(server_sock);
        WSACleanup();
        return;
    }

    std::cout << "Server listening on port " << SERVER_PORT << std::endl;

    while (true) {
        // Accept connection
        client_sock = accept(server_sock, (struct sockaddr*)&client_addr, &client_len);
        if (client_sock == INVALID_SOCKET) {
            std::cerr << "Accept failed" << std::endl;
            continue;
        }

        std::cout << "Client connected from " << inet_ntoa(client_addr.sin_addr) << std::endl;

        // Handle client
        char buffer[1024] = { 0};
        recv_data(client_sock, buffer, sizeof(TEST_TEXT));
        std::cout << "Received text: " << buffer << std::endl;

        closesocket(client_sock);
    }

    closesocket(server_sock);
    WSACleanup();
}

void client_mode(const std::string& server_ip) {
    WSADATA wsa_data;
    SOCKET client_sock;
    struct sockaddr_in server_addr;
    int result;

    // Initialize Winsock
    if (WSAStartup(MAKEWORD(2, 2), &wsa_data) != 0) {
        std::cerr << "Failed to initialize Winsock" << std::endl;
        return;
    }

    // Create socket
    client_sock = socket(AF_INET, SOCK_STREAM, 0);
    if (client_sock == INVALID_SOCKET) {
        std::cerr << "Socket creation failed" << std::endl;
        WSACleanup();
        return;
    }

    // Set up server address structure
    memset(&server_addr, 0, sizeof(server_addr));
    server_addr.sin_family = AF_INET;
    server_addr.sin_port = htons(SERVER_PORT);

    // Convert IP address string to binary form
    // Use inet_addr instead of inet_pton for better Windows compatibility
    server_addr.sin_addr.s_addr = inet_addr(server_ip.c_str());
    if (server_addr.sin_addr.s_addr == INADDR_NONE) {
        std::cerr << "Invalid IP address: " << server_ip << std::endl;
        closesocket(client_sock);
        WSACleanup();
        return;
    }

    // Connect to server
    std::cout << "Connecting to server at " << server_ip << ":" << SERVER_PORT << std::endl;
    result = connect(client_sock, (struct sockaddr*)&server_addr, sizeof(server_addr));
    if (result == SOCKET_ERROR) {
        std::cerr << "Connection failed" << std::endl;
        closesocket(client_sock);
        WSACleanup();
        return;
    }

    std::cout << "Connected to server successfully" << std::endl;

    // Send message
    std::cout << "Sending text: " << TEST_TEXT << std::endl;
    send_data(client_sock, TEST_TEXT, sizeof(TEST_TEXT));

    closesocket(client_sock);
    WSACleanup();
}

int main(int argc, char* argv[]) {
    if (argc == 1) {
        // Server mode
        std::cout << "Starting server mode..." << std::endl;
        server_mode();
    } else if (argc == 2) {
        // Client mode
        std::string server_ip = argv[1];
        std::cout << "Starting client mode..." << std::endl;
        std::cout << "Connecting to server at " << server_ip << std::endl;
        client_mode(server_ip);
    } else {
        std::cout << "Usage:" << std::endl;
        std::cout << "  localsend.exe    - Start server mode" << std::endl;
        std::cout << "  localsend.exe IP - Send demo message to server" << std::endl;
    }

    return 0;
}
```

## 3、运行方法

软件可以运行在服务器端和客户端两种模式下，先启动服务器，再启动客户端，客户端可以向服务器发送一段文本数据，服务器接收后将接收的文本打印出来。

Windows编译：

```bash
g++ localsend.cpp -o localsend.exe -lws2_32
```

Linux编译：

```bash
g++ localsend.cpp -o localsend.exe
```

启动服务器：

```bash
localsend.exe
```

启动客户端：

```bash
localsend.exe IP
```

如果在同一台电脑上进行测试，可以将 `IP` 修改为 `127.0.0.1`，实现自己发给自己的效果。也就是：

```bash
localsend.exe 127.0.0.1
```

注意需要先启动服务器再启动客户端。

## 4、实现原理

```cpp
// 1.类型替换：Windows的SOCKET是指针/句柄类型，Linux下是int
#define SOCKET int

// 2.常量替换：Windows下的无效socket和错误返回值
#define INVALID_SOCKET -1
#define SOCKET_ERROR -1

// 3.函数替换：Windows用closesocket，Linux用close
#define closesocket close

// 4.类型转化：Windows的accept函数第3个参数类型是int*，而在Linux中这个参数是socklen_t*`（在aarch64等构架下socklen_t是unsigned int），所以需要将int*类型强行转换为socklen_t*
#define accept(sock, addr, addrlen) accept(sock, addr, (socklen_t*)(addrlen))

// 5.WSA机制替换：Linux不需要WSAStartup和WSACleanup，用宏将其“吃掉”直接返回成功判断值“0”
#define WSAStartup(a, b) 0
#define WSACleanup()

// 6.结构体替换：因为WSAStartup被吃掉了，所以需要给WSADATA一个空定义防止编译报错
typedef struct { } WSADATA;

// 7.错误码替换（本程序中未用到）：Windows用WSAGetLastError()，Linux直接用全局变量errno
#define WSAGetLastError() errno
```

## 5、应用案例

本代码应用在了一个我写的**局域网收发文件**的工具软件**localsend**中，本文将其中兼容Windows/Linux的TCP编程部分代码提炼总结了一下，分享给大家交流学习。

如果对完整项目感兴趣，欢迎Star原项目：[https://github.com/znsoooo/localsend](https://github.com/znsoooo/localsend)

