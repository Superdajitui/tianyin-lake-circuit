# 天印湖街道赛 · T10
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
