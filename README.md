# 霜岭雪居 · Alpine

![雪径尽头的木屋](Preview/Exterior.png)

这是一个用 Unreal Engine 5.9 制作的第一人称雪山漫游工程。沿着小径上的暖灯穿过松林，走进山屋，在壁炉旁看窗外的雪峰。可以自由探索，没有登顶要求。

## 在 Windows 上试玩

1. 安装 Unreal Engine 5.9，下载并解压本仓库，或运行 `git clone https://github.com/wxd11git/paxueshan3d.git`。
2. 双击 `Play.cmd` 试玩，用 WASD 行走，鼠标环顾。首次启动时引擎需要准备材质和缓存。
3. 要编辑场景，双击 `Edit.cmd` 或用 Unreal Editor 直接打开 `Alpine.uproject`。

启动脚本会从 Windows 注册表和默认安装目录查找引擎。如果使用自定义安装目录且无法自动找到引擎，请将环境变量 `UE_59_ROOT` 设为包含 `Engine` 文件夹的目录，例如 `D:\Epic Games\UE_5.9`。仓库提供完整工程，运行需要本机安装引擎。

## 山屋

![壁炉与会客区](Preview/Fireplace.png)

![阅读灯与窗外的雪山](Preview/Window.png)

## 工程内容

- `Content/Alpine/SnowPass.umap` 是默认关卡，`Content` 中还包含材质、场景网格和第一人称角色资源。
- `SourceArt` 保存 FBX 模型、纹理与场景数据。日常试玩无需重新导入。
- `Tools` 收录 Blender 和 Unreal Editor 使用的场景生成及测试脚本。生成脚本可能改写关卡，请先备份再运行。
- `Preview` 保存引擎内的场景截图。美术参考见 [ART_BIBLE.md](ART_BIBLE.md)。

[网页版与 Blender 源工程](https://github.com/wxd11git/paxueshan) 单独维护，交互功能与本版有所不同。
