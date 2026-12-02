# 《中国：毛的遗产》简体中文汉化补丁

**[下载 Windows 安装程序（.exe）](https://github.com/lingjieheti/china-maos-legacy-zh-cn/releases/latest/download/china-maos-legacy-zh-cn-Setup.exe)**

退出游戏，双击安装程序。它会自动找到 Steam 游戏目录，点击 **安装汉化** 即可。从 Steam 启动游戏，打开主菜单的设置，点击 **简体中文**。

首次安装会自动下载社区翻译素材，耗时取决于网络。也可手动选择目录。游戏更新后，可点 **核验汉化** 检查当前安装。需要恢复原版时，点击 **还原原版**。

v1.2.11 外交地图现在能在 4∶3 和 16∶10 窗口完整显示国名、顶栏和两侧按钮；切回宽屏时，地图会重新铺满窗口。[外交地图实测](games/mao/COMMUNITY-1.2.11.md)

**v1.2.9** 修复了点击“读取”后没有反应的问题。存档列表中的条目缺少文件或本机索引时，详情会说明缺少哪一项。适配 Steam Windows x64 构建 **21377206**。[实机截图与更新说明](games/mao/COMMUNITY-1.2.9.md) · [补丁来源与安装说明](games/mao/README.md)

<details>
<summary>从源码构建安装程序</summary>

在 Windows x64 和 Python 3.12 环境中运行：

```powershell
py -3.12 tools/build_setup.py
```

生成的独立 EXE 与 SHA-256 校验文件保存在 `dist` 目录。构建器从 Python.org 获取固定哈希的 Windows 嵌入式运行时。玩家直接使用上方的安装程序。

</details>
