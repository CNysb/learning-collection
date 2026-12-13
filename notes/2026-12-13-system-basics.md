# 系统基础笔记 · 2026-12-13

> 今天的问题从「python3 main.py 到底发生了什么」开始，一路串到进程、栈、fd、系统调用。
> 这份笔记只记「能复述出来」的骨架，细节回看聊天记录。

---

## 1. 一条链（能背下来就够）

```
shell: fork → 子进程
子进程: execve(python3, [main.py])
内核:   映射 python3 的代码/数据段，建栈，跳到入口
CPython: 初始化解释器 → open/read main.py → 编译成字节码
执行:   进入 eval 循环 → 函数调用时创建 Python 帧
print:  调 write 系统调用 → 内核 → 终端
```

> shell 拉起的是**解释器进程**；`main.py` 是解释器读进来的**数据**；
> 读完先编译成字节码；栈帧是**执行到函数调用时才创建**的。

---

## 2. 分层地图

```
你的代码
  │ 库函数
运行时 / 标准库（CPython、libc）
  │ 系统调用（read/write/socket/accept）
────────── 用户态 / 内核态 ──────────
内核（调度、内存、文件系统、网络栈）
  │ 驱动、中断
硬件（CPU、内存、磁盘、网卡）
```

**只有系统调用能跨过那条边界。**

---

## 3. 进程 vs 线程

| | 进程 | 线程 |
|---|---|---|
| 地址空间 | 独立 | 共享 |
| fd 表 | 独立 | 共享 |
| 栈 | 独立 | 每线程一份 |
| 寄存器 / PC | 独立 | 每线程一份 |
| 崩溃影响 | 只死自己 | 整个进程死 |
| 创建/切换 | 贵 | 便宜 |
| 通信 | IPC | 直接读写共享内存 |

- 进程 = 资源分配单位；线程 = CPU 调度单位。
- Linux 里都是 `task_struct`，区别在 `clone` 标志共享什么。
- Python 的 GIL：多线程不能并行跑字节码；CPU 密集用多进程。

---

## 4. 内存：栈和堆都在 RAM

```
CPU：寄存器（rsp/rbp/rip）、L1/L2/L3 缓存、MMU/TLB
RAM：栈、堆、代码段、数据段、页表
```

- **栈**：每个线程一份，函数调用压帧（返回地址、参数、局部变量），默认 8MB，溢出 → `RecursionError` / SIGSEGV；
- **堆**：`malloc` / 对象，生命周期由 GC 管，会碎片化；
- CPU 里只有**指向**栈/堆的指针和缓存副本，数据本身在内存。

---

## 5. fd、open file description、inode

```
fd 表（每个进程一份）
  [3] ──► open file description（内核对象，全系统共享）
            ├── 偏移量
            ├── 打开标志
            ├── 引用计数
            └── inode / socket
```

- `fd` 是进程内表的索引，换进程就没意义；
- `fork` 复制 fd 表，但指向**同一个** description → 共享偏移、共享引用计数；
- `close` 只是引用计数减一，最后一个引用关闭才真正断开；
- 线程共享同一张 fd 表；进程之间靠 fork / SCM_RIGHTS / pidfd_getfd 共享。

---

## 6. 三张栈

| 栈 | 谁用 | 存什么 |
|---|---|---|
| Python 帧栈（堆） | CPython | 代码对象、locals、值栈、f_back |
| C 栈（线程） | 本机函数 | 返回地址、C 局部变量 |
| 内核栈（每线程） | 内核 | 系统调用/中断现场 |

调用是**嵌套**的：Python 帧 → C 栈 → 内核栈；返回逐层弹出。

- 3.11+：Python 调 Python 不再递归 C 栈（zero-cost frame）；
- 协程能挂起，是因为**Python 帧在堆上**可以保存；
- 阻塞的 C 调用会卡住整个事件循环，因为 C 栈帧没法挂起。

---

## 7. Python 全局变量

- 存在**模块的 `__dict__`** 里（堆上），不是栈也不是数据段；
- `exec(code, module.__dict__)`，顶层赋值 = 往 dict 里塞键；
- 函数读全局用 `LOAD_GLOBAL`，写要 `global`；
- 局部变量在帧的 fast locals，`LOAD_FAST`，比全局快。

---

## 8. .pyc 与 CPython 虚拟机

- `.pyc` = magic + flags + 时间戳/哈希 + marshal 后的 code object；
- 读它的是 **CPython 用 C 实现的栈式解释器**（`_PyEval_EvalFrameDefault`），不是 C 语言本身；
- 字节码跨平台，但**跨 Python 版本不兼容**（magic 变了就重编译）；
- `.pyc` 只是缓存，删了会自动重建；3.12 没有 JIT（3.13 才有实验性）。

---

## 9. 一次 `conn.recv()` 的路径

```
Python 帧 handle()
  → CALL 字节码
  → C 函数 sock_recv()（压 C 栈）
  → recv() → syscall 指令
  → 内核态，内核栈执行 sys_recvfrom
  → 返回用户态 → 回到 eval 循环 → Python 帧继续
```

---

## 10. 还没完全弄懂的（下周补）

- [ ] 阻塞 `accept` 和事件循环的差别，再用 `select(0)` 实验对比一次 CPU
- [ ] fd 在 fork/dup 下共享偏移的实验（周六没跑）
- [ ] 虚拟内存：页表、缺页中断、mmap
- [ ] 进程调度：时间片、上下文切换

---

## 一句话总结

**进程是资源容器，线程是执行单位；栈是调用现场，堆是对象仓库；fd 是进程内的索引，内核对象才是本体；系统调用是唯一的门。**
