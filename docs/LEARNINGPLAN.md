# Agent 开发 + 系统功底 · 20 周学习路线

> 创建：2026-12-09 ｜ 更新：2026-12-10（增加领域层 + GX 工作线）
> 周期：20 周（含 1 周机动缓冲）｜ 投入：约 19–20 小时/周
> 主线：Agent 工程化 ｜ 副线：操作系统、网络通信 ｜ 领域层：数据结构、磁盘、并发控制、共识 ｜ 工作线：GX 源码与设计模式
>
> 一句话目标：**20 周后，能独立设计、评估、上线一个 Agent 服务，并能用系统知识解释它为什么快 / 慢 / 挂。**

---

## 0. 怎么用这份文档

- **固定档期**：工作日 20:00–22:00；周六 09:30–12:30、15:00–17:00；周日 09:30–12:30 + 20:00–21:00 复盘。
- **每晚 2 小时模板**：前 10 分钟看今晚目标 → 中间 90 分钟单任务专注 → 最后 20 分钟跑测试 / 提交 / 写 3 行日志。
- **每周一 5 分钟**：看本周阶段 → 勾掉已完成的 → 定 3 个小目标。
- **每 3 周**：做一次阶段验收；没过就用缓冲周补，不硬跳。
- **卡住 2 小时**：先记下来，第二天再查；别在环境和版本上死磕。
- **原则**：70% 动手 / 30% 读书；每个知识点都挂到主线上。

### 今晚就能开始（周三，45 分钟）

1. `mkdir -p ~/Learning/AgentDev/code && cd ~/Learning/AgentDev/code`
2. `uv init --python 3.12 agent-lab && cd agent-lab && uv add fastapi uvicorn pytest httpx`
3. 写一个 `/health` 接口，`uv run uvicorn main:app --reload` 跑通，`curl localhost:8000/health` 返回 `{"ok": true}`
4. 在文末【进度日志】记第一行，然后收工。

---

## 1. 能力模型

| 层 | 要会什么 | 现状 |
|---|---|---|
| 应用层 | 工具设计、上下文管理、记忆 / RAG、多 Agent 编排 | 中上 |
| 系统层 | 进程 / 内存 / IO / 网络、沙箱、流式、排障 | 偏弱（本次重点） |
| 工程层 | eval、可观测、成本 / 延迟、部署、安全 | 弱（拉开差距的地方） |

> 会调框架 ≠ Agent 开发。真正区分人的是：工具怎么设计、上下文怎么压、效果怎么量化、挂了怎么查。

---

## 2. 20 周总览

| 阶段 | 周 | 主线（Agent） | OS 副线 | 网络副线 | 验收物 |
|---|---|---|---|---|---|
| P0 地基 | 1–2 | RAG demo 重构成 FastAPI + SSE + pytest | 实验 1–2：进程 / 线程、文件描述符 | HTTP 报文、curl -v、socket 手写 HTTP server | 可测试的流式服务 |
| P1 内核 | 3–5 | 无框架手写 mini agent runtime | 实验 3–4：系统调用、虚拟内存；杀进程树 | SSE 细节、断线重连 | 能跑 3 个真实工具的 CLI agent |
| P2 工具与协议 | 6–8 | MCP server / client、权限、沙箱、JSON-RPC | namespace / cgroup / seccomp（Docker 内） | TCP 握手 / 粘包、TLS、代理 | 2 个 MCP server + 带审批的 host |
| P3 记忆与检索 | 9–11 | 混合检索 + rerank + 检索评估 | 内存 API、fsync、mmap | DNS、TLS 1.3、HTTP/2、QUIC | 招投标 RAG 升级 + eval 报告 |
| P4 编排 | 12–14 | LangGraph 状态机、checkpoint、HITL、子 agent | 并发：线程 / 锁 / 条件变量 | gRPC、消息队列、背压、幂等 | 多 Agent 工作流（含审批） |
| P5 评估与上线 | 15–17 | eval harness、trace、成本 / 延迟、安全 | 容器排障：lsof / sample / top | tcpdump / Wireshark、代理排障 | 端到端服务 + 评估报告 |
| P6 收尾 | 18–19 | 开源 / 深度文章 / 复盘 | 查漏补缺 | 查漏补缺 | 一篇公开复盘 |
| 缓冲 | 20 | 补进度 / 补验收 | — | — | 只用来还债，不用来开新坑 |

