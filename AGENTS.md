# AGENTS.md

## Git 提交作者约定

- **AI 助手创建的提交**，作者统一设为 `LLM-JH <llm-jh@local>`：

  ```bash
  GIT_AUTHOR_NAME="LLM-JH" GIT_AUTHOR_EMAIL="llm-jh@local" git commit -m "..."
  ```

- **用户自己创建的提交**保持原有身份（`dravencirelia <2594262717@qq.com>`）。
- nvim 状态栏的 git blame 组件会显示每行最后一次提交的作者：看到 `🤖 LLM-JH` 即表示该提交由 AI 创建，普通名字即用户创建。
- 提交前如果两种改动混在一起，优先拆成两个 commit；确实无法拆分时以主要改动者为准，并在提交信息里说明。
