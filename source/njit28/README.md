# 南京工程学院江宁校区 · V28

[网页校园](https://superdajitui.github.io/tianyin-lake-circuit/?v=28) 和 Blender 工程共用一份 [GLB 数据](../../assets/campus-v28/manifest.json)，包含 990 个网格、1,112,175 个三角面。网页有 57 个地标视角，Blender 内有 46 台相机。校园浏览不包含人车。驾驶场景沿用独立的赛道与碰撞数据。

## 实拍与模型对应关系

用上北下南的卫星截图判断位置和朝向，再按连续照片里立面的转折、窗带、柱列、檐口和台阶判断入口。在 Blender 中按小键盘 0 进入相机视图，跳转到表中的帧可检查相应部位。网页的「校园地标」可切换到对应视角。

| 帧 | 部位 | 本次调整 |
| --- | --- | --- |
| 36、40、41 | [图书馆西南](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=stacks)、[东北](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=libne)、[西北](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=libnw) | 三座独立大楼梯，分别对应有竖向窗格的正门、红色中门和两处悬挑花格窗之间的入口。每座在模型中分成两段，各 16 级，平台和侧墙单独建模。 |
| 42 | [图书馆东南临湖面](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=libse) | 玻璃幕墙下的低入口，广场外接五级浅台阶。两侧花格窗一高一低。四面参照 DSC_2688 至 DSC_2723 共 36 张实拍。 |
| 39、24 | 萃园一食堂、二食堂 | 一食堂楼梯移入南侧柱廊，沿墙向西上楼。二食堂入口设在南面看过去左手的西侧转角。 |
| 22 | [北 12](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=north12) | 底层有顶连廊接通楼间空隙，增补朝院落的门架、凹阳台、山墙及绿地。 |
| 25、26 | [润园一食堂](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=runone)、[二食堂](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=runtwo) | 一食堂西北角入口靠玻璃电梯，二食堂西南角设折角石阶、雨棚、黄色开孔墙和橙色楼梯塔。参照 DSC_2534 至 DSC_2538 及商街方向的实拍。 |
| 28 | [门诊部](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=clinic) | 西侧平台的门厅内退，北端通过斜坡连到低处的停车区。 |
| 31、33 | [文理楼](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=wenli)、基础实验中心 | 文理楼楼梯和地下车道移至北侧，从道路望去左边上楼、右边下地库。基础实验中心前改为平接。 |
| 21 | 学海苑 | 只在教学区中轴设置一座深色构架和悬钟。 |
| 18、43 | 北田径场西看台 | 南侧保留上行坡道。[北端红砖坡道](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=monitor)由广场下行至体质监测中心，门头、玻璃及百叶朝北。 |
| 20、44 | [南馆桥下](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=underbridge) | 从地形和铺装数据移除桥下旧路及路肩，桥面独立，桥下为水道。 |
| 45、46 | [5 号门湖畔路口](https://superdajitui.github.io/tianyin-lake-circuit/?v=28&spot=eastroads)、润园宿舍支路 | 合并交叉路面再铺设沥青，防止路缘和草带遮住支路，衔接校门内外车道。 |

## 地形与检查

模型使用局部米制坐标，原点为东经 118.877°、北纬 31.9248°，X 向东、Y 向北、Z 向上。道路和校园轮廓使用 [campus23.json](../../assets/campus23.json)，地图数据来自 [© OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，按 ODbL 1.0 提供。高程、构件尺寸、台阶级数和遮挡部分按照片及地图比例估算，视角为近似机位，未做现场测绘。仓库不含实拍原片、卫星截图或私人路径。

- `roads28.py` 对 146 条道路中心线两端附近进行路面颜色抽样，跳过独立绘制的路段和保护区。在合并铺装前有 103 个异常采样点，合并后为 0。该数值统计采样点，同一路口可能有多个点。另检验桥下 165 个水道采样点。
- `audit_blender.py` 重新导入导出的 GLB，逐级检查三座图书馆大楼梯，并检测连廊、各入口、两端桥头、看台和地下车道。12 组高差检查使用导入后网格上的射线交点。模型里的门诊平台高于前院约 1.98 米，西看台北广场至监测中心门前的坡面下降约 1.49 米。
- 五座校门和约 5.12 公里的外围闭合道路继续保留。其他视角见场景自定义属性 `camera_help`。

## 还原与构建

1. 在仓库根目录运行 `python source/njit28/unpack.py`。脚本仅使用标准库，依次校验分块大小、解压长度和 SHA-256，生成 `NJIT-28.glb`。
2. 在独立的空白 Blender 5.3.1 会话运行 `source/njit28/audit_blender.py`，导入网格、检查高程、整理集合并打包贴图，生成 `NJIT-28.blend`。脚本会写入同名文件，已有手工修改请先另存。
3. 若要从建模参数生成，保留相邻的 `njit24` 到 `njit27` 目录，准备 Pillow、Shapely 2.1、SciPy、兼容版本的 NumPy 和微软雅黑粗体或 Noto Sans CJK。先在新会话运行 `build28.py`，再运行 `audit_blender.py`。不同字体及依赖版本可能影响导出结果。
4. 安装 Node.js、playwright-core 和 Edge，在仓库根目录执行 `node source/njit28/qa.cjs full` 与 `node source/njit28/qa.cjs mobile`。检查内容包括地标切换、反转绘制顺序时的画面差异、平移缩放、驾驶加速、返回浏览、旧链接和资源检测。移动端采用 412 × 860 的触摸模拟视口。

