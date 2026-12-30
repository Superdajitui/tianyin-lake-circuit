# 江宁校区 V37 · 四季与天气

[在线浏览](https://superdajitui.github.io/tianyin-lake-circuit/?v=37) · [道路与林木分片](../../assets/campus-v37/manifest.json)

## 运行网页

在仓库根目录运行下列命令，在支持 WebGL 2 的浏览器打开 [本地校园](http://127.0.0.1:8000/?v=37)。网页用仓库内的 Three.js 和静态资源，无需打包。

```sh
python -m http.server 8000 --bind 127.0.0.1
```

| 文件 | 用途 |
| --- | --- |
| [index.html](../../index.html) 和 [mobile.html](../../mobile.html) | 桌面和触屏入口、驾驶菜单 |
| [app-njit.mjs](../../app-njit.mjs) 和 [race-njit.mjs](../../race-njit.mjs) | 自由浏览、讲解和驾驶之间的环境生命周期 |
| [campus-v33.mjs](../../campus-v33.mjs) | 保留原始底模缓存与湖面倒影，提供底模版本校验值 |
| [campus-v37.mjs](../../campus-v37.mjs) | 校验增量、恢复材质名和树位、划分远近细节、切换沿线可见范围 |
| [scene-njit.mjs](../../scene-njit.mjs) | 地块合批、材质类别和天空 |
| [season-weather.mjs](../../season-weather.mjs) | SeasonWeatherManager、四季与天气配置、过渡、粒子、固定视角的 GPU 图像缓存 |
| [climate-shaders.mjs](../../climate-shaders.mjs) | 植被着色、微风、背光、积雪、湿路与赛道路面 |
| [weather-panel.mjs](../../weather-panel.mjs) 和 [season-weather.css](../../season-weather.css) | 手绘线条图标、折叠面板、自动轮换和粒子密度 |

调整 `SEASONS` 和 `WEATHER` 即可修改光照、色调、雾、植被、阴影与降水。转场从当时的插值状态出发，通常用 2.6 秒。持续降雪时覆盖度按 8 秒时间常数累积。春秋飘落物、雨、雪各使用一个预分配的 Points 缓冲区。树冠微风仅在夏季附近启用。开启系统的减少动态效果设置后，默认粒子为零，树冠停止摆动。车辆动力学、碰撞、计时和赛道介绍视频均沿用已有版本。

## 还原模型

在仓库根目录执行以下命令，仅依赖 Python 标准库。首次执行会根据 V33、V34 和 V37 分片恢复底模与 `NJIT-37.glb`。GLB 使用米制、Y 向上，浏览器把校园整体平移到 (49, 0, 265)。独立查看器需要支持 EXT_mesh_gpu_instancing。网页直接加载底模与增量，避免下载完整 GLB。

```sh
python source/njit37/unpack.py
```

原底模 1,691,289 个三角面。V37 独立 GLB 64,915,160 字节，按网格存储统计 1,800,288 个三角面，展开全部实例为 3,144,852 个三角面。实际渲染使用视锥裁剪、植被两档细节和赛道可见性过滤。底模 23,994,860 字节，新分片共 2,492,513 字节。分片有独立校验，已缓存的底模可复用。

## 重新建模

在独立工作副本中，按 [V34 说明](../njit34/README.md) 准备 `NJIT-34.blend` 和 `NJIT-34.glb`。先保存已有手工修改。准备阶段使用 Python 3.11、bpy 4.3、NumPy、SciPy、Shapely 2.1、Pillow 和底模所用字体。建模和导出使用 Blender 5.3.1 自带的 Python。以下命令在根目录执行。

```sh
python source/njit37/survey.py
python source/njit37/restore_bay.py
blender -b --factory-startup --disable-autoexec NJIT-34.blend --python-exit-code 1 -P source/njit37/model.py -P source/njit37/preview.py -P source/njit37/export.py
python source/njit37/audit.py
```

也可在独立 Blender MCP 会话中打开底模，依次执行建模、预览与导出脚本。预览图在 `build37/`。导出为工程副本，保留原 114 个机位。隐藏集合 `Backup_Original` 保留 292 个原件，`Campus_Roads` 和 `Campus_Trees` 可独立编辑。路面使用原 GLB 高程网格，勿用导入后已去除孤立顶点的网格下标。机动车道、步道和路缘顶面相对地面分别高 3.2、15.8 和 18.4 厘米，14 处过街标线与 87 组排水篦子按道路尺度布置。表面细节和树种为模拟设计。

[grove.py](grove.py) 生成五套共享网格，复用 3,983 处原树位，并保留原有片区的多簇乔木和绿篱。学海湾另有 9 株旧树移到临近的岸边空地。应用尺度保留在共享网格的米制模板上，各株尺寸、倾角和转向由实例变换提供。树皮使用 Mat_Tree_Bark，树冠使用 Mat_Leaf_Sakura、Mat_Leaf_Ginkgo、Mat_Leaf_Deciduous 和 Mat_Leaf_Evergreen。Mat_Road_Asphalt、Mat_Road_Sidewalk、Mat_Road_Curb 使用 128 像素循环纹理。原片区保留材质后缀。Mat_Roof_* 和 Mat_Grass 结合朝上法线与草地颜色遮罩控制积雪。

## 验证

安装 Node.js、playwright-core 和 Chromium 系浏览器。Windows 测试默认使用 Edge 的软件渲染。测试使用临时本地服务器，只有测试服务器会注入检查句柄。指定环境变量 WEB_ROOT 为带末尾斜杠的部署地址可检查线上版本，SHOTS 为已存在的截图目录。

```sh
node source/njit34/lap.mjs
node source/njit37/browser.cjs
node source/njit37/browser.cjs mobile
node source/njit37/weather.cjs
node source/njit37/weather.cjs mobile
```

浏览器回归覆盖地标、分片修复、讲解、驾驶、触屏和视角切换。天气测试在本地推进时钟检查全部 16 种组合，并实际点击界面验证季节变化、雨雪、粒子密度与驾驶切换。几何审计对照原模型，检查路面标高并在赛道内发射 272,816 条射线。
