# 江宁校区 V39 · 学海湾步行广场与建筑、树木细化

[在线浏览](https://superdajitui.github.io/tianyin-lake-circuit/?v=39) · [资源清单](../../assets/campus-v39/manifest.json) · [前版建模说明](../njit38/README.md)

## 现场与模型

本版在 V38 的模型坐标上工作。东、北、上为 Blender 的 X、Y、Z，单位为米。改造依据模型和用户标注，结构尺寸、树种、颜色为视觉模拟，未经现场测绘。建筑平面轮廓、湖岸与既有驾驶线路均保留。

- **学海湾**　[survey.py](survey.py) 从路面和路缘的多边形中扣除 X 为 −59.30 至 29.10、Y 为 114.70 至 130.10 的区域。[piazza.py](piazza.py) 沿地形三角边和台阶交线建立石铺广场，给行道树留出树池，覆盖旧地表烘焙的路影。驾驶模式仍有独立的临时赛道和护栏。
- **植被**　[植物索引](registry.py) 把旧批次中的树干、分枝和冠层对应到同一棵树。先用 [Blender 射线和近邻检查](overlap.py) 生成[逐棵清单](tree-issues.csv)。4,943 棵中删除车道内 8 棵、步道内 28 棵，另将 4 棵擦边树和 5 棵与建筑或雨棚冲突的树[就近移栽](relocations.json)。[grove.py](grove.py) 为保留的树复用五种枝干、叶簇模板，变换由实例保存。枝叶使用双面透明裁切，树皮和树叶保留独立材质。
- **建筑**　[structure.py](structure.py) 与 [landing.py](landing.py) 生成带窗洞侧壁、窗框、窗梃、窗台的 20,209 个开间，贴合原有 35 组立面。补充 97 套屋面设备、内压顶、入口吊杆雨棚与阶梯扶手。经管楼定制立面与已有专用幕墙继续使用。玻璃使用灰蓝色 PBR 和校内实景模型渲染的静态全景反射。基础与屋顶保留分层材质。新建网格按米建模，静态网格缩放为 1，实例的高宽与倾角由 EXT_mesh_gpu_instancing 保留。
- **网页**　[campus-v39.mjs](../../campus-v39.mjs) 校验分片、恢复增量模型并按距离切换窗洞和树冠精度。驾驶模式按所在区域选择路面索引。[scene-njit.mjs](../../scene-njit.mjs) 合批原有建筑，保留玻璃类别。[season-weather.mjs](../../season-weather.mjs) 更新照明、近景阴影范围和色板。[climate-shaders.mjs](../../climate-shaders.mjs) 仅对叶簇施加风动，保留透明空隙、季节颜色、湿润与积雪。[app-njit.mjs](../../app-njit.mjs) 切换入口，在持续慢帧时降低驾驶画面的渲染分辨率。

## 还原与运行

在完整仓库根目录执行以下命令。还原模型只需 Python 标准库。浏览器需要 WebGL 2，外部模型查看器需支持 EXT_mesh_gpu_instancing。

```sh
python source/njit39/unpack.py
python -m http.server 8000 --bind 127.0.0.1
```

打开[本地入口](http://127.0.0.1:8000/?v=39)。网站复用 V34 底模，另加载 46 个经校验的增量分片和玻璃反射图。增量压缩后为 14,376,048 字节，V38 为 9,461,396 字节。独立 NJIT-39.glb 内含全部模型材质，玻璃环境反射由网页提供。

| 版本 | 完整 GLB 字节 | 文件存储三角面 | 全部实例展开三角面 |
| --- | ---: | ---: | ---: |
| V38 | 77,373,676 | 2,027,099 | 3,371,663 |
| V39 | 74,735,044 | 1,830,880 | 5,594,900 |

## 从建模源文件重建

先备份原始工程。按 [V38](../njit38/README.md) 准备 NJIT-38.blend、NJIT-34.glb 与道路贴图。外部建模脚本使用 Python 3.11、bpy 4.3、NumPy、SciPy、Shapely 2.1、Pillow 及 V34 依赖。每个外部脚本在仓库根目录用独立进程执行。Blender 内使用 5.3.1 和 MCP 的 execute_blender_code，在同一会话内按顺序通过 `runpy.run_path(脚本绝对路径, run_name="__main__")` 执行脚本。

1. 在独立的 Blender 会话打开 NJIT-38.blend。运行 inspect_scene.py 和 before.py。外部执行 plants.py、registry.py。若本地没有对应版本的旧 GLB，索引脚本会从原分片重建读取。
2. 在 Blender 执行 overlap.py，先复核 build39/issues.csv。外部执行 survey.py、prepare.py、piazza.py 和 textures.py。将 build38 中 Asphalt、Curb、Sidewalk 各自的 Color、Normal、ORM 共九张 PNG 复制到 build39。缺失时用 source/njit38/materials.py 生成。
3. 在 Blender 执行 model.py、landing.py、grounding.py、overlap.py。检查 remaining.json 为空。运行 review.py 和 detail.py，复核俯视、广场、教学楼、树木和屋面。仅在重新生成叶簇贴图时先运行 foliage.py 更新已打包贴图。
4. 确认后运行 export.py，生成 NJIT-39.blend、NJIT-39.glb、增量分片和校验清单。将 build39/probe.jpg 复制到 assets/campus-v39/。如调整了旧植被顶点范围，需同步检查驾驶模式绿篱索引及下列净空测试。

## 自检

```sh
python source/njit39/plant_audit.py
python source/njit39/pavement.py
python source/njit39/audit.py
node source/njit34/lap.mjs
node source/njit39/browser.cjs
node source/njit39/browser.cjs mobile
node source/njit39/weather.cjs
node source/njit39/weather.cjs mobile
node source/njit39/depth.cjs
```

plant_audit.py 根据导出的实例矩阵，在地表和 17 厘米高度分别重建树干截面，取凸包与路面、路缘、广场逐三角面相交检查。pavement.py 校验高差、边界和纹理密度，audit.py 校验保留几何与驾驶净空。浏览器套件需要 playwright-core 和 Chromium，Windows 使用 Edge 软件 WebGL。mobile 为移动端模拟。设置 SHOTS 可保存截图，设置以斜杠结尾的 WEB_ROOT 可对部署站点运行界面测试。depth.cjs 只在本地测试服务器上加入调试入口，用真实雪花的帧缓冲像素变化检查建筑、树冠遮挡与透视。

