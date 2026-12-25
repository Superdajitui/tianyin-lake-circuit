# 天印湖街道赛 · 校园 V32

[在线试玩](https://superdajitui.github.io/tianyin-lake-circuit/?v=32) · [体育中心](https://superdajitui.github.io/tianyin-lake-circuit/?v=32&spot=gymfront) · [学海苑中轴](https://superdajitui.github.io/tianyin-lake-circuit/?v=32&spot=classaxis) · [钟亭](https://superdajitui.github.io/tianyin-lake-circuit/?v=32&spot=bellopen) · [工程训练中心](https://superdajitui.github.io/tianyin-lake-circuit/?v=32&spot=training) · [北区一食堂](https://superdajitui.github.io/tianyin-lake-circuit/?v=32&spot=northstair) · [能源与动力工程学院](https://superdajitui.github.io/tianyin-lake-circuit/?v=32&spot=energy) · [北区宿舍](https://superdajitui.github.io/tianyin-lake-circuit/?v=32&spot=northcourt) · [东区宿舍](https://superdajitui.github.io/tianyin-lake-circuit/?v=32&spot=eastcourt) · [南馆](https://superdajitui.github.io/tianyin-lake-circuit/?v=32&spot=southstair)

选择「自由浏览校园」，打开「校园地标」可切换 103 个视角。前 16 个集中在本次按实拍校对的区域。鼠标左键拖动旋转，右键拖动平移，滚轮缩放。触屏支持单指旋转和双指移动、缩放。

- V32 调整体育中心入口和东侧露台、学海苑端塔与二层步道、钟亭下方净空、工程训练中心地面通廊、萃园一食堂外梯、09 号楼侧门、两区宿舍内院和南馆三处通道。保留 V31 的光伏屋面、文理楼、主副馆和校园高差。[机位索引和 Blender 工程还原方法](source/njit32/README.md)。
- V28 按环拍重建图书馆西南、东北、西北三处大楼梯和东南临湖入口，修正萃园、润园四座食堂及校门诊部入口，补齐北 12 连廊。文理楼楼梯和地下车道移至北侧，基础实验中心撤去多余台阶，学海苑中轴保留一座悬钟构架。北田径场西看台北端改为下行坡道，清除南馆桥下旧路面，接通 5 号门湖畔路口等处的路面。查看[图书馆西北面](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=libnw) · [体质监测中心](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=monitor) · [5 号门湖畔路口](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=eastroads) · [建模记录和工程还原方法](source/njit28/README.md)。
- V27 依据实拍和上北下南的卫星截图细化教学区、图书馆、文理楼、设计楼、实验中心、行政楼、宿舍与商街，重建南馆小桥、门诊部台地和西看台北侧广场。体育中心主馆按最新底图斜向布置，大台阶朝南侧广场，具体朝向为西南。模型保留 1 至 5 号门及外围路。地形高差、遮挡处和建筑尺寸按照片估算。[地形检查和 Blender 工程还原方法](source/njit27/README.md)。
- V26 把映天路西侧阶梯园和东侧林园移到南段，清除重复园路及水上栈道。体育中心入口大台阶朝南。弧形挑棚和上坡通道位于北田径场的西看台。可直达[映天路南段双园](https://superdajitui.github.io/tianyin-lake-circuit/?v=26&spot=causeway) · [体育中心南入口](https://superdajitui.github.io/tianyin-lake-circuit/?v=26&spot=arena) · [西看台背坡](https://superdajitui.github.io/tianyin-lake-circuit/?v=26&spot=backstand) · [看台座席](https://superdajitui.github.io/tianyin-lake-circuit/?v=26&spot=stands)。建模说明和文件还原方法见 [V26 建模记录](source/njit26/README.md)。
- V25 重建萃园生活区、学海苑及学海湾，细化图书馆、体育中心、设计楼和湖堤，并加入 1 至 5 号门、围墙与约 5.12 公里的环校道路。浏览模型去除了人车。模型来源、推定范围与 Blender 工程还原方法见 [V25 建模记录](source/njit25/README.md)。
- 选择「驶上赛道」进入独立的驾驶场景。赛道、赛车、计时与碰撞保持原有设置。点「更多」中的「自由浏览」可返回校园。
- 在仓库根目录运行 `python -m http.server 8000 --bind 127.0.0.1`，打开 [本地试玩](http://127.0.0.1:8000/)。加载失败可重试，也可打开[设备检测](https://superdajitui.github.io/tianyin-lake-circuit/check-v21.html?v=32)检查 WebGL 2 和本站资源。
- `assets/campus23.json` 为 [© OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright) 的派生数据，按 ODbL 1.0 提供。校界来自 [way 467542562](https://www.openstreetmap.org/way/467542562)。局部原点 118.877°E、31.9248°N，坐标为向东、向北的米数。
- 对照用户提供的卫星截图和 Esri World Imagery 核对布局。东湖岸线为近似轮廓，楼高、立面、植被和球场细节含模拟成分。校园高程只用于模拟，未做实地测绘。仓库不含卫星底图。

## 历史版本说明

## 天印湖街道赛 · V21
[在线试玩](https://superdajitui.github.io/tianyin-lake-circuit/)

南京工程学院江宁校区道路概念。用户提供标注用于选线，未打包卫星截图。比例由图上两处校门控制点粗估，中心线约 3.6 km；道路宽度、建筑高度与地面高差未测绘。仅供虚拟驾驶，不用于施工或赛道认证。

- 驾驶：WASD / 方向键或触控；移动端左杆左右转向，右杆上推油门、下拉刹车；S / ↓ 或下拉右杆停住后继续保持可倒车；R 复位；C 在追车和车载之间切换。
- 视角：驾驶时只有追车、车载两种视角；退出驾驶后可自由查看校园。触屏右划向右转，双指捏合缩放，双指同向拖动时画面跟随手势。鼠标拖动和滚轮操作保留。
- 手柄：浏览器按 [W3C 标准布局](https://www.w3.org/TR/gamepad/#remapping) 识别；连接后在页面按一下手柄键。左摇杆或十字键转向，RT/R2 加速，LT/L2 刹车，断开后回到零输入。连接后的「手柄检测」会暂停赛车，对照摇杆和扳机的原始值、游戏输入；8% 方向中位和 2% 扳机抖动过滤之外是 1:1 映射。
- 每圈经过三个检查点后才计入成绩；复位清空当前场次。
- 仓库根目录是完整静态站点，无后端。可用 GitHub Pages 发布，也可在本地运行 `python3 -m http.server 8000`。
- `source/Tianyin-T10.sculta` 是 Sculta 0.4.7 可编辑网格源。导出：`sculta eval --strict --scene --out route-v07.glb source/Tianyin-T10.sculta`。模型是米制，GLB 为 Y-up。
- `assets/track-v16/course-v16.json` 是现用闭环中心线和计时线，`assets/track-v16/fence-faces-v16.json` 须与之成对发布；`drive.mjs` 是物理与计时模块。`assets/route-v07.glb` 可导入 Blender。
- 驾驶使用 WebGL 3D；加载失败会保留重试。Three.js 的 MIT 许可在 `vendor/LICENSE-three.txt`。

试玩建议：可用「俯瞰」查看完整走线；手机和平板支持横竖屏触控驾驶。

## V21 更新

- 完整场景和赛车全部加载后才播放 22 秒无声赛道介绍，再选「自由浏览校园」或「驶上赛道」；可以跳过或重播。浏览页可一键查看校外白模。
- 保留 3.61 km 闭环线路、原围栏和驾驶计时，取消连续边线，按 GLB 车身和四轮轮廓与围栏内缘碰撞；起终点标记保留。
- 手机和平板分层放置方向键、脚踏、模式切换与复位，按住脚踏时禁用网页文字选择。
- 用 Blender 重整赛道路面、图书馆西南环岛与林冠，按标注重做两处坡段。首帧准备完成前锁定驾驶和浏览入口。资源缺失时可重试。
- 校园道路与周边白模仅用于模拟；部分楼高和道路尺寸为估计。未发布原卫星照片或原地图快照。

- 赛车采用木瓜橙与碳黑涂装，纵向加减速由 [Cannon-es 0.20.0](https://github.com/pmndrs/cannon-es/releases/tag/v0.20.0) 固定步长刚体求解，按车重、轮端功率、轮胎抓地、风阻、下压力和坡道计算。贴墙检测仍按赛车轮廓。图书馆环岛按标注换成独立的约 90° 右转、圆岛下半圈和右上方出口；需要提前制动。
- 三段计时以正式 S1/S2/S3 线为准。紫色代表本设备最快，绿色代表本轮个人最快，黄色代表较慢。颜色参考 [F1 官方术语表](https://www.formula1.com/en/latest/article/f1-glossary-p-t.GBhLQtpeu9b8LrK5VM0F1)。未接入在线排行榜。
- 地形按 OpenStreetMap 路网的水平位置对齐，以公开 Copernicus DEM GLO‑30（N31E118）约束大地形，按用户标注重现两处坡向。校园道路高程与坡度经过建模，仅供驾驶模拟。

- 按 OSM 与卫星参照修整北区球场和道路：移除方形占位建筑，重建六片篮球场与低层配套楼，清理操场及赛道的草地交叠，增加沿道路的树木和步道。
- 双摇杆轴位量线性映射，松手回中，可同时转向和加减速。右侧油门/刹车的纵向可用行程加长；保留车轮打滑限制，调高模拟制动抓地以缩短全刹停车距离。验证输入：`node source/qa-joysticks-v18.mjs`。
- 侧擦护栏时按接触角度消减碰撞速度，并保留沿墙方向的移动；正撞会明显减速，车体和四轮仍按实际模型轮廓检测。回归测试：`node source/qa-contact-v17.mjs`。
- 原创 V6 混动风格引擎音按转速、油门和换挡变化，弱化高频哨声，不使用转播音轨。声学方向参考 [2026 动力单元介绍](https://www.formula1.com/en/latest/article/2026-regulations-explained-all-you-need-to-know-about-f1s-new-power-units.14jfv7a36905uDJDdNyfQd.html) 和 [诺里斯圣保罗官方车载](https://www.formula1.com/en/video/onboard-norris-2026-pirelli-pole-position-award-lap-at-the-sao-paulo-grand-prix.1881240013983963969)。

- 对照卫星图与 OpenStreetMap 重建润园运动区（14 个篮球场、12 个排球场、3 个网球场）和门诊部轮廓，补步道与林带；保持原赛道几何和碰撞边界。
- 首次加载时并行准备赛道与 3D 场景；基础校园与绿化只下载当前可见几何，旧版覆盖节点保留为隐藏锚点。

- 3D 场景分块用版本化传输包、校验和、局部重试，并保留独立的旧分块作为备用；浏览器原生 gzip 解码失败时使用 JavaScript 解码。维护时可用 `python source/reframe-3d-v20.py` 从已有 GLB 分块重建传输包。

- V21 启动兼容：不要求浏览器支持导入映射，兼容旧的 JavaScript 接口。优先原生网格解码；WebAssembly 不可用时由 [Meshoptimizer MIT 参考解码器 v1.0](https://github.com/zeux/meshoptimizer/blob/v1.0/js/meshopt_decoder_reference.js) 接替。已校验和成功解包的资源会保存在浏览器缓存（支持时），下次重开优先复用。


## 数据与许可

- 高程来源：[Copernicus DEM GLO‑30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)。仅将经平滑的高程用作开阔绿地的概念起伏；未公开原始高程文件、原始卫星截图或现场测绘数据。
- Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
- The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
- 开放地图校准：[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。教学楼立面参考[南京工程学院校园风光](https://www.njit.edu.cn/info/1033/23483.htm)，未嵌入照片。
- 预览渲染的 CC0 材质来自 [Poly Haven](https://polyhaven.com/) 和 [ambientCG](https://ambientcg.com/)。Three.js、Cannon-es 和附带第三方解码器的许可证随库保留。网格以 [meshoptimizer](https://github.com/zeux/meshoptimizer) 压缩。