> 领域层（数据结构、磁盘、并发控制、分布式共识）不占阶段主线，每周日 1 小时，见 4.6。

---

## 3. 每周档期（约 20h，可容忍丢 1 个块）

| 时段 | 内容 | 时长 |
|---|---|---|
| 周一 20:00–22:00 | 主线：实现新功能 | 2h |
| 周二 20:00–22:00 | 主线：测试 / 重构 / 联调 | 2h |
| 周三 20:00–22:00 | OS：15 min 概念 + 105 min 动手实验 | 2h |
| 周四 20:00–22:00 | 主线：集成、踩坑修复 | 2h |
| 周五 20:00–22:00 | 网络：30 min 读 + 90 min 抓包 / demo | 2h |
| 周六 09:30–12:30 | 深工作 A：本周最难的一件事（调试 / lab） | 3h |
| 周六 15:00–17:00 | 实验：OS lab 或网络实验，补本周欠账 | 2h |
| 周日 09:30–12:30 | 整合 + 文档 + eval | 3h |
| 周日 14:00–15:00 | 领域层：数据结构 / 磁盘 / 并发 / 共识（见 4.6） | 1h |
| 周日 20:00–21:00 | 周复盘 + 日志 + 下周计划 | 1h |

合计约 20h。周末若被生活占掉一天，用缓冲周补，不删任务。

> **平台提醒**：你在 macOS。`strace`、`unshare`、`systemd-run`、`ss`、`/proc`、`nsenter` 都是 Linux 命令；本机用 `sample`、`lsof`、`vmmap`、`fs_usage` 代替，Linux 专属实验统一在 Docker 里做（`docker run --rm -it ubuntu:24.04 bash`）。

### 周末怎么用

- **上午做最难的**：调试、OS lab、要连续思考的设计题；下午做整合、写作、文档。
- **周末不补工作日的"没做完"**：那属于欠账，记账到缓冲周；周末只做深工作块。
- **周六下午二选一**：OS 或网络，按本周哪个更欠账来定。
- **周日 12:30 之后不写代码**：只做复盘、领域阅读和下周计划。

### 每晚 2 小时的纪律

- 一次只开一个任务，关掉 IM 和无关浏览器标签。
- 2 小时做不完的，说明任务切得太大，第二天第一件事是拆小。
- 结束前必须留下可运行的状态（能跑、能提交），哪怕功能只做了一半。

---

## 4. 阶段任务清单

### P0 地基（W1–2）

- [x] 建 `code/agent-lab`，uv + pytest + ruff 跑通
- [x] 把 `~/Projects/gx_learning` 或 RAG demo 拆成 FastAPI：`/ask`（JSON）+ `/stream`（SSE）
- [x] `curl -N` 验证逐 token 输出
- [x] 3 个 pytest：正常问答、超时、非法输入
- [x] OS：完成「4.5」实验 1（进程 / 线程）和实验 2（文件描述符），各写 3 行结论
- [x] 网络：用 socket 手写返回 "hello" 的 HTTP server，curl 访问
- [x] 修复分片请求重复响应（把 send 移出 recv 循环）
- [ ] 笔记：《一次 HTTP 请求用到了哪些系统调用》（300 字，实验 3 之后写）

#### P0 补强：四个库（W2–5，顺延一周）

> P0 的 SSE 服务是骨架，这部分是让它“能用”的肌肉。每天 30 分钟，插在主线时段的前半段。
> 12-13 周末访友，整体顺延一周，不压缩。

| 周 | 主题 | 每日 30 分钟 | 验收 |
|---|---|---|---|
| W2 | pydantic | Day1 `BaseModel` + `Field`；Day2 `field_validator`；Day3 `model_dump` / `model_validate` / `response_model`；Day4 `pydantic-settings`；Day5 5 条校验测试 | `/ask` 有请求/响应模型，空白输入 422 |
| W3 | async 基础 | `gather`、`wait_for` / `asyncio.timeout`、取消、`to_thread` | `/stream` 有 10s 首 token 超时 |
| W4 | async 实战 | 心跳、断连清理、并发调工具 | 客户端断开后资源释放 |
| W5 | Protocol | 定义 `LLMClient`，写 `FakeLLM` | 测试用 `FakeLLM`，不 mock HTTP |

