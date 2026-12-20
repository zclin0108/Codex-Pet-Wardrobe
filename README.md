# 纯妹妹 · Codex 换装桌宠

一次安装，八套巡演造型。选「纯妹妹 · 自动换装」，她会跟随动作换衣服，也可以固定穿你喜欢的那一套。桌面上一次只显示一只。

**[下载安装包（约 20 MB）](https://github.com/zclin0108/Codex-Pet-Wardrobe/releases/download/v1.0.0/ChunMeimei-Codex-v1.0.0.zip)**　·　[发布页](https://github.com/zclin0108/Codex-Pet-Wardrobe/releases/tag/v1.0.0)

## 交给 Codex 安装

在支持自定义桌宠的 **Codex 桌面版** 里新建对话，复制下面整段发给它。无需提前下载。若提示需要联网或写入桌宠目录，请核对链接和目标路径后再允许。

```text
请帮我在本机 Codex 桌面版安装「纯妹妹」换装桌宠。下载这个 ZIP
https://github.com/zclin0108/Codex-Pet-Wardrobe/releases/download/v1.0.0/ChunMeimei-Codex-v1.0.0.zip
核对 SHA-256 是否为 43435a3a16f122241056fc50803844fae2b7c86df045b42df892cfcb357f3be1，不符就停止。
只把包内 pets 下的 9 个 chun-meimei-look-* 文件夹（每个仅含 pet.json 和 spritesheet.webp）复制到 CODEX_HOME 下的 pets 目录，默认是 ~/.codex/pets。保留已有目录，不运行包内脚本。装完核对 9 个选项，并告诉我怎么开启「纯妹妹 · 自动换装」。
```

## 显示桌宠和换装

1. 在 Codex 打开「设置 → Mini 和宠物」或「设置 → 宠物」，刷新列表。
2. 选「纯妹妹 · 自动换装」。拖动时她会换上烟花蓬裙，工作时会穿上红纱。想常驻桌面可选「始终可见」。
3. 想固定一套时，右键桌宠 → 设置 → 点造型名，例如「纯妹妹 · 尖帽小蛋糕」。选回「自动换装」就能恢复。

八套造型包括尖帽小蛋糕、白鹿与风琴领、紫色花瓣裙、白羽波浪裙、烟花蓬裙、红纱与黑手套、绯红兜帽长裙和金黄披纱。

## 自己安装

[下载桌宠 ZIP](https://github.com/zclin0108/Codex-Pet-Wardrobe/releases/download/v1.0.0/ChunMeimei-Codex-v1.0.0.zip) 并全部解压。GitHub 的 `Source code` 和 `Code → Download ZIP` 只含工具源码。

- **Windows**　确认来源可信后，双击解压出来的 `安装.cmd`。也可以手动把包内 `pets` 下的九个文件夹复制到 `%USERPROFILE%\.codex\pets\`。
- **macOS**　在 Finder 按 ⇧⌘G，输入 `~/.codex`，将包内 `pets` 下的九个文件夹复制到其中的 `pets` 文件夹。

如果设置过 `CODEX_HOME`，请用它替代上面的 `.codex` 目录。没有 `pets` 可以新建，遇到同名文件夹请跳过。安装后按上面的步骤刷新并选择造型。

<details>
<summary>没看到桌宠，或想卸载？</summary>

完全退出并重新打开 Codex。以自动换装为例，检查文件是否在下面这两层目录中，避免多套一层 `pets`。

```text
pets/
└── chun-meimei-look-00/
    ├── pet.json
    └── spritesheet.webp
```

要卸载，先切换到其他桌宠，再把这次安装的 `chun-meimei-look-` 文件夹移出 `pets` 并刷新。本包编号为 00、01、02、04、05、06、07、08、09。

</details>

<details>
<summary>给开发者的打包说明</summary>

工具位于 [tools](tools)，需要 Python 3.10 或更高版本，无需额外依赖。用一个独立的 `pets` 目录存放要打包的造型。每个子目录的名字要和 `pet.json` 里的 `id` 一致。同目录的 `spritesheet.webp` 需为 1536 × 3536、含透明通道的单块 VP8L 无损图集。

```sh
python tools/test_build.py
python tools/build.py pets dist/pets.zip
```

可用 `--intro 说明.txt` 把自定义介绍放在安装说明开头。打包程序只收录清单和图集，拒绝覆盖已有 ZIP。请先自行确认每套造型的动作和使用权限。

</details>

## 作品说明

这是以单依纯巡演造型为灵感的非官方同人作品，含 AI 生成的插画与动画，与艺人、工作室及 OpenAI 均无官方关联。仅工具代码采用 [MIT 许可证](LICENSE)。安装包中的人物形象、插画和动画不适用该许可。素材的公开分发授权尚未核实，本项目未授予素材转载、再分发或商用授权。
