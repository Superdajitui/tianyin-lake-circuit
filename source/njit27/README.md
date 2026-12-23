# 南京工程学院江宁校区 · V27

[网页校园](https://superdajitui.github.io/tianyin-lake-circuit/?v=27) 使用 [分块清单](../../assets/campus-v27/manifest.json) 中的同一份 GLB，共 1,070,327 个三角面、845 个网格。Blender 工程另有 47 个集合、38 个相机和日光，水面采用 Cycles 反射材质。网页提供 50 个地标视角。浏览校园时无行人和车辆，赛车沿用独立的路面、计时和碰撞数据。

## 对照实拍

- [天印湖映天路](https://superdajitui.github.io/tianyin-lake-circuit/?v=27&spot=causeway) 保留南段东西两园，撤掉重复圆环和水上栈道。[南馆小桥](https://superdajitui.github.io/tianyin-lake-circuit/?v=27&spot=bridge) 平面向北弯曲，纵向起拱。两端放坡过渡，桥下水面相通。南馆前保留弧形石阶、双柱和草岸。
- [天健苑体育中心](https://superdajitui.github.io/tianyin-lake-circuit/?v=27&spot=sportsplan) 按上北下南的地图将主副馆轴线转向东北至西南。主馆楼梯朝西南广场，折板立面朝向场地，副馆用上下连廊连接。[北田径场西看台](https://superdajitui.github.io/tianyin-lake-circuit/?v=27&spot=stands) 面向东侧跑道，弧形挑棚落在看台后部，双向坡道、上层平台和护栏在背面。北端设[砖铺广场](https://superdajitui.github.io/tianyin-lake-circuit/?v=27&spot=pavilion)与配楼。
- [学海苑](https://superdajitui.github.io/tianyin-lake-circuit/?v=27&spot=teaching) 增补红色塔楼、方孔、玻璃窗格、抬高的步道和[架空连廊](https://superdajitui.github.io/tianyin-lake-circuit/?v=27&spot=skywalk)。[图书馆](https://superdajitui.github.io/tianyin-lake-circuit/?v=27&spot=stacks) 分别处理前后入口、花格、玻璃和屋顶灯笼。完善[至美苑设计楼](https://superdajitui.github.io/tianyin-lake-circuit/?v=27&spot=design)、文理楼、商学院、信息楼、基础实验中心、工程实践区及临湖行政楼。
- 生活区包含[北区商街](https://superdajitui.github.io/tianyin-lake-circuit/?v=27&spot=nstreet)、[萃园十二幢](https://superdajitui.github.io/tianyin-lake-circuit/?v=27&spot=north12)、两区宿舍、萃园二食堂、润园一二食堂、[润园小吃街和水塘](https://superdajitui.github.io/tianyin-lake-circuit/?v=27&spot=shops)。门诊部增补入口台阶、挡墙、平台及东侧坡道。
- 沿用五座校门、围墙和约 5.12 公里的外围闭合道路。校门编号和道路资料见 [V26 资料记录](../njit26/README.md)。建模使用 [campus23.json](../../assets/campus23.json)，地图数据来自 [© OpenStreetMap 贡献者，ODbL 1.0](https://www.openstreetmap.org/copyright)。

## 地形与精度

采用局部米制坐标，原点为东经 118.877°、北纬 31.9248°。Blender 中 X 向东、Y 向北、Z 向上。高程采用相对基准。共享地形网格在平台附近保持目标标高，沿周围斜坡平滑接回原地面。楼梯独立建模，铺装和车道贴合地形。高差、构件尺寸、间距和遮挡面按照片、地图比例和相邻结构推定，用于视觉模拟。没有水准测量或激光点云，不能用于工程放样。仓库不发布实拍原片和卫星截图。

以下为模型取样结果。审计脚本会在重新导入的网格上向下投射射线，核对全部 10 组点，同时检查两端桥头 6 个测点、看台坡道和门诊部平台。

| 位置 | 相对高度变化 |
| --- | ---: |
| 门诊部前院至台地 | +1.98 m |
| 润园水塘步道至商街 | +1.81 m |
| 润园二食堂前路至食堂 | +1.22 m |
| 学海湾水边至南馆 | +3.07 m |
| 北区商街至服务楼 | +1.45 m |
| 学海苑入口至教学轴线 | +1.27 m |
| 基础实验中心路口至院内 | +1.62 m |
| 行政楼北侧至楼前 | +0.81 m |
| 北田径场至体育中心 | +2.41 m |
| 桥下水面至西岸 | +1.64 m |

## 还原和查看

在仓库根目录运行 `python source/njit27/unpack.py`，使用 Python 标准库按清单顺序合并、解压并校验 SHA-256，得到 `NJIT-27.glb`。在空白的 Blender 5.3.1 会话运行 `source/njit27/audit_blender.py`，脚本会导入 GLB、核对网格和材质、整理集合、打包贴图并保存根目录的 `NJIT-27.blend`。在已有同名文件的目录运行前请先备份自己的改动。

使用小键盘 0 进入相机视图，跳转至以下时间轴帧。场景属性 `camera_help` 中也有名单。

| 帧 | 视角 |
| --- | --- |
| 1 至 8 | 全校、学海湾、萃园、图书馆、设计楼、体育中心、映天路和公共教学组团 |
| 9 至 13 | 1 至 5 号门 |
| 14 至 19 | 映天路和体育公园俯视、跑道望主馆、西看台、背坡和全景 |
| 20 至 24 | 南馆小桥、学海苑连廊、萃园十二幢、北区商街和萃园二食堂 |
| 25 至 28 | 润园一食堂、二食堂、小吃街和门诊部 |
| 29 至 34 | 商学院、信息楼、文理楼、工程实践区、基础实验中心和行政楼 |
| 35 至 38 | 体育中心副馆连廊、图书馆入口、临水石阶和北田径场红砖广场 |

## 从参数生成和验证

保留相邻的 `njit24`、`njit25`、`njit26`，在独立 Blender Python 环境准备 Pillow、Shapely 2.1、SciPy、兼容的 NumPy 和微软雅黑粗体或 Noto Sans CJK。先在新会话执行 `build27.py`，再执行 `audit_blender.py`。不同的字体和库版本会影响导出，重新构建时以新清单为准。

安装 Node.js、playwright-core 和 Edge，在仓库根目录执行 `node source/njit27/qa.cjs full` 和 `node source/njit27/qa.cjs mobile`。分别检查桌面和 412 × 860 触摸模拟视口，覆盖地标、正反绘制顺序、平移缩放、驾驶加速、返回校园、旧链接和设备检测。
