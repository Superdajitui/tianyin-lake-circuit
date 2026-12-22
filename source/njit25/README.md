# 南京工程学院江宁校区 · V25

[校园总览](https://superdajitui.github.io/tianyin-lake-circuit/?v=25) · [学海湾](https://superdajitui.github.io/tianyin-lake-circuit/?v=25&spot=bay) · [萃园](https://superdajitui.github.io/tianyin-lake-circuit/?v=25&spot=plaza) · [天印湖](https://superdajitui.github.io/tianyin-lake-circuit/?v=25&spot=causeway)

## 模型范围

| 区域 | 建模内容 | 网页视角 |
| --- | --- | --- |
| 学海湾 | 向水面展开的两翼、中央门廊、玻璃顶层、分段台阶、双柱、低平台、垂柳与荷叶 | bay、terrace |
| 学海苑 | 三对红色楼梯塔、顶部透空框架、方窗、连廊、轴线及南端门厅 | teaching、courts |
| 萃园 | 一食堂、至馨苑综合服务楼、二层连廊、快递服务中心、广场、学海路人行横道 | plaza、crossing、zhixin、dining、gallery、parcel |
| 图书馆、艺设楼 | 图书馆上部深色挑檐、花格和四座格栅塔，设计楼悬挑玻璃端厅、斜撑与三角分格采光面 | library、stacks、design、art |
| 天健苑 | 体育中心入口大台阶、竖向金属格栅、弧形翼廊、坡道和体育场分段顶棚 | gym、arena、ribs、stadium |
| 天印湖 | 湖堤林荫路、两侧环形园路、台地、座椅和路灯 | causeway、promenade |
| 外围 | 1 至 5 号门、门房、围墙、丽泽路、弘景大道侧路及主线、善鉴路、日晖路 | gate1 至 gate5、ring |

在正式站 URL 后使用 `?v=25&spot=design` 等参数可直达地标。普通入口保留浏览及驾驶两种体验。浏览场景不放置行人、自行车或机动车。驾驶场景继续使用独立赛车、路线、计时和碰撞数据。

## 位置、资料与精度

- 校界取自 [OpenStreetMap way 467542562](https://www.openstreetmap.org/way/467542562)。局部原点为东经 118.877°、北纬 31.9248°，以米为单位，建模方向为东、北、上。底图为仓库内 [campus23.json](../../assets/campus23.json)，[© OpenStreetMap 贡献者，ODbL 1.0](https://www.openstreetmap.org/copyright)。
- [学校总平面图](https://www.njit.edu.cn/info/1043/22203.htm)及[地图附件](https://www.njit.edu.cn/__local/A/36/DF/A148C819C9428D35476C9615EB4_4D5B4A3F_131DCF.jpg)用于对照门号、校界和道路方位。另参考[三号门公告](https://www.njit.edu.cn/info/1043/24596.htm)、[五号门报到指引](https://soe.njit.edu.cn/xsfw/zcbdlc.htm)与[校方图文](https://www.njit.edu.cn/info/1042/14412.htm)。本版只建 1 至 5 号门，[另有公告的六号门](https://www.njit.edu.cn/info/1043/20589.htm)未纳入。
- 校外闭合线依次采用 OSM 92625463、92189335、580287038、423030543 的相接路段，长约 5.12 公里。长度只计算环校一圈。弘景大道另两条车行线独立保留。围墙两端在各门处收至校名墙。此环线仅供浏览。
- 楼体、街景和岸线参考现场照片、航拍和带比例尺的地图截图。建筑层高、背立面、门房、围墙样式、标识、树种及局部路宽均有推定。遮挡处按相邻构件补齐。场景用于校园导览和模拟，没有实测精度。未分发参考照片、车牌或卫星底图。
- 沿用 [V24 地形及其余建筑](../njit24/README.md)。路面、广场、草地共用高程。铺装和外围路面从地形分离，避免上下叠放。浏览器在湖面附近启用镜像相机，Blender 工程使用可反射的水面材质。普通 GLB 查看器显示基础水色。

## 文件与验证

[资源清单](../../assets/campus-v25/manifest.json)记录网页使用的 GLB 大小、SHA-256 和分块顺序。可在仓库根目录运行 `python source/njit25/unpack.py` 从网页资源还原完整的 `NJIT-25.glb`。该步骤只需要 Python 标准库。

使用 Blender 5.3.1 的空白工程运行 `audit_blender.py` 可检查文件、导入模型、整理集合、添加相机并保存 `NJIT-25.blend`。时间轴第 1 帧为校园总览，第 2 帧为学海湾，第 3 至 8 帧依次是萃园、图书馆、设计楼、体育中心、映天路和教学楼，第 9 至 13 帧是五座校门。切换相机视图可查看对应机位。

从参数重建使用独立的 Blender Python 环境，安装 Pillow、Shapely 2.1、SciPy 和兼容的 NumPy，准备微软雅黑粗体或 Noto Sans CJK 字体。先运行 `build25.py`，再在空白会话运行 `audit_blender.py`。重建将写入工程和模型资源目录。字体及库版本可能影响网格与分块，发布前需按新清单验证。

浏览器检查需要 Node.js、playwright-core 以及 Windows 上的 Edge。在仓库根目录执行 `node source/njit25/qa.cjs full` 和 `node source/njit25/qa.cjs mobile`。检查地标、正反绘制顺序差异、缩放平移、驾驶加速、返回浏览、旧参数处理、设备检测和直达链接。移动端使用 412 × 860 触摸视口模拟。
