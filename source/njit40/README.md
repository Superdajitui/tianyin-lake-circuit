# 江宁校区 V40 · 南桥、校园路网和材质

[在线校园](https://superdajitui.github.io/tianyin-lake-circuit/?v=40) · [资源清单](../../assets/campus-v40/manifest.json) · [上版建模说明](../njit39/README.md)

## 下载和运行

在完整仓库的根目录运行以下命令。第一条只依赖 Python 标准库，会校验 147 个分块并还原独立的 NJIT-40.glb。第二条用于启动本地预览，打开 [localhost](http://127.0.0.1:8000/) 即可。网页直接使用压缩分块，不需要另行传输还原后的模型。

```sh
python source/njit40/unpack.py
python -m http.server 8000 --bind 127.0.0.1
```

GLB 共 121,230,568 字节，存储 2,128,214 个三角面。保留 EXT_mesh_gpu_instancing，完整展开有 5,892,234 个三角面，包括 4,907 棵树、20,209 个窗洞模块和 97 组屋顶设备。浏览器会按视点切换精度。校园模型包合计 46,049,692 字节，另有玻璃反射环境、脚本等资源。

## 模型和坐标

Blender 中 X 向东，Y 向北，Z 向上，单位为米。网页 Y 向上，校园平移到 (49, 0, 265)。该版本以原模型为基准，桥梁结构、路形、植被、岸坡和表面纹理均为可视化模拟，未经现场测量。

- [道路剖分](survey.py) 复核 484 个候选节点，其中 10 个双向变宽点用平滑插值，64 个不同车宽的分岔用合并轮廓和圆角，南桥两端的支路单独移出桥面。候选点包含被宽路包住的短支线。步行广场保持原先的车道删除范围。已用统一路缘替代 CY_Yingtian_ivory 和 CY_Boundary_concrete。路面、标线、井盖等共用三角边。以路面基准计，沥青高 32 毫米，步道高 158 毫米，缘石顶高 184 毫米。
- [南桥](bridge.py) 的机动车道和两侧步道属于 Campus_Roads。西端 X 为 −48，东端 X 为 28。桥头、引道、桥面采用[同一纵断面](datum.py)。桥身、支座、12 根桥墩、河床、灯柱、金属栏杆和端柱位于 Campus_Bridges。湖堤路是填筑道路，楼间连廊在各自楼层衔接。
- [地面分区](land.py) 保留地形基准，分开草地、广场、运动场、河岸和水面。植被和建筑复用原有位置。[烘焙](finish.py) 生成周期细节，[标识图集](sheets.py) 按源文字重排。[材质](surfaces.py) 以米为单位投影，保留树皮、枝叶和标识的专用 UV。63 张 PNG 为 1024 或 2048 像素边长。标识使用独立图集，文字密度随标牌尺寸而异。
- [加载器](../../campus-v40.mjs) 校验单块与完整模型，以 sRGB 读取颜色，按线性数据读取法线与粗糙度。启用重复平铺、三线性缩小和线性放大，桌面各向异性上限 16，移动端上限 8，均受设备限制。仅合并纹理兼容的静态物体。驾驶时按可见范围筛选索引，退出时恢复全量。[季节着色器](../../climate-shaders.mjs) 处理路面湿润、积雪和植被颜色。极慢的前台渲染连续丢帧时，[驾驶循环](../../race-njit.mjs) 保留有上限的物理更新，页面隐藏、暂停及复位仍清除计时。

## 从工程重建

按 [V39 说明](../njit39/README.md) 准备原工程 NJIT-39.blend、NJIT-34.glb 以及 build39。保留旧版备份。下列外部 Python 脚本从仓库根目录逐个运行，依赖与 V39 相同。在 Blender 5.3.1 独立会话中打开旧版工程，使用 Blender MCP 的 execute_blender_code 通过 runpy.run_path 依次执行标为 Blender 的脚本。下列脚本均在 source/njit40。

1. Blender 执行 inspect40.py 和 spans.py。外部执行 audit39.py。检查 build40 中的 junctions.csv、material-issues.csv 和 bridge39.csv。
2. 将 build39 下的 accepted.json、probe.jpg、Shoot.png 以及 Asphalt、Sidewalk、Curb、Bark、Cast、Brick、Zinc 对应的 Color、ORM、Normal PNG 复制到 build40。外部执行 survey.py、land.py、finish.py、lettering.py 和 sheets.py。排字需要微软雅黑粗体或 Noto Sans CJK。
3. Blender 执行 model.py、surfaces.py、inspect40.py、spans.py、checks.py 和 review.py。运行 gallery.py 可补充连廊和湖堤侧视。复看图像与桥头测量记录，确认后执行 export.py，另存 NJIT-40.blend 和 NJIT-40.glb。外部执行 pack.py 生成网页资源。
4. 用以下命令复核还原、通道、路面、树干净空与驾驶模式。浏览器测试需要 playwright-core 和 Chromium，Windows 下使用 Edge。mobile 表示模拟移动视口与触控。指定 SHOTS 可保存截图。

```sh
python source/njit40/channels.py
python source/njit40/pavement.py
python source/njit40/junction_audit.py
python source/njit40/plant_audit.py
python source/njit40/audit.py
node source/njit34/lap.mjs
node source/njit40/browser.cjs
node source/njit40/browser.cjs mobile
node source/njit40/weather.cjs
node source/njit40/weather.cjs mobile
node source/njit40/depth.cjs
```

