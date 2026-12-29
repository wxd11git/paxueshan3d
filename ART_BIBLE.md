# Alpine 美术规范（视觉北极星）

## 风格定调
风格化低多边形（stylized low-poly）雪山攀登场景，黄昏/暮光下的**冷暖对比**：冷蓝白积雪与深蓝灰岩壁为主体，暖橙灯光与木质山屋作为视觉锚点与路线引导。不是写实照片级，也不是高饱和卡通。

## 基准图（审图时先对照）
- 主视觉基准：`Preview/Exterior.png`
- 其他机位：`Preview/Approach.png`、`Preview/Porch.png`、`Preview/Inside.png`、`Preview/Ridge.png`、`Preview/Summit.png`、`Preview/Fireplace.png`、`Preview/Window.png`、`Preview/Library.png`、`Preview/Lounge.png`

## 色板
唯一色板来源：`SourceArt/palette.json`（27 色）。主要分组：
- 雪与冰：`Sunlit_glacier`、`Wind_packed_snow`、`Far_ice`、`Blue_ice`
- 山岩与植被：`Granite_faces`、`Dawn_rock`、`Graphite_schist`、`Bark`、`Fir_needles`
- 暖光与室内：`Luminous_strips`、`Firelight`、`Rescue_orange`、`Honey_oak`、`Oiled_cedar`、`Ochre_shell`

新增或调整颜色必须同步更新 `palette.json` 和对应 `Content/Alpine/Materials/M_*`，禁止随手给材质塞新色值。

## 资产与脚本约定
- 关卡：`Content/Alpine/SnowPass.umap`
- 材质：`Content/Alpine/Materials/M_*`；网格：`Content/Alpine/Meshes/`；地表：`Content/Alpine/Surface/`
- 源文件：`SourceArt/*.fbx`、`SourceArt/*.png`、`SourceArt/trail.json`
- 场景自动化脚本：`Tools/*.py`（UE Python，通过 PythonScriptPlugin 执行）

## 每轮美术审查清单
1. **雪地质感**：是否有风蚀、起伏、踩踏/明暗层次，避免纯白平板或过曝糊成一片。
2. **光照与雾**：保持黄昏冷暖对比；远山靠雾拉层次，但不得把山体轮廓洗白。
3. **可读性**：白底背景下角色、攀爬支点、路标（Waymarks）、木屋灯光是否有清晰暗色轮廓或暖色引导，玩家能否一眼找到下一路线。
4. **UI 与 HUD**：高亮雪景下对比度足够、克制不抢画面。
5. **风格一致性**：山体棱角、冷杉轮廓、低多边形密度与基准图一致；不混入写实高模或照片贴图。
6. **禁止项**：禁止高饱和霓虹、禁止写实 PBR 照片级纹理、禁止大面积纯白无层次雪面、禁止破坏冷暖对比的强补光。

## 审查输入说明
本项目是 UE5 蓝图工程，无 Git 仓库，`.uasset` / `.umap` 为二进制且无法 diff。因此每轮审查依据为：
**UE 视口截图（或 `Preview/*.png`）+ `Tools/*.py` / `Config/*.ini` 脚本改动 + `SourceArt/palette.json`**，不要试图读取资产 diff。
