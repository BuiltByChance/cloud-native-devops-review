# 用 Go 写一个会先预热再就绪的程序，认清变量、返回值和分支

[← 上一篇](bash.md)　·　[基础目录](README.md)　·　[查术语与代码符号](symbols.md)　·　[下一篇 →](numbers.md)

[先猜结果，再一步步核对](../walk.md#walk-duration)

运行中的书目服务需要一点时间准备。先让它只计算「现在能不能接新请求」，暂时不连网络。准备 [Go](https://go.dev/doc/install) 1.22 或更高版本，确认终端中 `go version` 能给出版本。在空目录保存下面的代码为 `ready.go`，运行 `go run ready.go`。

```go
package main

import (
    "fmt"
    "time"
)

func status(elapsed time.Duration, delay time.Duration) (int, string) {
    if elapsed < delay {
        return 503, "warming"
    }
    return 200, "ready"
}

func main() {
    delay, err := time.ParseDuration("2s")
    if err != nil {
        fmt.Println("bad delay")
        return
    }
    for _, text := range []string{"0s", "1s", "2s", "3s"} {
        elapsed, err := time.ParseDuration(text)
        if err != nil {
            continue
        }
        code, word := status(elapsed, delay)
        fmt.Println(text, code, word)
    }
}
```

## 从程序开始执行的那行往下读

`package main` 表示这个文件属于可执行程序的 main 包。`import` 指定要用的标准库包，fmt 负责格式化和输出，time 负责时间。函数名 status 出现在前面，但程序正常进入用户代码的入口是 `func main()`。大括号划定函数体和条件分支的范围。

`delay, err := time.ParseDuration("2s")` 从右往左理解。`time.ParseDuration` 将带单位的文字转成一段时长。它一次交回两个结果，第一个是时长，第二个说明有没有错误。`:=` 在函数内部声明变量并把结果装进去。给已经声明过的单个变量重新赋值时通常用 `=`。

`err != nil` 意思是错误值不为空。把 `"2s"` 改成 `"two"` 试一次，程序先打印 bad delay，随后 return 结束 main，下面循环不会再运行。对外部输入先处理错误，再使用结果。

## 循环一次拿到哪两个值

`[]string` 表示由不定数量字符串组成的切片，紧跟的大括号列出初始内容。`range` 每次交回一个下标和一个元素。`_` 叫空白标识符，这里表示忽略下标，只用 text。循环体再把每项转换为时长。`continue` 表示跳过本轮剩下部分，去下一轮。

第一轮 text 是 0s。转换后调用 `status(elapsed, delay)`，两个参数分别是经过多久、需要预热多久。函数声明中参数名写在类型前，`(int, string)` 说明要交回一个整数和一段文字。`elapsed < delay` 成立，所以得到 503 和 warming。回到调用处，code、word 接住两个返回值。`fmt.Println` 把多个值用空格隔开打印。

```text
0s 503 warming
1s 503 warming
2s 200 ready
3s 200 ready
```

恰好经过两秒时不满足小于号，函数走到外面的 return。把 `<` 改为 `<=` 再运行，观察哪一行翻转。这里通过一组输入时长模拟时间经过，所以程序会很快结束。

## 对照真实服务里的写法

容器专题的 server.go 使用 `time.Now().Add(delay)` 算出一个实际时刻，后来的请求用 `time.Now().Before(readyAt)` 判断现在还在不在预热中。`mux.HandleFunc("/ready", func(w http.ResponseWriter, r *http.Request) { ... })` 为路径登记处理函数，等请求到来才调用。w 用来写回响应，r 指向收到的请求，星号在类型里表示指针。`return` 在错误响应后提前结束，防止继续写出成功内容。

`go run ready.go` 适合边改边试。`go build -o ready ready.go` 编译出单独可运行的程序，-o 指定文件名。目标系统和处理器架构必须匹配，编译给 Linux 容器运行的文件不能直接当作 Windows 自带程序启动。

<details>
<summary>独立改写　要在 1.5 秒后就绪，怎样验证临界点？</summary>

将第一处解析的文字改为 `"1500ms"`，循环输入改为 `"1499ms"`、`"1.5s"`、`"1501ms"`。保留严格小于号，应依次是 503、200、200。再放入一项无法解析的值，确认循环只跳过这一项，和一开始的延迟配置错误直接退出不同。

</details>

[Go 包、变量与函数](https://go.dev/tour/basics/1)　·　[条件与循环](https://go.dev/tour/flowcontrol/1)　·　[time 包](https://pkg.go.dev/time)　·　[HTTP 服务](https://pkg.go.dev/net/http)

---

[先猜结果，再一步步核对](../walk.md#walk-duration)　·　[← 上一篇](bash.md)　·　[基础目录](README.md)　·　[查术语与代码符号](symbols.md)　·　[下一篇 →](numbers.md)