- [x] W2 pydantic：`/ask` 请求/响应模型 + `min_length` + 空白校验
- [x] W3 async：`asyncio.wait_for` 首 token 超时（504 在流开始前返回）
- [x] W4 async：心跳 + `request.is_disconnected()` + `finally: aclose()`
- [x] W5 Protocol：`LLMClient` 协议 + `FakeLLM` 测试替身

### P1 内核（W3–5）

- [x] Tool 抽象：name / description / JSON Schema / execute / timeout / permission
- [x] Agent loop：LLM → tool_call → 执行 → 回填 → 直到 final 或步数上限
- [ ] 流式输出 + Ctrl-C 可中断 + 预算（token / 时间）
- [x] 2 个工具：读文件（白名单）、执行 shell（超时 + 杀进程树）
- [x] OS：实验 3（Docker + strace）、实验 4（vmmap / RSS），结论见 `notes/2026-12-17-os-experiments-3-4.md`
- [x] OS：`kill -TERM` 后确认进程树清理干净
- [x] 网络：SSE 断线重连（`Last-Event-ID`）
- [ ] 对比：同任务用 LangGraph 重写，写《框架替我做了什么》

### P2 工具与协议（W6–8）

- [ ] 读 MCP spec：stdio / streamable HTTP 两种 transport
- [ ] MCP server：filesystem（只读白名单）+ sqlite（只读）
- [ ] MCP host：连两个 server，合并工具列表，权限确认
- [ ] 沙箱：subprocess + rlimit + 容器跑一次
- [ ] OS：在 Docker 里做 `unshare`、cgroup 内存限制实验
- [ ] 网络：`tcpdump -i lo port 8080 -A` 抓 JSON-RPC，解释粘包
- [ ] 输出：MCP 工具带 +《stdio 与 HTTP transport 的取舍》

### P3 记忆与检索（W9–11）

- [ ] 混合检索：BM25 + 向量，RRF 融合
- [ ] rerank：bge-reranker 或 LLM 打分
- [ ] 20 条 golden Q/A，算 recall@5 / MRR
- [ ] 上下文压缩：摘要 + 引用，控 token
- [ ] OS：mmap 读大文件 vs read；fsync 的影响
- [ ] 网络：`openssl s_client -connect` 看 TLS；`curl --http2 -v` 看多路复用
- [ ] 输出：RAG eval 报告（改进前后对比）

### P4 编排（W12–14）

- [ ] LangGraph：StateGraph + checkpointer（sqlite / postgres）
- [ ] HITL：中断 → 审批 → 恢复
- [ ] Supervisor + 2 个子 agent（检索 / 校验）
- [ ] 失败处理：重试、降级、超时、幂等
- [ ] OS：写竞态 demo，用锁修复；`py-spy` 看热点
- [ ] 网络：gRPC + deadline，解释背压
- [ ] 输出：多 Agent 工作流（含审批）

### P5 评估与上线（W15–17）

- [ ] eval harness：20–50 条 case，自动跑，出报告（pass@1、延迟、成本）
- [ ] trace：OpenTelemetry 或 Langfuse，能看到每次工具调用
- [ ] 安全：prompt injection 用例、工具投毒、最小权限
- [ ] 部署：Dockerfile + compose、健康检查、限流
- [ ] 排障手册：`lsof -i`、`sample`、`tcpdump`、`top`
- [ ] 输出：可上线服务 + 一页运维手册

### P6 收尾（W18–19）

- [ ] 选一个：给 MCP / GX / LangGraph 提 PR，或写深度文章
- [ ] 复盘：做成了什么、没做成什么、下一步
- [ ] 更新简历项目描述（STAR）
- [ ] 20 周结束后：按第 13 节开始 Go（4 周）/ Rust（6 周）

---

## 4.5 OS 零基础入门（前 4 次 OS 时段）

