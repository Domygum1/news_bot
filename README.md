# 战争雷霆 QQ 新闻机器人

机器人独立运行，启动时检查新闻，之后每小时检查一次。有新文章时读取正文，用 OpenAI 生成简体中文标题和摘要，再通过 QQ 官方接口发到指定群。摘要会优先保留活动时间、奖励、参与条件和更新要点。首次启动记住当前首页的文章，之后按文章 ID 去重。抓取失败或发送失败会在下一轮重试。[战争雷霆英文官网新闻](https://warthunder.com/en/news)

## 安装依赖

在 Windows PowerShell 进入项目目录，使用 Python 3.12 或更高版本创建独立环境。

```powershell
Set-Location C:\Desktop\news_bot
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
```

## 预览

在项目根目录可预览当前最新的非置顶新闻。有 OpenAI API Key 时显示中文摘要，否则显示官网正文片段。预览不会发群消息或写入发送记录。

```powershell
.\.venv\Scripts\python.exe -X utf8 .\wt_news_bot.py --preview
```

## 配置和启动

1. 创建 QQ 官方机器人，将它添加到目标群，并允许它发送主动消息。复制配置模板，在本机填写机器人 AppID、ClientSecret 和 OpenAI API Key。也可用环境变量 `OPENAI_API_KEY` 提供 API Key。[QQ 开放平台](https://q.qq.com/)

   ```powershell
   Copy-Item .\news_bot.local.example.json .\news_bot.local.json
   ```

2. 将目标群的 `group_openid` 填入 `qq_group_openid`。可以从群 @ 机器人事件读取。也可以在机器人使用 WebSocket 接收群 @ 事件时运行以下命令，再按终端提示在目标群 @ 机器人。终端显示 OpenID 后，把它复制到本地配置。[群 @ 机器人事件文档](https://bot.q.qq.com/wiki/develop/api-v2/autogen/event/group_at_message_create.html)

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 .\wt_news_bot.py --find-group
   ```

3. 先发一条测试消息，再启动每小时检查。默认运行期间需保持电脑和脚本在线。也可在 Windows 任务计划程序里每小时用项目的 Python 运行脚本并传入 `--once`。

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 .\wt_news_bot.py --test-send
   .\.venv\Scripts\python.exe -X utf8 .\wt_news_bot.py
   ```

本地配置文件已加入 Git 忽略规则。推送记录保存在 `data/wt_news_bot.sqlite3`。QQ 拒绝发送原文链接时，消息会带官网原标题和新闻编号。长时间离线后每轮最多补查五页新闻。如果 QQ 已收到消息但请求超时，下次重试可能造成重复。群聊实际发送权限和错误码见 [QQ 群消息文档](https://bot.q.qq.com/wiki/develop/api-v2/autogen/api/v2_groups_group_openid_messages.post.html)。
