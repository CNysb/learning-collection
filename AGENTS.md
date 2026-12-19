# AGENTS.md

## Git 提交作者约定

- **AI 助手创建的提交**，作者统一设为 `LLM-JH <llm-jh@local>`：

  ```bash
  GIT_AUTHOR_NAME="LLM-JH" GIT_AUTHOR_EMAIL="llm-jh@local" git commit -m "..."
  ```

- **用户自己创建的提交**保持原有身份（`dravencirelia <2594262717@qq.com>`）。
- nvim 状态栏的 git blame 组件会显示每行最后一次提交的作者：看到 `🤖 LLM-JH` 即表示该提交由 AI 创建，普通名字即用户创建。
- 提交前如果两种改动混在一起，优先拆成两个 commit；确实无法拆分时以主要改动者为准，并在提交信息里说明。
- **AI 修改代码/文档后应立即单独提交**（不需要用户再提醒），提交信息写清楚改了什么；如果是用户自己改的，由用户提交。
- **AI 动手改任何文件前，先运行 `git status`**：
  - 如果工作区里有用户未提交的改动，**先用用户身份（`dravencirelia <2594262717@qq.com>`，默认 git 配置）单独提交一个 commit**，提交信息说明这是用户的改动；
  - 确认工作区干净后，AI 再做自己的修改，并以 `LLM-JH` 身份单独提交；
  - 这样提交历史里能清楚区分“用户写的”和“AI 写的”，不会混在同一个 commit 里。