没上过 OS 课没关系。这一节只要求你建立 4 个直觉，不要求读完教材。

| 实验 | 主题 | 动手 | 要能回答的问题 |
|---|---|---|---|
| 1 | 进程与线程 | `ps -M <pid>`、`sample`、Python `threading` vs `multiprocessing` 做同一个 CPU 活 | 为什么 uvicorn 有 2 个线程？线程共享什么、不共享什么？GIL 让什么变慢？ |
| 2 | 文件描述符 | `lsof -p <pid>`、`2>&1`、`python -c "import os; print(os.pipe())"` | socket 在 fd 表里长什么样？为什么忘了 close 会泄漏？管道和文件是同一类东西吗？ |
| 3 | 系统调用 | Docker 里 `strace -f -e trace=openat,read,write python3 -c "open('/etc/hostname').read()"` | 用户态到内核态的边界在哪？一次 read 背后发生了什么？ |
| 4 | 虚拟内存 | `ps -o rss,vsz -p <pid>`、`vmmap <pid>`、Python 里分配 1GB 后看 RSS | 为什么 RSS 不等于申请量？栈、堆、代码段各在哪？ |

每个实验 1.5–2 小时，正好用周三 + 周六下午。**做完实验再回去读对应章节**，一次 5–10 页，带着问题读。

**读的顺序**（只读这些，不要全书通读）：

1. 实验 1 后：OSTEP 第 4–6 章（进程、进程 API、受限直接执行）
2. 实验 4 后：OSTEP 第 13–16、18 章（地址空间、内存 API、地址转换、分段、分页）
3. P4 并发出 bug 时：OSTEP 第 26–30 章（线程、锁、条件变量）

**明确不做的**：CSAPP 第 8–12 章、xv6 / MIT 6.1810、内核源码。这些是「以后想深入再看」，不进 20 周主线。

---

## 4.6 领域层补充（每周日 14:00–15:00，约 20 小时）

目标不是精通，是**能用「迁移四问」读懂 InnoDB / Kafka / Redis / Raft 的文档和调优参数**。

| 周 | 主题 | 要搞懂什么 | 绑定的工具 |
|---|---|---|---|
| W1–4 | 数据结构 | B+ 树 vs LSM：读放大 / 写放大；哈希表扩容；堆；布隆过滤器；跳表 | InnoDB 索引、Kafka 日志、Redis zset |
| W5–8 | 磁盘与存储 | 扇区 / 块 / 页、SSD vs HDD、IOPS、顺序 vs 随机、页缓存、WAL、fsync | InnoDB doublewrite、Kafka 顺序写 |
| W9–13 | 并发控制 | 锁、2PL、MVCC、隔离级别、幻读、OCC、死锁检测 | InnoDB MVCC、Postgres 隔离级别 |
| W14–18 | 分布式共识 | 复制、quorum、Raft 选举与日志复制、CAP、线性一致性 | etcd、Kafka ISR、Redis 主从 |
| W19–20 | 综合 | 给 4 个工具各写一张「底层映射卡」 | 自选 |

每周 1 小时：40 分钟读 + 20 分钟写映射卡（四问五行）。**不写代码、不做实验**，避免挤占主线。

**四问模板**：

1. 它跑在哪一层？
2. 状态放在哪：内存 / 页缓存 / 磁盘 / 远端？
3. 一次操作的成本由什么决定？
4. 一致性 / 持久化边界在哪？

**读的顺序**：先读 DDIA 对应章节建立全局，再读工具文档里的调优页，最后写卡。读不懂的地方记下来，等 OS / 网络主线走到时再回来补。

---

## 5. 主线项目（选 2 个做深）

1. **Mini Agent Runtime**（最重要，W3–5）：工具注册、ReAct 循环、流式、超时 / 重试 / 预算。不许用框架。
2. **数据质量 Agent**（差异化，W9–11）：读表 → 生成 ExpectationSuite → 跑 GX 校验 → 解释失败 → 给修复建议。
3. **MCP 工具带 + 沙箱 Host**（W6–8）：文件系统 / 只读 SQL / HTTP fetch + 权限确认 + 审计日志。
4. **招投标 RAG 升级**：混合检索 + rerank + golden cases 回归。

