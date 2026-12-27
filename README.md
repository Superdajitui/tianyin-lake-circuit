# 南京工程学院 · 江宁校区三维导览

[进入校园](https://superdajitui.github.io/tianyin-lake-circuit/?v=36) · [观看赛道讲解](https://superdajitui.github.io/tianyin-lake-circuit/assets/guide-v36/tianyin.mp4) · [设备检测](https://superdajitui.github.io/tianyin-lake-circuit/check-v21.html?v=35)

首页展示学海湾与南馆。校园首帧就绪后，选择「自由浏览」或「天印湖街道赛」。两种模式共用同一份 V34 三维校园和天空。

## 自由浏览

从「校园地标」选择教学、生活、运动与湖畔的 16 个地点。每处只有一个全景机位。左键旋转，右键拖动平移，滚轮朝光标缩放。触屏支持单指旋转、双指平移和缩放。右侧按钮可查看全校或回到初始视角，点击左上角校名返回首页。

选择「至诚苑经管楼」可俯看两翼、中庭和连廊。后排四层楼体按卫星屋面轮廓补齐，进深估算约 16.8 米。可查看[经管楼渲染图](source/njit34/zhicheng.webp)或在 Blender 工程中打开第 114 帧。

## 天印湖街道赛

选择「天印湖街道赛」即可观看约 38 秒的[普通话赛道讲解](assets/guide-v36/tianyin.mp4)，配有中文字幕。点 S1、S2、S3 可跳到对应赛段，切到「赛道全图」可高亮路线，再点一次恢复全图。开启系统的减少动态效果设置后，点击播放键开始讲解。视频仅在进入赛道页后加载，赛车准备好就能直接出发。

单圈 3.685 公里，护栏间宽 11.24 至 13.70 米。弯道和路肩局部拓宽到原有绿地，方便选择不同的入弯和出弯线路。

- **北区**　从萃园向西发车，绕过北区宿舍，从西环路转入横街的左、右、左组合弯。
- **图书馆与学海湾**　经逸夫图书馆西侧，绕小环岛南半圈，从湖湾西岸进入北岸双弯，再沿东岸折返。
- **体育场**　沿三角岛南侧、东侧回头，向北进入东田径场南侧道路。沿场地东侧北上，走北侧低路，经 4 号门内的岔路向西南返回萃园。

选择「驶上赛道」开始。键盘用 WASD 或方向键驾驶，C 切换追车与车载视角，P 或 Esc 暂停，R 复位。手机左杆转向，右杆上推加速、下拉刹车。标准手柄支持左摇杆、方向键、左右扳机和暂停键。通过「更多 → 自由浏览」返回校园，撤下赛道、赛车及临时护栏。

## 本地运行与源码

在仓库根目录执行 `python -m http.server 8000 --bind 127.0.0.1`，打开 [本地校园](http://127.0.0.1:8000/)。需要支持 WebGL 2 的浏览器。

- [还原 NJIT-34.glb 和 NJIT-34.blend](source/njit34/README.md) 也介绍了经管楼建模、按需加载、路面高程、围栏碰撞与回归测试。
- [校园底模建模记录](source/njit33/README.md) 保留原始建筑与历史机位的核对方法。
- [建模和驾驶开发历史](https://github.com/Superdajitui/tianyin-lake-circuit/blob/c6018254e6120718534da86fd8e6e46bad6a0d48/README.md) 保留此前各次的调整说明。

## 数据与许可

- `assets/campus23.json` 为 [© OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright) 的派生数据，按 ODbL 1.0 提供。校界来自 [way 467542562](https://www.openstreetmap.org/way/467542562)。局部原点 118.877°E、31.9248°N，坐标为向东、向北的米数。
- 对照用户提供的卫星截图和 Esri World Imagery 核对布局。东湖岸线为近似轮廓，楼高、立面、植被和球场细节含模拟成分。校园高程只用于模拟，未做实地测绘。仓库不含卫星底图。
- `course-njit.json` 中心线基于上述校园道路派生，遵循 ODbL 1.0。路宽、高程与弯道过渡为游戏模拟设定。
- 视频开场使用 [F1 Tools Race Intro Video](https://f1tools.app/race-intro-video) 的 Circuit guide 自定义轮廓导出，背景建筑为生成示意。分段动画使用本项目的 2,006 个赛道采样点与校园地图，光点跟随解说进度。普通话旁白使用 Sound 合成。
- 高程来源：[Copernicus DEM GLO‑30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)。仅将经平滑的高程用作开阔绿地的概念起伏；未公开原始高程文件、原始卫星截图或现场测绘数据。
- Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
- The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
- 开放地图校准：[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。教学楼立面参考[南京工程学院校园风光](https://www.njit.edu.cn/info/1033/23483.htm)，未嵌入照片。
- 预览渲染的 CC0 材质来自 [Poly Haven](https://polyhaven.com/) 和 [ambientCG](https://ambientcg.com/)。Three.js、Cannon-es 和附带第三方解码器的许可证随库保留。网格以 [meshoptimizer](https://github.com/zeux/meshoptimizer) 压缩。
