# Agent 开发 + 系统功底 · 20 周学习路线

> 创建：2026-12-09 ｜ 更新：2026-12-09（按工作日 20:00–22:00 + 周末档期重排）
> 周期：20 周（含 1 周机动缓冲）｜ 投入：约 18–19 小时/周
> 主线：Agent 工程化 ｜ 副线：操作系统、网络通信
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
2. `uv init agent-lab && cd agent-lab && uv add fastapi uvicorn pytest httpx ruff`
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
| P0 地基 | 1–2 | RAG demo 重构成 FastAPI + SSE + pytest | 进程 / 线程 / 协程、GIL、strace | HTTP 报文、curl -v、socket 手写 HTTP server | 可测试的流式服务 |
| P1 内核 | 3–5 | 无框架手写 mini agent runtime | fd / pipe / 信号 / 子进程、杀进程树 | SSE 细节、断线重连 | 能跑 3 个真实工具的 CLI agent |
| P2 工具与协议 | 6–8 | MCP server / client、权限、沙箱、JSON-RPC | namespace / cgroup / seccomp | TCP 握手 / 粘包、TLS、代理 | 2 个 MCP server + 带审批的 host |
| P3 记忆与检索 | 9–11 | 混合检索 + rerank + 检索评估 | 虚拟内存 / 页表 / mmap / fsync | DNS、TLS 1.3、HTTP/2、QUIC | 招投标 RAG 升级 + eval 报告 |
| P4 编排 | 12–14 | LangGraph 状态机、checkpoint、HITL、子 agent | 调度 / 锁 / 条件变量 | gRPC、消息队列、背压、幂等 | 多 Agent 工作流（含审批） |
| P5 评估与上线 | 15–17 | eval harness、trace、成本 / 延迟、安全 | 容器排障 top / iostat / ss / lsof | tcpdump / Wireshark、代理排障 | 端到端服务 + 评估报告 |
| P6 收尾 | 18–19 | 开源 / 深度文章 / 复盘 | 查漏补缺 | 查漏补缺 | 一篇公开复盘 |
| 缓冲 | 20 | 补进度 / 补验收 | — | — | 只用来还债，不用来开新坑 |

---

## 3. 每周档期（约 19h，可容忍丢 1 个块）

| 时段 | 内容 | 时长 |
|---|---|---|
| 周一 20:00–22:00 | 主线：实现新功能 | 2h |
| 周二 20:00–22:00 | 主线：测试 / 重构 / 联调 | 2h |
| 周三 20:00–22:00 | OS：30 min 读 + 90 min 实验 | 2h |
| 周四 20:00–22:00 | 主线：集成、踩坑修复 | 2h |
| 周五 20:00–22:00 | 网络：30 min 读 + 90 min 抓包 / demo | 2h |
| 周六 09:30–12:30 | 深工作 A：本周最难的一件事（调试 / lab） | 3h |
| 周六 15:00–17:00 | 实验：OS lab 或网络实验，补本周欠账 | 2h |
| 周日 09:30–12:30 | 整合 + 文档 + eval | 3h |
| 周日 20:00–21:00 | 周复盘 + 日志 + 下周计划 | 1h |

合计约 19h。周末若被生活占掉一天，用缓冲周补，不删任务。

### 周末怎么用

- **上午做最难的**：调试、OS lab、要连续思考的设计题；下午做整合、写作、文档。
- **周末不补工作日的"没做完"**：那属于欠账，记账到缓冲周；周末只做深工作块。
- **周六下午二选一**：OS 或网络，按本周哪个更欠账来定。
- **周日 12:30 之后不写代码**：只做复盘和计划，给下周留精力。

### 每晚 2 小时的纪律

- 一次只开一个任务，关掉 IM 和无关浏览器标签。
- 2 小时做不完的，说明任务切得太大，第二天第一件事是拆小。
- 结束前必须留下可运行的状态（能跑、能提交），哪怕功能只做了一半。

---

## 4. 阶段任务清单

### P0 地基（W1–2）