---

## 6. OS 清单

**入门必做（P0–P1）**

- [ ] 实验 1：进程与线程（见 4.5）
- [ ] 实验 2：文件描述符（见 4.5）
- [ ] 实验 3：系统调用（Docker + strace）
- [ ] 实验 4：虚拟内存（vmmap / RSS）
- [ ] OSTEP 第 4–6 章

**进阶（P2–P4，按需）**

- [ ] OSTEP 第 13–16、18 章（地址空间 / 分页）
- [ ] OSTEP 第 26–30 章（并发 / 锁 / 条件变量）
- [ ] namespace / cgroup：`docker inspect` + `unshare`（Docker 内）
- [ ] 写一个资源受限的工具执行器（rlimit + 超时 + 杀进程树）

**选做 / 以后（不进 20 周主线）**

- [ ] CSAPP 第 8–12 章（当字典查，不线性读）
- [ ] MIT 6.1810 的 lab（syscall / traps）
- [ ] 读一遍 Linux `epoll` 或 macOS `kqueue` 的 man page

---

## 7. 网络清单

- [ ] Beej：socket API + TCP echo
- [ ] Beej：手写 HTTP server
- [ ] Kurose：应用层
- [ ] Kurose：传输层（握手 / 拥塞 / 粘包）
- [ ] HPBN：HTTP/2、TLS、SSE / WebSocket
- [ ] 实战：`curl -v`、`--http2`、`openssl s_client`
- [ ] 实战：`tcpdump` 抓一次 SSE；`mitmproxy` 看代理
- [ ] 搞懂 `NO_PROXY` / `ALL_PROXY` 在你机器上的实际链路

---

## 8. 阶段验收

- 能说清 SSE vs WebSocket 的取舍，并各写一个可断线重连的 demo
- 能用 eval set 证明「改动前 → 改动后」的提升
- 能在 5 分钟内定位「agent 卡住」（sample / lsof / 抓包三选一）
- 工具失败能降级、可重试、可审计
- 能画出你的 agent 服务从请求 → 模型 → 工具的完整时序图

---

## 9. 资源

**OS / 系统**

- OSTEP（ostep.org，有中译《操作系统导论》）—— 只读 4.5 指定的章节
- 《小林 coding · 图解系统》（先建立名词，再动手）
- B 站：哈工大李治军《操作系统》选看进程 / 内存 / 文件三块（不要全看）
- CSAPP —— 当字典，20 周内不线性读

**领域层**

- DDIA《数据密集型应用系统设计》：第 3 章（存储引擎）、5（复制）、7（事务）、9（一致性与共识）
- 《数据库系统概念》：并发控制章节（2PL / MVCC / 隔离级别）
- Raft 论文 + 可视化（raft.github.io）
- CMU 15-445 选看：B+ 树、LSM、并发控制（不要全看）

**网络**

- Beej's Guide to Network Programming（beej.us/guide/bgnet）
- Kurose《计算机网络：自顶向下方法》
- High Performance Browser Networking（hpbn.co）
- 《小林 coding · 图解网络》

**Agent**

- Anthropic《Building Effective Agents》
- OpenAI《A Practical Guide to Building Agents》
- HumanLayer《12-Factor Agents》
- MCP 官方 spec（modelcontextprotocol.io）
- LangGraph 文档
- Chip Huyen《AI Engineering》

**工具**

- uv / pytest / ruff / mypy
- FastAPI + SSE
- OpenTelemetry / Langfuse
- tcpdump / Wireshark / mitmproxy

---

## 10. 避坑

- 不要从头读 OS 教材，也不要在 P0 碰 CSAPP / xv6；先做 4.5 的四个实验，再带着问题查章节。
- 不要一上来学 K8s；先能手写沙箱。
- 不要堆框架；LangGraph / LlamaIndex / AutoGen 选一个吃透。
- 不要只做 demo；每个项目要有 eval、README、失败案例。
- 不要和算法岗拼模型；拼「把 Agent 落到数据系统里」。

---

## 11. 机动与恢复

