# OS 实验 3–4 结论 · 2026-12-17

> 环境：Docker 容器 `syslab`（ubuntu:24.04 + strace + python3），macOS 上做 vmmap 实验。

---

## 实验 3：strace 看一次文件读取

命令：

```bash
docker exec syslab bash -c 'strace -o /tmp/trace.txt -f -e trace=openat,read,close \
  python3 -c "open(\"/etc/hostname\").read()"'
wc -l /tmp/trace.txt
grep -n hostname /tmp/trace.txt
```

结果：

```
61:openat(AT_FDCWD, "/etc/hostname", O_RDONLY|O_CLOEXEC) = 3
```

结论：

- `openat` 返回 fd 3（此刻 3 是最小可用号；Python 启动时打开的库都已 close）；
- 一次读取 = **3 个系统调用**：openat → read → close；
- 读 13 字节文件，但整个进程执行了上百个 syscall，绝大多数来自 Python 启动；
- `strace -c` 统计：rt_sigaction 66、newfstatat 55、openat 28、mmap 23……**代码里那行 open 只占 3 个**；
- syscall 指令：x86-64 `syscall`，ARM64 `svc`；
- `-f` 跟线程/子进程，`-e trace=` 过滤，`-o` 写文件，`-c` 出汇总。

延伸：strace 每行看到的是“用户态 → 内核态”的一次跨越；返回 `-1 ENOENT` 是失败，如启动时找 locale 文件。

---

## 实验 4：vmmap 看虚拟内存与 RSS

脚本：

```python
# mem_demo.py：mmap 500MB，不触碰
import mmap, time
m = mmap.mmap(-1, 1024 * 1024 * 500)
print("mmap done", flush=True)
time.sleep(30)
```

```python
# mem_touch.py：写 1MB
import mmap, time
m = mmap.mmap(-1, 1024 * 1024 * 500)
m[0:1024 * 1024] = b"x" * (1024 * 1024)
print("touched 1MB", flush=True)
time.sleep(30)
```

实测（`ps -o pid,rss,vsz -p $PID`）：

| 状态 | RSS (KB) | VSZ (KB) |
|---|---|---|
| 只有 Python | 14720 | 435266768 |
| mmap 500MB | 14816 | 435779344 |
| 再写 1MB | 16912 | 435778976 |

结论：

- mmap 后 VSZ 涨约 **512,576 KB ≈ 500MB**，RSS 几乎不变（+96KB 是页表等元数据）；
- 写 1MB 后 RSS 涨约 **1.9MB**：1MB 是临时 `bytes` 对象（`b"x" * 1MB`），1MB 是 mmap 的物理页；
- VSZ 在两个 mmap 版本之间基本不变，差异是运行噪声；
- macOS 页大小 16KB（Apple Silicon），小幅变化常是 16KB 的倍数；
- `vmmap` 中能看到该区域：`VM_ALLOCATE (reserved) … [500.0M 0K 0K 0K] … reserved VM address space (unallocated)`；
- **VSZ 绝对值不可跨进程比较**（含大量共享库/共享缓存，基数可能几百 GB），只比同一进程的增量有意义。

vmmap 关键列：`VIRTUAL SIZE`（VSZ 分项）、`RESIDENT SIZE`（RSS 分项）、`DIRTY`（脏页）、`SWAPPED`（换出）。区域类型：`__TEXT`、`__DATA`、`__LINKEDIT`、`MALLOC_*`、`Stack`、`STACK GUARD`、`VM_ALLOCATE`。

---

## 实验 5：kill -TERM 与进程树

```bash
sh -c 'sleep 300 & sleep 300 & wait' &
PARENT=$!
pgrep -P $PARENT          # 看子进程
kill -TERM $PARENT        # 只杀父
pgrep -fl 'sleep 300'     # 子进程还在
```

- **SIGTERM 不会传播给子进程**；父进程死了，子进程成为孤儿（被 launchd 接管），继续运行；
- 清理整棵树要按**进程组**杀：

```bash
PGID=$(ps -o pgid= -p $PARENT | tr -d ' ')
kill -TERM -$PGID          # 负号 = 发给整个进程组
```

- Python 里用 `subprocess.Popen(..., start_new_session=True)` 开新会话/进程组，再 `os.killpg(os.getpgid(p.pid), signal.SIGTERM)`；
- 不加 `start_new_session` 时，子进程和父 shell 同组，`killpg` 会把 shell 一起杀掉；
- 这直接决定工具执行器的超时处理：**超时要杀进程组，不然会留下孤儿进程**。

---

## 还没做

- [x] `kill -TERM` 后确认进程树清理干净
- [ ] 笔记：《一次 HTTP 请求用到了哪些系统调用》
