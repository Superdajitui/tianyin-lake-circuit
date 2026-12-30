# 江宁校区 V38 · 道路修复与空间天气

[进入校园](https://superdajitui.github.io/tianyin-lake-circuit/?v=38) · [分片清单](../../assets/campus-v38/manifest.json) · [上一版建模记录](../njit37/README.md)

## 运行

在完整仓库根目录启动静态服务器。

```sh
python -m http.server 8000 --bind 127.0.0.1
```

打开 [本地校园](http://127.0.0.1:8000/?v=38)，等待载入，选择「自由浏览」。浏览器需支持 WebGL 2。三个入口为 [index.html](../../index.html)、[mobile.html](../../mobile.html) 和 [campus.html](../../campus.html)。地标、讲解、驾驶和原有碰撞逻辑保留。

## 关键代码

| 文件 | 行为 |
| --- | --- |
| [app-njit.mjs](../../app-njit.mjs)、[orbit-njit.mjs](../../orbit-njit.mjs) | 直接渲染主场景，移除静止时丢弃深度的画面缓存。自由浏览可拉近至 4 米，低角度时按俯仰和周边建筑限制相机高度。 |
| [campus-v38.mjs](../../campus-v38.mjs) | 校验并载入 31 个模型增量分片，保留树木实例与细节等级。统一配置道路颜色、法线、粗糙度贴图，低视角按需建立静态高度上限网格。 |
| [season-weather.mjs](../../season-weather.mjs) | `ALLOWED` 定义每个季节的有效天气，`choose` 同时处理手选和 75 秒自动轮换。冬雪离季转晴，雨天入冬转阴。离开冬季的积雪从当前覆盖度过渡到精确的 0，支持中途再次换季。 |
| [weather-panel.mjs](../../weather-panel.mjs)、[season-weather.css](../../season-weather.css) | 隐藏且禁用无效天气，三列等宽。选中、折叠标题和驾驶中的天气面板共用状态。 |
| [weather-field.mjs](../../weather-field.mjs) | 用 `Box3` 获取变换后的校园范围。雨雪共享按 360 米分块的着陆点，起点高于模型最高处 9 米。通过底模三角网格插值获取地面高程。樱花与落叶从对应树冠的实例矩阵生成。 |
| [climate-shaders.mjs](../../climate-shaders.mjs) | 取消硬取整的噪点与附加接缝，保留湿路、积雪、植被和光照联动。 |
| [race-njit.mjs](../../race-njit.mjs)、[street-njit.mjs](../../street-njit.mjs) | 赛道使用单独的 2048² 可重复铺设纹理。驾驶共用校园天气，物理参数不变。 |

四类飘落物均为主场景的 `Mesh` 和 `InstancedBufferGeometry`，使用默认渲染层和顺序。顶点着色器在米制空间内模拟风、自由落下与翻转，再通过模型视图和投影矩阵变换。雪花面向视点，保持固定的世界尺寸。全部开启深度检测、关闭深度写入。每帧只改时间、密度、强度与可见性。落点使用基础地形高程，屋顶与树冠通过深度缓冲遮挡，未计算逐滴屋面碰撞。开启系统「减少动态效果」时默认密度为零。

## 模型还原与编辑

在全新仓库根目录可用 Python 标准库还原完整模型。脚本校验每个分片、底模、增量与最终 GLB 的 SHA-256。

```sh
python source/njit38/unpack.py
```

输出为 `NJIT-38.glb`，共 77,373,676 字节，2,027,099 个存储三角形，展开 3,983 个树木实例后为 3,371,663 个三角形。需要支持 EXT_mesh_gpu_instancing 的查看器。网站复用约 24 MB 的 V34 底模，本版增量为 9,461,396 字节。首次下载耗时取决于网络。

修改建模时在独立副本中按 [V37 说明](../njit37/README.md) 准备 NJIT-37.blend 和 NJIT-34.glb。外部预处理环境使用 Python 3.11、bpy 4.3、NumPy、SciPy、Shapely 2.1、Pillow 和底模字体。以下命令在根目录执行。

```sh
python source/njit38/survey.py
python source/njit38/materials.py
```

在独立 Blender 5.3.1 会话中打开 NJIT-37.blend。通过 Blender MCP 在同一会话依次执行 [model.py](model.py)、[preview.py](preview.py)，确认 `build38/` 下的排水口、斑马线、湖边和北区商街四张预览后再执行 [export.py](export.py)。每个脚本通过 `runpy.run_path(绝对路径, run_name="__main__")` 运行。导出生成工程副本、完整模型与 Pages 模型分片，保留原 114 个机位和隐藏集合 Backup_Original，上一版七个路网对象保存在 Backup_Roads_37。

[道路切分](survey.py)把车道、人行道、路缘、绿地边、标线、井盖、篦子和地形三角网统一求交后分区。相邻的水平面共用边界，按高度差补齐朝外侧壁。标线与排水设施直接铺入沥青开口。相对路基，车道顶高 3.2 厘米，步道高 15.8 厘米，路缘高 18.4 厘米。东湖陡坡采用[单独的纵坡](grade38.py)，保留原始岸线与地形。道路细节及高程用于模拟，未作实地测量。

[贴图生成](materials.py)为沥青、步道和路缘各生成三张 1024² 无损循环贴图。每次重复对应 1.92 米，侧面与倒角按面切线展开。导出时只在需要拆分 UV 的地方分离顶点。网页采用 RepeatWrapping、LinearMipmapLinearFilter 和 LinearFilter，桌面最高 16 倍、移动端最高 8 倍各向异性过滤，受设备上限约束。

## 回归测试

```sh
python source/njit38/pavement.py
python source/njit38/audit.py
node source/njit34/lap.mjs
node source/njit38/browser.cjs
node source/njit38/browser.cjs mobile
node source/njit38/weather.cjs
node source/njit38/weather.cjs mobile
node source/njit38/depth.cjs
```

浏览器测试需 Node.js、playwright-core 与 Chromium 浏览器。Windows 默认使用 Edge 的软件 WebGL。可将 `SHOTS` 指向已有文件夹保存截图。前两组浏览器测试可用 `WEB_ROOT` 指定部署站点，末尾保留斜杠。[深度测试](depth.cjs)只在本地服务器上注入测试入口，固定真实雪花实例并比较开关前后的帧缓冲像素，覆盖楼体、树冠、镜头距离和材质采样。测试入口不会出现在生产网页。
