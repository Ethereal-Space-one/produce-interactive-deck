# 互动演示制作与复审

观众在第一幕做的选择，能不能在第三幕看见后果？`produce-interactive-deck` 帮助 Agent 把讲者的资料做成多幕互动 HTML 演示，或接手续改旧稿。先确定听众要看懂什么，再决定哪里值得让人动手，最后从交付入口实播复核。

## 安装

在目标项目根目录运行，按提示选择宿主和安装范围：

```sh
npx skills add Ethereal-Space-one/produce-interactive-deck --skill produce-interactive-deck
```

这条命令跟随仓库默认分支。要固定版本，可用 [v0.1.0 Release](https://github.com/Ethereal-Space-one/produce-interactive-deck/releases/tag/v0.1.0) 的通用 ZIP，或 DSH Web 的插件包。

## 第一次使用

新开会话，从一个不需要素材的三幕分镜开始：

> 使用 produce-interactive-deck，为第一次乘夜班车的人设计三幕桌面演示：在两条路线中选一条，下一幕显示该选择如何影响到站时间。路线和时间标明是演示数据。这轮只给分镜，不写 HTML。

**预期结果：** 每幕写清观众看到什么、能做什么、动作如何改变后文；跳过可选解释也能看懂结局。本轮交付分镜即停。确认方向后，再授权制作和实播复审。

## 使用

| 环节 | 要看什么 |
| --- | --- |
| 讲清主线 | 必要前提在观众做决定前出现。补充解释随幕打开，关闭后回到原来的位置与选择。 |
| 让动作有后果 | 明确按钮操作的对象，给变化保留参照物。在后一幕读出先前已提交的结果，别把短暂预览当成正式选择。 |
| 从实播纠偏 | 先请独立审查者只看首帧，预测会点哪里；再看后续画面，复述发生了什么。对照设计意图，从最早读错的一帧改起。 |
| 从交付入口复验 | 从最终包或发布地址走完主线与受影响的分支。截图只证明画面，点击、声音和真实听众的反应需要分别验证。 |

## 兼容性与边界

手动安装时，下载 `produce-interactive-deck-v0.1.0.zip`，把整个 `produce-interactive-deck/` 放入项目内的技能目录，保留 `agents/` 和 `references/`。下表是 **v0.1.0 的验证范围**，不是所有端都已完成整场制作的承诺。

| 宿主 | 项目内目录或入口 | 已验证到哪一步 |
| --- | --- | --- |
| Codex CLI | `.agents/skills/`；`$produce-interactive-deck` | 隔离项目中，原生 `skills/list` 能列出 Skill 和路径。 |
| Claude Code | `.claude/skills/`；`/produce-interactive-deck` | Skills CLI 安装、列举与四个源文件逐字节比对通过；原生会话调用待验。 |
| Antigravity CLI | `.agents/skills/`；`/produce-interactive-deck` | 同样完成安装、列举和文件比对；原生会话调用待验。项目未取得厂商认证。 |
| DeepSeek Harness | 项目内 `.dsh/skills/` 或 `.agents/skills/`；也可使用 Web 插件 | 隔离 Web profile 安装发行包后，宿主可列出 Skill 并读取正文与引用。 |

**DSH Web 插件：** 从同一 Release 下载 `produce-interactive-deck-dsh-0.1.0.tgz`，在下载目录运行 `dsh plugin --profile web add ./produce-interactive-deck-dsh-0.1.0.tgz`，重新打开该 profile 并新建会话。[安装与卸载说明](dsh/README.md)

完整复审需要实际播放及识图条件；没有浏览器、声音输出或独立读图环境时，在交付说明中分别标明未验项。两个发行包均可用同一 Release 随附的 `SHA256SUMS.txt` 校验。

## 源文件与发布包

[八阶段 Skill 正文](skills/produce-interactive-deck/SKILL.md) · [工作记录与续做](skills/produce-interactive-deck/references/run-record.md) · [HTML 设计分析原文](skills/produce-interactive-deck/references/original-html-prompt.md) · [MIT 许可证](LICENSE)

**English:** An Agent Skill for making interactive HTML presentations and reviewing what an audience actually sees. Start with a storyboard, build the main route, then rehearse from the delivered file.
