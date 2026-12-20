# 天印湖街道赛 · V12
[在线试玩](https://superdajitui.github.io/tianyin-lake-circuit/)

南京工程学院江宁校区道路概念。用户提供标注用于选线，未打包卫星截图。比例由图上两处校门控制点粗估，中心线约 3.6 km；道路宽度、建筑高度与地面高差未测绘。仅供虚拟驾驶，不用于施工或赛道认证。

- 驾驶：WASD / 方向键或触控；S / ↓ 停住后继续按可倒车；R 复位；C 切换常用视角。
- 视角：追车、车载、俯瞰、T10。俯瞰可拖动和滚轮缩放；T10 是查看模式，不会改变车的位置。
- T10 保留三角岛下沿与东沿。每圈经过三个检查点后才计入成绩；复位清空当前场次。
- 仓库根目录是完整静态站点，无后端。可用 GitHub Pages 发布，也可在本地运行 `python3 -m http.server 8000`。
- `source/Tianyin-T10.sculta` 是 Sculta 0.4.7 可编辑网格源。导出：`sculta eval --strict --scene --out route-v07.glb source/Tianyin-T10.sculta`。模型是米制，GLB 为 Y-up。
- `assets/track.json` 包含封闭中心线、三个赛段和 T10 索引；`drive.mjs` 是物理与计时模块。`assets/route-v07.glb` 可导入 Blender。
- WebGL 不可用时切换平面驾驶视图。Three.js 的 MIT 许可在 `vendor/LICENSE-three.txt`。

试玩建议：第一次可以切到「T10」视角先看三角环岛的走线；手机上可横屏驾驶。

## V12 正式版

[赛道和校园近景](https://superdajitui.github.io/tianyin-lake-circuit/campus.html)

- 先看 22 秒无声赛道介绍，再选「自由浏览校园」或「驶上赛道」；可以跳过或重播。浏览页可一键查看校外白模。
- 校园、周边建筑、两处圆形岛边、V07 三角 T10 与新款小型方程式赛车整合。保留 3.61 km 闭环路线、实际赛道路面边界、围栏与 V11 计时和触感。
- 用 Blender 复核接缝、围栏、路面与外部白模；细化赛道路面与路侧识别。基本场景可先驾驶，视觉加强会分段载入。无 WebGL 时自动切换平面；低性能设备可加 ?lite=1 选用轻量模式。
- 校园道路与周边白模仅用于模拟；部分楼高和道路尺寸为估计。未发布原卫星照片或原地图快照。

## 数据与许可

- 高程来源：[Copernicus DEM GLO‑30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)。仅将经平滑的高程用作开阔绿地的概念起伏；未公开原始高程文件、原始卫星截图或现场测绘数据。
- Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
- The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
- 开放地图校准：[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。教学楼立面参考[南京工程学院校园风光](https://www.njit.edu.cn/info/1033/23483.htm)，未嵌入照片。
- 预览渲染的 CC0 材质来自 [Poly Haven](https://polyhaven.com/) 和 [ambientCG](https://ambientcg.com/)。Three.js 及附带第三方解码器的署名随各源文件保留。网格以 [meshoptimizer](https://github.com/zeux/meshoptimizer) 压缩。


进入网页后，左下角会提示视觉场景加载进度；下载期间可先开车。
