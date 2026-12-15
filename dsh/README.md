# 在 DeepSeek Harness 使用互动演示 Skill

从 [GitHub Releases](https://github.com/Ethereal-Space-one/produce-interactive-deck/releases/tag/v0.1.1) 下载 DSH 安装包。在下载目录执行以下命令，将 Skill 安装到 Web profile。

```sh
dsh plugin --profile web add ./produce-interactive-deck-dsh-0.1.1.tgz
```

重新打开该 profile，新建会话，选择 `/produce-interactive-deck`。插件通过宿主的文件系统 Skill 提供器读取安装包中的 `skills/produce-interactive-deck/`。该入口只注册这个目录，无需提供模型密钥。

移除该 profile 内的安装包后重新打开会话。

```sh
dsh plugin --profile web remove produce-interactive-deck-dsh
```

维护者可从相应 Git 标签的仓库根目录运行 `npm pack --offline --ignore-scripts` 重建安装包。安装包包含同一份 Skill、引用资料、宿主入口和 MIT 许可证。
