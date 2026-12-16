# OS 实验 1–2 结论 · 2026-12-16

> 结论来自另一个 session 的实验 + 这一周的追问。命令可以重跑。

---

## 实验 1：进程与线程

- **线程共享**：地址空间（代码、数据、堆、全局变量）、fd 表、当前目录、环境变量。
- **线程独有**：栈、寄存器 / 程序计数器、线程本地存储（TLS）、线程 ID、Python 帧栈。
- **fork**：只复制调用 fork 的那个线程；子进程拿到**复制的 fd 表**，但条目指向**同一个 open file description** → 父子共享偏移、共享引用计数，子进程也能用这些 fd。fork 会增加引用计数。
- **GIL**：不是“只有一个 CPU”。即使多核，同一时刻也只有一个线程执行 Python 字节码；GIL 保护解释器内部状态；C 扩展（NumPy 等）可以释放 GIL 实现并行。CPU 密集型用多进程，IO 密集型用线程或 asyncio。

命令：

```bash
ps -M <pid>                    # 看线程
ps -o pid,stat,command -p <pid>
```

---

## 实验 2：文件描述符

- **fd 是进程 fd 表里的整数索引**，0/1/2 是标准输入输出错误；open / socket / accept 返回**最小可用**的号（close 后会被复用）。
- 链：`fd 表条目 → open file description（偏移、flags、引用计数）→ inode / socket`。
- **fork** 复制 fd 表、增加引用；**dup** 增加引用；**close** 减少引用。只有最后一个引用关闭，description 才真正释放。
- 线程共享同一张 fd 表；进程之间要共享 fd，靠 fork / SCM_RIGHTS / `pidfd_getfd`。

命令：

```bash
lsof -p <pid>
python3 -c "import os; f=os.open('/etc/hosts', os.O_RDONLY); print(f); os.close(f)"
```

观察到的现象：打开文件返回 fd=3，关闭再打开仍是 3；socket 也是 fd。

---

## 还没补的

- [ ] 实验 3：Docker 里用 strace 跟一次 open/read/close
- [ ] 实验 4：vmmap / RSS / mmap
