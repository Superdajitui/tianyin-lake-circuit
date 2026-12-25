# 江宁校区 V32

[在线查看体育中心](https://superdajitui.github.io/tianyin-lake-circuit/?v=32&spot=gymfront) · [教学中轴](https://superdajitui.github.io/tianyin-lake-circuit/?v=32&spot=classaxis) · [南馆中庭](https://superdajitui.github.io/tianyin-lake-circuit/?v=32&spot=southcourt)

这一版沿用 V31 的教学中轴位置、东西馆布局、体育中心主副馆、至行苑光伏屋面、文理楼和道路高差。模型采用局部米制坐标，X 向东、Y 向北、Z 向上。原点为东经 118.877°、北纬 31.9248°。[校园轮廓和道路](../../assets/campus23.json)使用 [© OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)的数据，遵循 ODbL 1.0。立面、台阶、廊道、树木、遮挡处和高程按实拍及地图估算。仓库不包含实拍原片和卫星底图。

## 定位与校对

网页在「校园地标」下提供 103 个位置。Blender 预设 106 个机位，打开工程后从第 91 帧开始。第 21 和 56 帧为同机位日景与夜景。可在时间轴切换帧号，按小键盘 0 进入相机视图。

| 帧号 | 网页定位参数 spot | 核对内容 |
| --- | --- | --- |
| 91、92 | gymfront、gymturn | 体育中心大阶梯偏东，接入东侧露台。左侧灰墙、金属格栅、局部挑台及广场铺装调整。 |
| 93、94 | classaxis、classtower | 依据 DSC_2604 和 DSC_2605 调整六座端塔，红墙朝向南北，窄窗与方孔侧墙朝向中轴。 |
| 95、96 | classwalk、bellopen | 教学楼内侧步道降至二层，外侧四层楼翼保留。钟亭下部拆除门窗和围护墙，保留后方上行台阶。 |
| 97、106 | training、trainingback | 工程训练中心东西两侧六段地面通廊只设立柱、梁和屋顶。 |
| 98 | northstair | 萃园一食堂南立面向外延伸，补齐外梯后侧和上层体量，留下外柱和梯口。 |
| 99 | energy | 09 号楼入口转至朝 08 号楼一侧的长立面。 |
| 100、101 | northcourt、eastcourt | 北区和东区宿舍连接体内侧补齐两列开间和栏杆，门牌与大门仅在外侧。 |
| 102、103、105 | southstair、southwalk、southcourt | 南馆中央向下通往中庭，两侧为一层敞廊和屋顶。 |
| 104 | bayfront | 临湖门廊补圆柱、檐下格栅和踏步收边。 |

## 还原工程

在仓库根目录执行下列命令。还原脚本使用标准库，校验分块长度和 GLB 的 SHA-256。第二条命令在空白 Blender 进程中重新导入模型，核验导出几何并保存带贴图和机位的工程。请将已有的手工修改另存，避免覆盖同名工程。

```sh
python source/njit32/unpack.py
blender --background --factory-startup --python-exit-code 1 -P source/njit32/audit_blender.py
```

如需修改参数并重新生成，在相邻目录保留 `njit24` 至 `njit28` 和 `njit30`。构建环境使用 Blender 5.3.1、Pillow、Shapely 2.1、SciPy、NumPy 及中文字体。让 Blender 的 Python 能导入这些库，先执行下列命令，再运行上面的审计脚本。不同字体和依赖版本可能导致导出结果不同。

```sh
blender --background --factory-startup --python-exit-code 1 -P source/njit32/build32.py
```

## 检查范围

- `audit_blender.py` 对 GLB 中的实际网格做射线检测，核对踏步、标高、桥下净空、入口位置、庭院及宿舍两侧开间。道路检查覆盖 147 条中心线，另有 165 个桥下水道采样点。拍摄角度、树木遮挡和无法量测的部位仍有误差。
- 网页回归使用 Node.js、playwright-core 和 Edge。运行 `node source/njit32/qa.cjs full` 和 `node source/njit32/qa.cjs mobile`。测试覆盖地标、绘制顺序切换、缩放、拖动、驾驶加速、返回校园、设备检测和直达链接。手机测试使用 412 × 860 的触摸模拟视口。

