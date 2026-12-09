# 战争雷霆 QQ 新闻机器人

机器人在启动时检查官方简体中文新闻，之后每小时检查一次。有新文章时保留官网中文标题，用 OpenAI 概括官网中文正文，再发到已开启本群自动推送且允许主动通知的 QQ 群。摘要优先保留官方术语、活动时间、奖励、参与条件和更新要点。发布日期只显示日期。有时区的发布时间按美国东部时间换算，只有日期时保留官网日期。配图从官网封面和正文图库中选取，去重后最多三张。机器人先发摘要，再依次发 QQ 原生图片，便于手机和电脑客户端查看。失败的图片会单独重试。每篇新文章的摘要和图片先保存到本地，再发送。缓存保留美国东部当天及前两天的新闻，重复输入 /news 会复用同一份摘要和配图。[战争雷霆官方中文新闻](https://warthunder.com/zh/news) · [QQ 富媒体消息文档](https://bot.q.qq.com/wiki/develop/api-v2/server-inter/message/rich-media.html)

首次启动或从英文版切换到中文版时，会记录当前中文首页的文章，从之后的新文章开始推送。

## 一键配置

在 Windows 上安装 Python 3.12 或更高版本后，双击 setup.bat。程序会创建本地 Python 环境、安装依赖，并依次询问 QQ 机器人的 AppID、ClientSecret 和 OpenAI API Key。重新配置时可回车保留原值，密钥输入时不显示。QQ 和 OpenAI 验证只查询访问权限。完成后双击 start.bat 启动。[Python 下载](https://www.python.org/downloads/windows/) · [QQ 开放平台](https://q.qq.com/) · [OpenAI API Key](https://platform.openai.com/api-keys)

## 预览

在项目根目录可预览当前最新的非置顶新闻。预览会显示官网中文原文链接和选中的配图地址。有 OpenAI API Key 时显示中文摘要，否则显示官网正文片段。预览不会发群消息或写入发送记录。

```powershell
.\start.bat --preview
```

## 配置和启动

1. 创建 QQ 官方机器人，使用 setup.bat 保存凭证到本地配置文件。也可通过环境变量 OPENAI_API_KEY 提供 OpenAI Key。[QQ 开放平台](https://q.qq.com/)

2. 双击 start.bat，或在 PowerShell 运行下面的命令，等窗口显示「QQ 群事件监听已连接」。机器人在启动窗口显示日志。关闭启动窗口或按 Ctrl+C 即可停止。之后把机器人添加到 QQ 群。每个群的自动推送默认关闭，已有群也需要手动开启一次。已经添加过的群，在机器人在线时 @ 它一次即可识别，或者移出后重新加入。QQ 通过进群、退群和群消息事件提供群标识。机器人只保存群 OpenID 和推送状态，并在重启后继续使用。[QQ 群事件文档](https://bot.q.qq.com/wiki/develop/api-v2/dev-prepare/event-emit/payload.html)

   ```powershell
   Set-Location C:\Desktop\news_bot
   .\start.bat
   ```

3. 在 QQ 群从 @ 列表选中机器人，再输入 test 或 /test。机器人会回复「✅ 战争雷霆新闻机器人在线。」群指令和定时推送都用普通群消息发送。输入 news 或 /news 可获取官网最新的非置顶中文新闻，包括日期、摘要、原文链接和可用配图。群指令面板的 /auto_update_t 对应 true，开启本群自动推送。/auto_update_f 对应 false，关闭本群自动推送。也可以直接发送 /auto_update true 或 /auto_update false。设置保存在本地，重启后继续生效。关闭本群自动推送后仍可用 news 和 test。群管理员需开启 QQ 的「机器人主动在群聊内发言」权限。在另一个 PowerShell 窗口可查询已发现的群数及已开启自动推送的群数。`--test-send` 会向所有已登记且可发消息的群各发送一条手动测试消息。

   ```powershell
   Set-Location C:\Desktop\news_bot
   .\start.bat --list-groups
   .\start.bat --test-send
   ```

给新的机器人配置完凭证后，运行 `.\start.bat --sync-commands` 即可向 QQ 注册群指令面板。现有面板会补齐缺少的指令，并保留已有条目。

本地配置文件已加入 Git 忽略规则。新闻摘要、图片和推送记录保存在 `data/wt_news_bot.sqlite3`，群名单保存在 `data/qq_groups.sqlite3`。电脑和脚本需保持在线才能接收加入新群的事件。QQ 拒绝发送原文链接时，消息会带官网原标题和新闻编号。长时间离线后每轮最多补查五页新闻。如果 QQ 已收到消息但请求超时，下次重试可能造成重复。群聊实际发送权限和错误码见 [QQ 群消息文档](https://bot.q.qq.com/wiki/develop/api-v2/autogen/api/v2_groups_group_openid_messages.post.html)。

## 换电脑运行

先关闭旧电脑的启动窗口，再私下复制最新项目文件和本地配置。要保留已登记的群与推送记录，一起复制 data/qq_groups.sqlite3 和 data/wt_news_bot.sqlite3。使用原机器人的 AppID 和 ClientSecret，在新电脑运行 setup.bat 配置环境，然后双击 start.bat。如果 QQ 开放平台启用了 IP 白名单，添加新电脑所在网络的公网 IP。
