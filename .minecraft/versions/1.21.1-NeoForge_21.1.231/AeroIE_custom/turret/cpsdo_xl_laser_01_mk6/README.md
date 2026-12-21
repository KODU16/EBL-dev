# cpsdo_xl_laser_01_mk6 — AeroIE OBJ 炮塔（全细节转换）

由 X4 原模型 OBJ 直接转换拼装，**未体素化**，保留原始 219,377 顶点 / 226,064 三角面。
生成脚本：`C:\Program Files (x86)\360\360PT\EgosoftBlenderModTools_v0.6.8\blender_models\scripts\obj_to_aeroie_turret.py`

## 文件

| 文件 | 说明 |
| --- | --- |
| `cpsdo_xl_laser_01_mk6.turret.json` | 炮塔定义（骨骼、挂载、firepoint、武器参数） |
| `base.obj` | root 骨骼：底座环 + 安装座（11,644 v / 16,768 f） |
| `turret.obj` | turret 骨骼：回转体 + 上下盖 + 涡轮散热器（183,232 v / 181,564 f） |
| `gun.obj` | long_cannon 骨骼：炮芯 + 三根炮管（24,501 v / 27,732 f） |
| `*.mtl` + `atlas.png` | 共享调色板图集（512²，16px 瓦片 × 30 色） |
| `preview_*.png` | Blender 预览：等距 / 正前 / 侧面 / firepoint 标记 |

## AeroIE 格式要点

- 一个 `<id>.turret.json` 定义 + 每骨骼一个 OBJ；OBJ 顶点为模型空间绝对坐标，骨骼 `pivot` 只是旋转中心。
- 功能骨骼必须齐备：`root → turret → cannon → long_cannon`；`firepointN` 必须是 `long_cannon` 的子骨骼。
- 骨骼组本身不能挂模型；mesh 骨骼挂到 root/turret/long_cannon 下。
- 朝 +Z 为炮口方向；运行时 yaw 绕 Y、俯仰绕 cannon 的 X 轴。
- 材质经 MTL `map_Kd` 相对路径解析，UV 的 V 在绘制时翻转（u, 1−v）；发光材质用 `# aeroie_emissive true`。
- `turretType ∈ {turret, heavyturret, ciws}`；校验要求 OBJ 单文件 ≤ 200 万行（当前最大 548,064 行）。

## 坐标与尺寸

- 缩放：`k = 11.0 / 124.008 = 0.08870412` 方块/单位（按 11 格口径）。
- 包围盒：x ±5.181，y 0–2.419，z −5.802–5.198；占地 10.36 × 11.00 格，高 2.42 格。
- 回转轴在方块中心；root pivot y=0.5 → 模型 y=0 贴方块底面。
- 俯仰铰点 `cannon.pivot = [0, 1.351581, −1.28621]`（X4 铰点 (0,15.23696,−14.5) × k）。
- 三个 firepoint（方块坐标）：`(0, 2.095927, 4.621565)`、`(±1.629942, 2.095927, 4.621565)`，对应炮口 X4 (0/±18.375, 23.6283, 52.1009)。

## 颜色重映射

- 蓝色系 → 黑 `(0.08, 0.08, 0.08)`
- 占比最大的浅灰面（0.949）→ 红 `(0.75, 0.10, 0.10)`
- 其余 29 色保留原色，全部量化进图集；面颜色来自 X4 OBJ 的顶点色。

## 在游戏中使用

- 资产缓存按修改时间监视，改文件后重新载入世界/定义即可热更新；必要时重启客户端。
- 武器参数在定义 JSON 内（`firepointCount: 3`、`weaponType: energy`、`energyPerTick: 30`、`laserRadius: 0.4`），可按需调整。

## xir_heavy_triple_turret weapon configuration (2026-12-09)

Display name: xir_heavy_triple_turret. Existing folder/id/componentId remain stable for installed references.
Turret OBJ meshes, material atlas, bone transforms and all three muzzle positions are preserved.
Projectile speed: 800 blocks/s; explosion radius: 5; penetration duration: 0.005 s (4 blocks at 800 blocks/s).
Three firepoints, interval 20 ticks (1 s), cooldown 100 ticks (5 s).
Rotation limit: 0.703125 degrees/tick, matching heavy_electromagnet_turret PI/256 radians/tick.
Projectile diameter: 0.286633 blocks, matched to the narrow muzzle cross-section. Red OBJ bolt scale: 1.1943041667.
Dedicated Photon FX: xir_heavy_triple/red_wake_800_2s. Maximum retained path length 800 blocks; segment lifetime 2 s with age fade.
Requires AeroIE 1.1.42 for the independent 800-block history cap. Projectile lifetime remains 60 ticks (3 s).

## Conservative OBJ cleanup (2026-12-10)

The deployed OBJ parts were processed offline with Blender 5.3 and `tools/optimize_xir_obj.py`. The pass removes zero-area and exact duplicate faces, welds identical position/UV/normal/material vertices, and dissolves only material/normal-delimited planar edges. It preserves the existing OBJ part split, atlas UVs, material names, bounds, bone pivots and firepoints.

| Part | Before | After | Reduction |
| --- | ---: | ---: | ---: |
| base | 16,768 triangles | 16,638 triangles | 0.8% |
| turret | 181,564 triangles | 167,923 triangles | 7.5% |
| gun | 27,732 triangles | 27,209 triangles | 1.9% |
| **total** | **226,064** | **211,770** | **6.3%** |

The report is in `obj_optimization_report.json`; the original files are archived in the VSIE deployment backup. No Java or runtime behavior was changed.