- **每周日晚复盘时决定是否动用缓冲周**，不要周中临时改计划。
- **连续两周没完成周目标** → 顺延一周，只减任务不删任务。
- **阶段验收不过** → 最多补 1 周，然后带着技术债进入下一阶段，并在日志里记下这笔债。
- **周末被占** → 优先保周六上午的深工作块，其余可弃。

---

## 12. 进度日志

| 日期 | 阶段 | 今天做了什么 | 卡点 / 收获 | 明天第一步 |
|---|---|---|---|---|
| 2026-12-09 | P0 | 建 agent-lab（uv + 3.12 + 包结构），/health 通过 pytest；启动 uvicorn 后用 lsof / ps / sample 观察，sample.txt 显示主线程 822/826 样本在 kevent、线程池在 cvwait | 卡点：`[dependencies-groups]` 拼写应为 `[dependency-groups]`（否则 `uv sync --group dev` 报错）；httpx2 是 starlette TestClient 的官方要求，保留并应放进 dev 组；收获：能读懂 sample 调用树 | 写 /stream SSE 雏形 |
| 2026-12-10 | P0 | /ask + /stream SSE 雏形；修掉 data 尾随空格（实测拼接为 "This is a streamed response."）；curl -N 实测 0 / 0.19 / 0.40 / 0.60 / 0.80s 逐帧到达；ruff 修了 import 排序；补 2 条 422 测试，5 passed | 收获：SSE 帧格式、chunked 传输、async 生成器不占线程；测试要断言最终结果而不是中间形态 | 接 Ollama 真流式 |
| 2026-12-11 | P0 | 用 socket 手写 HTTP server（curl 200 / Content-Length 13）；分片请求实测收到 2 个 200，定位到 send 在 recv 循环内；sample 显示空闲时 861/861 在 `__accept`，第二个连接会被阻塞 | 收获：HTTP 报文与边界、阻塞 accept vs 事件循环；补学了 HTTP/1.1→2→3 演进、TLS、RTT；send 位置已修，分片请求复测 1 个响应；待办：改 `__init__` 入口 | pydantic W2 Day1 |
| 2026-12-13 | 复盘 | 周末访友，未完成项顺延到 W2：pydantic、OS 实验 1–2 笔记、超时测试、12-12 日志 | 决策：整体顺延一周，不压缩；本周完成网络线（socket server + selector echo） | 周一 pydantic Day1 |
| 2026-12-14 | P0 | pydantic Day1–2：`Field` + `field_validator`（空白 422、strip）；`/ask` 接 Ollama（`think:false`，0.33s）；`/stream` 接真流式（NDJSON→SSE + JSON 编码），首 token 0.17s、63 帧约 3.6s；首 token 超时 10s → 504（在返回流之前），`/ask` 超时；`response_model` + models 拆分；断连清理（`is_disconnected` + `finally: aclose`）；心跳（生产者任务 + 队列，超时 yield ping）；13 passed，ruff 干净 | 收获：`from ... import` 绑定，patch 要打在使用处；Ollama 原生端点支持 `think:false`、OpenAI 兼容端点忽略；SSE 的 data 必须单行，换行要 JSON 转义；`StreamingResponse` 一开始发 header 状态码就固定，超时要先 `__anext__` + `aclose`；`aclose` 是 `AsyncGenerator` 的能力，不是 `AsyncIterator`；心跳不能用 `wait_for(__anext__)`，会取消生成器 | 明天：pydantic Day4 `pydantic-settings` |
| 2026-12-15 | 专题 | asyncio 专题：coroutine/task/future 模型；四组实验（await vs time.sleep、取消/异常/TaskGroup、Event/Lock/Semaphore/Queue、async generator 生命周期）；笔记写到 `notes/2026-12-15-asyncio.md` | 收获：`wait_for` 超时=取消；`gather` 失败不连坐、`TaskGroup` 连坐；`Queue.put` 等的是空位不是 IO；取消 `__anext__` 会关闭生成器 | 明天：pydantic Day4 settings + 502 映射 |
| 2026-12-16 | P0 | pydantic Day4：`pydantic-settings`（`.env`、`env_prefix`），代码改为运行时读 settings；502：httpx → `LLMUpstreamError` → exception handler；OS 实验 1–2 结论写入 `notes/2026-12-16-os-experiments.md`；Day5 模型测试 8 条；W5 Protocol：`LLMClient` + `OllamaClient` + `FakeLLM` + `Depends` 注入（`Annotated`），测试不再 monkeypatch 模块函数；23 passed | 收获：import 时取值会冻结配置，应每次读 settings；流已开始就无法改 502（要发 SSE error 事件）；线程共享 fd 表、fork 共享 open file description；`Depends` 放 `Annotated` 里，不要和默认值同时写；协议里的 `stream_complete` 是普通 def 返回 `AsyncGenerator` | 明天：OS 实验 3–4 / 开始 P1 |
| 2026-12-17 | P1 | Docker `syslab` + strace 实验 3：openat→read→close 共 3 个 syscall，fd=3，Python 启动占绝大多数 syscall；vmmap 实验 4：mmap 500MB 使 VSZ +512,576KB、RSS 不变，写 1MB 后 RSS +1.9MB；kill -TERM：只杀父进程则子进程存活（孤儿），要 `kill -$PGID`；Python 用 `start_new_session=True` + `killpg`；结论写入 `notes/2026-12-17-os-experiments-3-4.md` | 收获：VSZ 绝对值不可跨进程比较，只看增量；只有被 touch 的页才进 RSS；页大小 16KB；strace `-c` 看总量而非单行；信号不会自动传给子进程 | 明天：开始 P1 mini agent runtime |
| 2026-12-19 | P1 | SSE 断线重连：帧加 `id` / `event`，按 `stream_id` 缓存事件（`CacheModel`），按 `Last-Event-ID` 重放；修复：帧行首空格、header vs query、event id 用序号、None 入缓存、重连时不再创建 LLM 生成器；24 passed | 收获：SSE 事件 id 从 1 递增；`Last-Event-ID` 走 header；缓存要带序号才能重放；重放路径不应触发模型调用；重构：统一带 id 帧，`stream_id` 判断收进 `make_event` 一处；P1：Tool 抽象（name/description/JSON Schema/timeout/permission）+ AddTool + run_agent（`chat_with_tools`，tool_calls 回填）；review 修复：`tool_calls or []`、httpx→`LLMUpstreamError`、可注入 `ChatClient`、`execute_tool` 统一校验/权限/超时；6 个 agent 测试，30 passed；两个真实工具：`read_file`（resolve + `is_relative_to` 白名单）、`shell`（`start_new_session` + 取消时 `killpg` + `wait`），7 个工具测试（含超时后进程组清理验证），37 passed | 周日复盘 + 准备周一 P1（流式/预算） |

