# 江宁校区导览与街道赛

网页入口为 `index.html` 和 `mobile.html`，二者内容相同。校园模型由 `assets/campus-v33/` 的缓存分片和 `assets/campus-v34/` 的经管楼更新共同组成。首页图由校园实时场景渲染。校园加载保留分片缓存、校验、损坏重取、停滞超时、设备检测和错误报告。

## 还原校园工程

网页直接加载模型分片。需要独立的 GLB 和带机位、灯光及贴图的 Blender 工程时，在仓库根目录运行下列命令。保存前请先另存同名工程中的手工修改。还原 GLB 只需要 Python 标准库。

```sh
python source/njit34/unpack.py
blender --background --factory-startup --python-exit-code 1 -P source/njit33/audit_blender.py -- --njit34
```

生成的 `NJIT-34.blend` 打开后定位在第 114 帧。依据 Esri World Imagery 卫星图及 [OSM 经管楼轮廓](https://www.openstreetmap.org/way/467545635)，将至诚苑经管楼中庭的开口与西侧通道分别裁切，保留约 16.8 米进深的后排楼体。屋顶与相邻屋面衔接，前方保留两层连廊和上部格栅。层数沿用原楼体，尺寸和细部为模拟估算。审计程序在导入后的几何上检查屋顶、四层立面、连廊和侧向净空。

![至诚苑经管楼中庭与后排屋面](zhicheng.webp)

如需重新生成建筑更新，按[底模构建环境](../njit33/README.md)配置 Blender 的 Python 库，在仓库根目录执行下列命令。构建脚本依据原始模型预留的缓冲区容量校验更新范围，重新生成清单和 GLB。更换底模或改变网格容量时需同步调整打包。日常还原请使用上面的两条命令。

```sh
python source/njit33/unpack.py
blender --background --factory-startup --python-exit-code 1 -P source/njit34/build34.py
```

更新文件 `zhicheng.bin` 为 gzip 压缩的字节区间。每段依次存放小端无符号 32 位偏移量、长度和对应内容。浏览器复用 75 个原分片，另加载约 130 KB 的更新，在解压后的同一个缓冲区写入变动，校验整份 GLB 的 SHA-256 后再交给渲染器。屋面、外墙、勒脚、压顶、栏杆所在的五组几何和对应的模型头信息发生变化，地形、道路与其他建筑保留原始数据。

GitHub Pages 站点会同时取回最多四个底模分片，触屏设备最多三个。每片写入解压前的缓冲区后释放临时引用。主站下载失败时，支持 Web Crypto 的浏览器可以从同一仓库的固定提交重取对应分片。只有通过清单校验才会写入原缓存。备用分片不匹配时再从主站重新取回。该机制仅用于本站的校园模型，其他部署和本地运行都从各自的站点加载。

## 渲染与驾驶

- `app-njit.mjs` 管理加载、选择、浏览、赛道讲解和驾驶。浏览静止时不重复绘制。进入赛道讲解页后动态导入驾驶模块，载入新路线、原车和轮胎轮廓。两次进入共用同一组赛道对象。
- `scene-njit.mjs` 按 132 米网格合并相同照明参数的纯色几何，保留带纹理的建筑、地表和光伏材质。在两种模式下使用同一天空，近湖低机位复用 V33 水面反射。
- `layout-njit.mjs` 从 `course-njit.json` 还原中心线、宽度、左右护栏内缘和高程。每行依次是世界 X、路面 Y、世界 Z、护栏间半宽，单位为米。学校局部坐标向东为 E、向北为 N，网页中 X = E + 49、Z = 265 − N。两条碰撞线的绕向相反，法向均朝路外。
- `street-njit.mjs` 生成有纹理的赛道、路肩、护墙、防护网、制动距离牌、指向牌与发车格。弯道由相邻路段的切线和圆弧衔接。路面覆盖局部路肩，桥头、临水平台和路缘处按需抬高。临时隐藏与赛道冲突的整棵树，退出时恢复。
- `race-njit.mjs` 复用赛车、涂装、驾驶输入、引擎声、视角、车身和四轮碰撞、物理与计时模块。新路线单独保存分段纪录。

## 重建路线

仅运行网页无需 Blender。重建路线需准备原校园构建所用的 Python 环境，含 bpy、NumPy、SciPy、Shapely 2.1、Pillow 及中文字体。先还原 V34 GLB，再生成路线。

```sh
python source/njit34/unpack.py
python source/njit34/course.py
```

生成器重放 V33 道路分级和局部改线，从 147 条车行道路中串联首尾相接的路段。逐点检查路面范围、闭环、高程和两侧护栏的自交情况。校验 V34 GLB 后，按相同的地表三角形插值采样横断面。通过树木顶点范围标记临时净空，核对生成的植被与V34 GLB 匹配。

## 验证

```sh
node source/njit34/lap.mjs
node source/njit34/browser.cjs
node source/njit34/browser.cjs mobile
```

整圈测试使用正式驾驶求解器，通过油门、制动和转向输入跑完三个计时段，逐站检查车身净空和左右碰撞方向。浏览器测试使用 Node.js、playwright-core 和 Windows Edge 或 Playwright Chromium，覆盖地标、经管楼横竖屏取景、加载时机、切换、暂停、复位、视角、设备检查、损坏分片修复及赛道下载失败后的返回。设置 `SHOTS` 为本地目录可保存截图。设置 `WEB_ROOT` 为末尾带斜杠的站点地址可运行线上冒烟测试。
