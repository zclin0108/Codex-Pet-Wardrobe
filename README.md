# 纯妹妹 · Codex 换装桌宠

想给纯妹妹换上自己喜欢的演出服，可以用 **[照片生成桌宠 Skill](skills/chun-meimei-pet)**。想用已经做好的八套造型，可以直接[下载八套换装包](https://github.com/zclin0108/Codex-Pet-Wardrobe/releases/download/v1.0.0/ChunMeimei-Codex-v1.0.0.zip)。两者可以单独使用。

## 用自己的照片做桌宠

**[下载 Skill 压缩包](https://github.com/zclin0108/Codex-Pet-Wardrobe/releases/download/skill-v1.0.0/chun-meimei-pet-v1.0.0.zip)**　·　[查看源码](https://github.com/zclin0108/Codex-Pet-Wardrobe/tree/main/skills/chun-meimei-pet)　·　[版本与校验值](https://github.com/zclin0108/Codex-Pet-Wardrobe/releases/tag/skill-v1.0.0)

在支持内置绘图和自定义 V3 桌宠的 Codex 桌面版中，复制下面整段发给 Codex。安装技能只需要做一次。

```text
请用 $skill-installer 从 GitHub 仓库
zclin0108/Codex-Pet-Wardrobe
安装 skills/chun-meimei-pet 到本机。
装好后，提醒我上传 3～4 张单依纯同一造型的照片。
先生成 GIF 预览，等我确认后再安装桌宠。
```

1. **上传照片。** 选同一套演出造型的 3～4 张照片，最好有清晰的正脸、全身和唱歌时的侧面。照片请直接发给 Codex，无需传到 GitHub。
2. **看第一版。** 上传时可以说「请用 `$chun-meimei-pet` 把这套造型做成桌宠，先给我看 GIF」。预览包含眨眼、互动、唱歌和点头。
3. **按自己的喜好改。** 例如「保留这套蓝纱，眼睛再小一点，递麦时稍微歪头」。每一版都能保留，也可以直接选之前的版本。
4. **让 Codex 安装。** 看完预览后说「就用这版，补齐动作并帮我安装」。它会补画跑动、挥手、跳跃等动作和 16 个视线方向，再安装为一个独立造型。右键桌宠 → 设置 → 刷新 → 点选新造型。

GIF 把几组动作连在一起方便挑选。安装后，Codex 会根据待机、拖动、工作等状态切换动作，播放节奏由客户端决定。新造型不会覆盖已有桌宠，也不会自动加入原来的八套轮换。

<details>
<summary>手动安装和运行条件</summary>

如果无法从 GitHub 自动安装，请下载上面的 Skill 压缩包，解压后把整个 `chun-meimei-pet` 文件夹复制到 `$CODEX_HOME/skills/`。默认目录是 Windows 的 `%USERPROFILE%\.codex\skills\` 或 macOS 的 `~/.codex/skills/`。确保 `chun-meimei-pet/SKILL.md` 存在。已有同名目录时先备份，避免覆盖。安装后再发一条消息调用 `$chun-meimei-pet`，如果仍未识别，重开 Codex 再试。

绘图使用 Codex 内置图像生成功能，可能消耗绘图额度。组装和校验需要 Python 3.10+ 及支持 WebP 的 Pillow，优先使用 Codex 自带环境。技能包只包含指令、脚本、排版参考和插画示例。请使用有权使用的参考照片。

</details>

## 直接使用八套巡演造型

一次安装，八套巡演造型。选「纯妹妹 · 自动换装」，她会跟随动作换衣服，也可以固定穿你喜欢的那一套。桌面上一次只显示一只。

**[下载安装包（约 20 MB）](https://github.com/zclin0108/Codex-Pet-Wardrobe/releases/download/v1.0.0/ChunMeimei-Codex-v1.0.0.zip)**　·　[发布页](https://github.com/zclin0108/Codex-Pet-Wardrobe/releases/tag/v1.0.0)

### 让 Codex 安装八套换装包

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

[下载八套换装包](https://github.com/zclin0108/Codex-Pet-Wardrobe/releases/download/v1.0.0/ChunMeimei-Codex-v1.0.0.zip) 并全部解压。GitHub 的 `Source code` 和 `Code → Download ZIP` 不包含现成的八套桌宠。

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

这是以单依纯巡演造型为灵感的非官方同人作品，含 AI 生成的插画与动画，与艺人、工作室及 OpenAI 均无官方关联。技能指令和工具代码采用 [MIT 许可证](LICENSE)。技能及安装包中的人物形象、插画和动画不适用该许可。素材的公开分发授权尚未核实，本项目未授予素材转载、再分发或商用授权。
