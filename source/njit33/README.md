# 南京工程学院江宁校区 V33

[钟亭平台](https://superdajitui.github.io/tianyin-lake-circuit/?v=33&spot=bellrails) · [南馆中央连廊](https://superdajitui.github.io/tianyin-lake-circuit/?v=33&spot=southside) · [教学区俯视](https://superdajitui.github.io/tianyin-lake-circuit/?v=33&spot=hallplan) · [工程训练中心](https://superdajitui.github.io/tianyin-lake-circuit/?v=33&spot=trainingplan)

## 本次修改

| Blender 帧 | 网页参数 spot | 核对内容 |
| --- | --- | --- |
| 111 | bellrails | 楼梯顶端左右外沿的矮墙和双道钢栏转接到梯侧。靠楼梯的两个柱脚前清空，保留另一侧临空栏杆。 |
| 102、107 | southstair、southdown | 从一楼平台向北看二楼廊面，再从二楼向南俯看下行台阶。 |
| 108、109 | southside、southlink | 侧面查看桥下净空和楼梯落点，沿中央敞廊检查二楼门槛。东西两侧通道保留一层柱廊和屋顶。 |
| 110、113 | hallaxis、hallplan | 两侧长廊各向外平移约 2.75 米，门洞、支柱和桥面随动。红色端塔的门与同侧二层步道共线。 |
| 112、106 | trainingplan、trainingback | 后排三个院落的横向楼房均设四层，窗带与屋面连接两翼。前排带字的三段为单层敞廊。 |

网页提供 110 个地标视角，Blender 工程含 113 个相机机位，默认打开第 102 帧。第 21 和 56 帧分别为同一机位的日景和夜景。其余建筑的机位可查阅 [V32 索引](../njit32/README.md)。

模型采用东、北、上三个方向的局部米制坐标。南馆二层廊面标高约 7.31 米，临湖平台约 4.11 米，两者间设 20 级高差。东西馆长廊中心线横坐标分别为 10.25 米和 −41.25 米。工程训练中心后排楼体进深约 9.1 米。尺寸、高程、台阶数量和遮挡区域按照片与原有模型估算，未作实地测量。[校园轮廓与道路](../../assets/campus23.json)采用 [© OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)的数据，遵循 ODbL 1.0。仓库不含实拍原片和卫星底图。

## 还原工程

在仓库根目录运行下列命令。第一步用 Python 标准库校验分块、解压并检查 GLB 的 SHA-256。第二步在独立的 Blender 进程中导入 GLB，检查模型，保存带机位和贴图的 `NJIT-33.blend`。请预先另存同名工程中的手工编辑。

```sh
python source/njit33/unpack.py
blender --background --factory-startup --python-exit-code 1 -P source/njit33/audit_blender.py
```

如需重新建模，保留相邻的 `njit24` 至 `njit28`、`njit30` 和 `njit32` 目录。生成器优先加载本目录中的同名模块。构建环境使用 Blender 5.3.1、NumPy、Pillow、SciPy、Shapely 2.1 及中文字体。让 Blender 的 Python 可导入上述库，执行下列命令后再运行审计脚本。

```sh
blender --background --factory-startup --python-exit-code 1 -P source/njit33/build33.py
```

## 网页加载

校园清单给每块数据记录 SHA-256。支持 Web Crypto 和 Cache Storage 的浏览器可以复用已校验的分块。重试时重新校验本地数据，损坏的块单独下载，解压后仍会检查完整 GLB。校园与驾驶场景共用下载队列，3D 加载阶段连续 75 秒没有进展会提示超时，持续下载的总时限为 15 分钟。

## 检查

- `audit_blender.py` 对导入的几何做射线检测，检查踏步高差、桥下净空、门把手中心线、平台通行面与外沿栏杆、后排四层墙体和屋顶。路网检查包含 147 条车行道路及 165 个桥下水道采样点。
- 安装 Node.js 和 `playwright-core`，在 Windows 上使用 Edge 或在其他平台准备 Playwright Chromium。下列脚本会启动本地临时站点，遍历地标，检查渲染顺序、缩放平移、驾驶加速、返回浏览、直达链接和资源检测。

```sh
node source/njit33/qa.cjs full
node source/njit33/qa.cjs mobile
```