### 每周复盘（复制到日志上方）

1. 本周产出是什么？能演示吗？
2. 最大的卡点是什么？根因是知识、工具还是时间？
3. 下周只改一件事，改什么？

---

## 13. 20 周之后：语言扩展（选做）

前提：20 周主线结束，Agent 服务能上线，OS / 网络四问能自答。此时学新语言成本最低——语法和生态是新的，底层模型你已经有了。

### Go（4 周，6–8h/周）

| 周 | 内容 | 产出 |
|---|---|---|
| 1 | 语法、`go mod`、`net/http` | 一个 JSON API |
| 2 | goroutine、channel、context、`select` | 并发抓取 + 限流的 demo |
| 3 | 用 Go 重写一个 MCP server（stdio 或 HTTP） | 可跑的 server |
| 4 | 读 etcd 或 NATS 的一个模块 | 一篇源码笔记 |

**为什么先 Go**：语法少、正反馈快；GMP 调度器能把“线程 / 协程 / 事件循环”的区别钉死。

### Rust（6 周，6–8h/周）

| 周 | 内容 | 产出 |
|---|---|---|
| 1–2 | 所有权、借用、生命周期、错误处理 | rustlings 前 60 题 |
| 3 | trait、泛型、迭代器 | 一个小型库 |
| 4 | `tokio` 异步 + `axum` / `reqwest` | 一个 SSE 客户端或服务 |
| 5 | CLI：token 统计 / 日志解析 | 可发布的小工具 |
| 6 | 读 `ripgrep` 或 `tokio` 的一个模块 | 一篇源码笔记 |

