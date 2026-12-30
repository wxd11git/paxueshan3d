# 霜岭雪居 · 山间漫游

打开 `Ridge.cmd` 从雪岭看极光，或者用 `Sunrise.cmd` 看日出。需要本机已安装的 UE 5.9。双击后等场景加载，点击游戏画面即可用鼠标环顾，WASD 行走。

## 去哪里看

- 夜晚站在山脊看向对面的冰壁，往右转，能看到月亮和山谷里的灯火。转身寻找金色小路灯，沿雪地脚印下坡，就能回木屋。
- 日出从太阳照亮的山口开始。往左看是冰沟和朝阳，往右看是山村和云雾。低角度的阳光会把雪坡上的风纹和脚印照出来。
- 从小屋开始时，沿着暖灯上行，在门前转向左侧找有矮灯的山脊。进屋可以在书架旁看山村，或走近壁炉和茶几。

## 快捷键

| 按键 | 用途 |
|---|---|
| M | 极光山脊 |
| B | 日出山脊 |
| N | 夜晚木屋小径 |
| T | 原版黄昏 |
| R | 返回当前场景起点 |
| Z / X | 拉近看远景 / 恢复常规视角 |
| P | 按游戏窗口两倍分辨率截图，存入工程的 Saved/Screenshots 目录 |
| Alt + F4 | 退出试玩 |

换景会重新加载对应的关卡。山村和远处的冰壁是观景背景。脚印预先刻在雪道上。可以自由散步，无需登顶。

## 工程维护

`Alpine.uproject` 的默认关卡为 `/Game/Alpine/Aurora`。夜间山脊与晨景分别为 `SilverRidge` 和 `FirstLight`，原版黄昏为 `SnowPass`。日常游玩无需运行 Tools 中的脚本。

- `arete.py` 生成行走用的雪脊，`crags.py` 生成岩层、冻杉与引路灯。`massif.py` 和 `north_wall.py` 生成远山和西侧冰壁，`wind_veils.py` 生成低云与风雪的表面，`folds.py` 负责山脚余脉。
- `vista.py` 调用 `drift.py` 设置夜景。`ridge_spawn.py`、`daybreak.py` 首次创建关卡时从 Aurora 复制场景。已有的关卡会保留各自的编辑，更改夜景中的布局后需要同步到另外两张地图。场景脚本会写入资产，使用前先备份工程。
- `mountain_test.py` 自动验证转向和行走，`mountain_gallery.py` 拍摄预览图，`snow_reel.py` 通过相机运动拍摄山景。它们会在完成后退出对应的编辑器实例。
- `Preview/Mountain` 保留这次的 2560 × 1440 实景图。


## 实景预览

- [日出与极光的 33 秒实景短片](Preview/Mountain/SnowRidge.mp4) 在 UE5 内按镜头逐帧拍摄，无声。
- [山景对照](Preview/Compare/index.html) 可以在浏览器离线打开。用鼠标拖动分隔线，或按 Tab 选中分隔线后用方向键移动。
- [雪道](Preview/Mountain/NightTrail.png)、[日出冰壁](Preview/Mountain/MorningWall.png)、[谷底村庄](Preview/Mountain/MoonValley.png)、[窗边](Preview/Mountain/WarmWindow.png)、[壁炉](Preview/Mountain/HouseFire.png) 和 [门廊](Preview/Mountain/SnowPorch.png) 都是游戏关卡实景。

这三张新版地图保留玩家行走碰撞，关闭了 AI 导航。以后如果要加入自动寻路的角色，需要在对应的世界设置中重新启用导航系统。