- [ ] 建 `code/agent-lab`，uv + pytest + ruff 跑通
- [ ] 把 `~/Projects/gx_learning` 或 RAG demo 拆成 FastAPI：`/ask`（JSON）+ `/stream`（SSE）
- [ ] `curl -N` 验证逐 token 输出
- [ ] 3 个 pytest：正常问答、超时、非法输入
- [ ] OS：`strace -f -e trace=network` 跟一次请求，记下用到的 syscall
- [ ] 网络：用 socket 手写返回 "hello" 的 HTTP server，curl 访问
- [ ] 笔记：《一次 SSE 请求从应用到内核》（500 字）

### P1 内核（W3–5）

- [ ] Tool 抽象：name / description / JSON Schema / execute / timeout / permission
- [ ] Agent loop：LLM → tool_call → 执行 → 回填 → 直到 final 或步数上限
- [ ] 流式输出 + Ctrl-C 可中断 + 预算（token / 时间）
- [ ] 2 个工具：读文件（白名单）、执行 shell（超时 + 杀进程树）
- [ ] OS：`kill -TERM` 后确认进程树清理干净（`ps` / `pstree`）
- [ ] 网络：SSE 断线重连（`Last-Event-ID`）
- [ ] 对比：同任务用 LangGraph 重写，写《框架替我做了什么》

### P2 工具与协议（W6–8）

- [ ] 读 MCP spec：stdio / streamable HTTP 两种 transport
- [ ] MCP server：filesystem（只读白名单）+ sqlite（只读）
- [ ] MCP host：连两个 server，合并工具列表，权限确认
- [ ] 沙箱：subprocess + rlimit + 容器跑一次
- [ ] OS：`unshare`、`systemd-run --scope -p MemoryMax=...` 实验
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
- [ ] 排障手册：`ss -tlnp`、`lsof -i`、`tcpdump`、`top`、`iostat`
- [ ] 输出：可上线服务 + 一页运维手册

### P6 收尾（W18–19）

- [ ] 选一个：给 MCP / GX / LangGraph 提 PR，或写深度文章
- [ ] 复盘：做成了什么、没做成什么、下一步
- [ ] 更新简历项目描述（STAR）

---

## 5. 主线项目（选 2 个做深）

1. **Mini Agent Runtime**（最重要，W3–5）：工具注册、ReAct 循环、流式、超时 / 重试 / 预算。不许用框架。
2. **数据质量 Agent**（差异化，W9–11）：读表 → 生成 ExpectationSuite → 跑 GX 校验 → 解释失败 → 给修复建议。
3. **MCP 工具带 + 沙箱 Host**（W6–8）：文件系统 / 只读 SQL / HTTP fetch + 权限确认 + 审计日志。
4. **招投标 RAG 升级**：混合检索 + rerank + golden cases 回归。

---

## 6. OS 清单

- [ ] OSTEP：进程与调度
- [ ] OSTEP：地址空间 / 页表 / TLB
- [ ] OSTEP：并发（线程 / 锁 / 条件变量）
- [ ] OSTEP：文件系统与 IO
- [ ] CSAPP：第 8 章 异常控制流
- [ ] CSAPP：第 9 章 虚拟内存
- [ ] CSAPP：第 10 章 系统级 IO
- [ ] CSAPP：第 11 章 网络编程
- [ ] CSAPP：第 12 章 并发
- [ ] 选做：MIT 6.1810 两个 lab（syscall / traps）
- [ ] 实战：读 `/proc/<pid>/{status,fd,maps}`、`nsenter` 进容器、写一个资源受限的执行器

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
- 能在 5 分钟内定位「agent 卡住」（strace / ss / 抓包三选一）
- 工具失败能降级、可重试、可审计
- 能画出你的 agent 服务从请求 → 模型 → 工具的完整时序图

---

## 9. 资源

**OS / 系统**

- OSTEP（ostep.org，有中译《操作系统导论》）
- CSAPP《深入理解计算机系统》
- MIT 6.1810（xv6）
- 《小林 coding · 图解系统》（面试向速查）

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

- 不要从头读 OS 教材；按任务查章节。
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
| 2026-12-09 | P0 | Day 1：建 agent-lab，跑通 /health | 环境顺利 | 写 /stream SSE 雏形 |

### 每周复盘（复制到日志上方）

1. 本周产出是什么？能演示吗？
2. 最大的卡点是什么？根因是知识、工具还是时间？
3. 下周只改一件事，改什么？