**为什么后 Rust**：所有权是硬门槛，等系统直觉更稳再上；学完你会真正理解“内存安全”在解决什么问题。

### 验收

- 两门语言各交一个能跑的项目 + 一篇源码笔记；
- 用四问写出它们的运行时映射：goroutine 在哪一层、Rust async 的状态机在哪、谁管理内存。

不追“学完”，只追“能用四问解释”。

---

## 14. 工作线：GX 源码与设计模式（4 周，约 12h）

> 借上班读 GX 源码的机会，把设计模式学成「能识别、能判断、能复现」，而不是背 23 个名字。
> 方法：**问题 → 模式 → GX 实现 → 30 行复现 → 判断是否过度设计**。

### 模式地图

| 模式 | GX 里的位置 | 看什么 |
|---|---|---|
| Facade / Service Locator | `data_context/data_context/abstract_data_context.py` | `context.suites` / `context.data_sources` 如何委托给 store 和 factory |
| Template Method | `expectations/expectation.py:609` 的 `_validate` | 基类定流程，子类只填校验 |
| Strategy + Generics | `execution_engine/execution_engine.py:125` + Pandas / SQL / Spark 实现 | 同一接口，不同后端 |
| Registry + Metaclass | `metrics/metric.py:50`、`expectation.py:356`、`actions.py:176` | 类定义即注册 |
| Factory | `core/factory/factory.py:7` + 三个子类 | 泛型工厂 `Factory[T]` |
| Command | `checkpoint/actions.py` | 动作对象化，可配置、可插拔 |
| Builder / Fluent | `datasource/fluent/sources.py:214` 的 `_register_crud_method` | 动态生成 `add_*` 方法 |
| Adapter / Shim | `compatibility/*.py` | 可选依赖隔离 |
| Composite | `core/expectation_suite.py` | suite 聚合一组 expectation |
| Protocol | `datasource/fluent/interfaces.py:118` | 结构化类型，不强制继承 |

### 四周安排

| 周 | 读 | 模式 | 产出 |
|---|---|---|---|
| W1 | `abstract_data_context.py` 公共方法 + `context.suites.add()` 调用链 | Facade / Template Method / Composite | 对象关系图（Context → Datasource → Asset → BatchDefinition → Suite → ValidationDefinition → Checkpoint → Actions）+ 回答“Context 为什么要抽象” |
| W2 | `execution_engine/execution_engine.py` + 一个 Pandas 实现 | Strategy / Generic / Adapter | 60 行迷你 `Engine` + 两个实现 + 按名选实现的工厂 |
| W3 | `metrics/metric.py`、`MetaExpectation`、`ValidationActionRegistry` | Registry / Metaclass / 插件化 | 装饰器版和元类版注册表各一个，说出取舍 |
| W4 | `expectation._validate` 家族、`actions.py`、`fluent/sources.py` | Template Method / Command / Builder | agent-lab 的 tool 注册改成 Registry + Strategy + Protocol，写一页《该抄 / 不该抄》 |

### 读码技巧

- **从公共 API 进**：`context.suites.add()`、`add_pandas()`，顺调用链往下，不按目录字母顺序读。
- **只读三样**：`__init__`、公共方法签名、一个具体实现；3000 行文件里的私有辅助先跳过。
- **用 `rg` 定位**：`rg -n "class Meta|def _register|@abstractmethod"`。
- **跳过**：`great_expectations/compatibility/` 和 1.x 兼容层（除非专门研究适配器）。

### 时间

- 工作日午休 20 分钟：读一个类或一条调用链（上班本来就在看）。
- 周日 15:00–16:00：写迷你复现 + 一张模式卡（接在 14:00 领域层后面）。
- 合计约 12h，不占 20 周主线。

### 验收

- 不看笔记画出 Context → … → Actions 的对象图；
- 各用装饰器和元类写一个注册表，并说清什么时候选哪个；
- 指出 GX 里 3 处“模式用得合理”和 1 处“过度设计”；
- agent-lab 的 tool 注册用上 Registry + Strategy + Protocol。
