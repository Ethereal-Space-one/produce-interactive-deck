# 互动演示制作与复审

**produce-interactive-deck** 帮助 Agent 把规划、素材和讲者意图做成可交付的多幕 HTML 演示，也可以接手旧稿继续修改。它从观众的一次选择出发：屏幕上先看见什么，点下去改变什么，到下一幕还记得什么。

## 安装

在目标项目中运行，按提示选择要使用的 Agent。

```sh
npx skills add Ethereal-Space-one/produce-interactive-deck --skill produce-interactive-deck
```

需要固定版本时，从 [GitHub Releases](https://github.com/Ethereal-Space-one/produce-interactive-deck/releases) 下载通用 ZIP，解压后把整个 `produce-interactive-deck/` 放进下表对应目录。保留其中的 `agents/` 和 `references/`。

| 宿主 | 项目内的安装目录 | 使用入口 |
| --- | --- | --- |
| Codex CLI | `.agents/skills/` | 在任务中引用 `$produce-interactive-deck` |
| Claude Code | `.claude/skills/` | 输入 `/produce-interactive-deck`，随后描述任务 |
| Antigravity CLI | `.agents/skills/` | 输入 `/produce-interactive-deck`；新装后可用 `/skills reload` 刷新 |
| DeepSeek Harness（DSH） | `.dsh/skills/` 或 `.agents/skills/` | 项目内发现，或使用发行版的 DSH 插件包 |

[Codex 文档](https://developers.openai.com/codex/skills/) · [Claude Code 文档](https://code.claude.com/docs/en/skills) · [Antigravity 文档](https://antigravity.google/docs/skills/) · [DSH 目录规则](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.md)

DSH 用户也可以从 Release 下载 `.tgz`，在下载目录运行以下命令。包内的适配器向 DSH 注册同一份 Skill。[DSH 安装与使用](dsh/README.md)

```sh
dsh plugin --profile web add ./produce-interactive-deck-dsh-0.1.0.tgz
```

## 使用

提供规划、已有演示或素材，并说明听众、观看设备和交付格式。可以从分镜开始，也可以只改现有演示中的某一段。

| 制作时要解决的问题 | 工作方式 |
| --- | --- |
| 观众能否只走主线就看懂？ | 在分镜里标出必要前提、操作和后果。随幕解释按需打开，延伸资料放在收束之后。 |
| 界面有没有把故事讲出来？ | 给每一幕确定主体与参照物，让选择触发可见变化。跨幕保留能辨认的物件或已提交的结果。 |
| 能否分批制作和续做？ | 记录当前版本、已验证路径、决策与证据；下一次从最后一个验证过的动作接手。 |
| 怎么发现观众会误读？ | 从交付入口实走并截取关键画面，让独立审查者先看首帧作预测，再看后续画面复述。对照原意，修改后重走同一条路。 |

实现和复审取决于宿主提供的文件、浏览器和图像能力。缺少实播或识图条件时，在交付说明中写清已验证的范围。

## v0.1.0 验证范围

| 宿主 | 本次实际检查 |
| --- | --- |
| Codex CLI | 在隔离项目安装，用本机 Codex 原生 `skills/list` 找到该 Skill 及其文件路径。 |
| DSH | 在独立 Web profile 安装发行包；宿主的 Skill provider 枚举到本 Skill，读取了正文和引用文件。 |
| Claude Code、Antigravity CLI | 用 `skills@1.10.1` 在两个全新项目分别执行对应的安装及列举命令，四个文件与本仓库逐字节一致。原生客户端内的调用尚待验证。 |

本次检查覆盖安装和技能发现。四端调用模型生成完整演示的表现，仍需在各自的浏览器与识图环境中检验。

## 源文件与发布包

- [SKILL.md](skills/produce-interactive-deck/SKILL.md) 包含八个制作与复审阶段。
- [工作记录与续做](skills/produce-interactive-deck/references/run-record.md) 定义跨会话交接要保留的信息。
- [HTML 技术分析原文](skills/produce-interactive-deck/references/original-html-prompt.md) 保存设计参考。公开版将三处本机文件链接改为文件名。
- [OpenAI 界面元数据](skills/produce-interactive-deck/agents/openai.yaml) 提供名称、简介和默认调用提示。

通用 ZIP 与 DSH 插件包取自同一个版本。Release 随附 SHA-256 校验表，用于核对下载文件的完整性。当前版本没有厂商签发的兼容性证书。许可证为 [MIT](LICENSE)。

**English.** An Agent Skill for planning, building and rehearsing interactive HTML presentations. It covers narrative structure, optional branches, interface design, state carried between scenes, and visual review of actual playback.
