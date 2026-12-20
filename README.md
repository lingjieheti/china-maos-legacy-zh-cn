# 《中国：毛的遗产》简体中文汉化补丁

**[下载 Windows 安装程序（.exe）](https://github.com/lingjieheti/china-maos-legacy-zh-cn/releases/latest/download/china-maos-legacy-zh-cn-Setup.exe)**

退出游戏，双击安装程序。它会自动找到 Steam 游戏目录，点击 **安装汉化** 即可。从 Steam 启动游戏，打开主菜单的设置，点击 **简体中文**。

首次安装会自动下载社区翻译素材，耗时取决于网络。也可手动选择目录。游戏更新后，可点 **核验汉化** 检查当前安装。需要恢复原版时，点击 **还原原版**。

**v1.2.17** 修正首批历史人物在人物卡、名单和年龄提示中的汉字姓名间距。适配 Steam Windows 构建 21377206。

**v1.2.16.1** 安装器启动时直接读取 Steam 清单，支持拖入目录、按 Ctrl+V 粘贴路径、按 F5 重新检测。修复反复打开悬停提示时字号可能逐渐放大的问题，改善比较符、数字和百分号的换行。

**v1.2.16** 优化悬停窗的字重、笔画清晰度与深色背景对比。科研标题采用半粗字，人物提示采用补丁自带的简体字形。[更新说明](games/mao/COMMUNITY-1.2.16.md)

**v1.2.15** 调整悬停提示的行距、留白和贴边位置，优化科研说明与外交条件的排版。[更新说明](games/mao/COMMUNITY-1.2.15.md)

**v1.2.14** 修正经济页的国债扣款预告和腐败扣减显示，覆盖零债务、免扣月份和跨年结算。[更新说明与实机截图](games/mao/COMMUNITY-1.2.14.md)

**v1.2.13** 校正西班牙加入北约、1982年大选及欧洲经济共同体公投事件的阵营立场和选举结果。[更新说明与实机截图](games/mao/COMMUNITY-1.2.13.md)

v1.2.12 说明西班牙大选民调及两种结果的得票归属，并为事件结果标题留出顶栏间距。[更新说明和游戏截图](games/mao/COMMUNITY-1.2.12.md)

**v1.2.9** 修复了点击“读取”后没有反应的问题。存档列表中的条目缺少文件或本机索引时，详情会说明缺少哪一项。适配 Steam Windows x64 构建 **21377206**。[实机截图与更新说明](games/mao/COMMUNITY-1.2.9.md) · [补丁来源与安装说明](games/mao/README.md)

<details>
<summary>从源码构建安装程序</summary>

在 Windows x64 和 Python 3.12 环境中运行：

```powershell
py -3.12 tools/build_setup.py
```

生成的独立 EXE 与 SHA-256 校验文件保存在 `dist` 目录。构建器从 Python.org 获取固定哈希的 Windows 嵌入式运行时。玩家直接使用上方的安装程序。

</details>
