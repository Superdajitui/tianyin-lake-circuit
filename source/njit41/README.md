# V41 · 校园封面与环境轮换

从项目根目录启动静态 HTTP 服务，例如 `python -m http.server 8000 --bind 127.0.0.1`，访问 http://127.0.0.1:8000/ 。无需构建或安装前端依赖。校园模型和赛车沿用原来的文件、分片路径及缓存键。

## 加载与模式

- `index.html` 和 `mobile.html` 使用同一套标记。校名、模型原点取自原项目，校园画面为根据南馆与学海湾构图绘制的静态插画。入口样式随 HTML 内联，首屏文字与进度条无需等待额外样式请求。其余样式、三维引擎与加载器并行准备，绘制首帧前检查就绪状态。
- `app-njit.mjs` 只报告已到达的阶段。初始准备占 7%，随后按 147 个分片通过校验的字节数累计到 81%，解包和完整性检查后进入材质解析。材质、环境、着色器和首帧依次完成后才报告 100%。`entrance.mjs` 通过逐帧指数插值追赶目标值，停止传输时进度不会越过实际值。
- `campus-v40.mjs` 检查三维模型的内嵌贴图与反射探针。基础模块和反射贴图超时上限各 45 秒，校园模型沿用 75 秒无进展、900 秒总时限，首帧着色器准备上限 60 秒。失败后停止进度动画，保留详情和设备检测入口。
- `#choose-browse` 进入浏览，`#choose-drive` 进入讲解，`#enter-drive` 开始驾驶。点击后立即释放指针和键盘焦点，遮罩淡出后隐藏。返回首页不重新下载或初始化场景。

## 轮换

`season-weather.mjs` 内的 `SEASON_SECONDS`、`WEATHER_SECONDS` 和 `AUTO_FADE` 分别为 120 秒、40 秒和 8 秒。春夏秋的顺序为晴、阴、雨，冬季为晴、阴、雪。两个时钟同时到期时只设置一个新的环境目标。只轮换季节时会保留合法的手动天气，否则冬雪离开冬季转晴，降雨进入冬季转阴。手动选择只暂停对应时钟，即使重复点击当前选项也生效。

`weather-panel.mjs` 从同一个状态机同步浏览与驾驶面板。切到后台、封面或讲解页时冻结计时，重新打开开关时从完整周期开始。无粒子、无过渡时，等待下一次轮换不需要重绘静止场景。

## 验证

封面样式在 `entrance.css`，页面标记在 `index.html`。修改这两处后运行 `node source/njit41/sync.cjs`，同步内联样式及 `mobile.html`。普通访问和本地预览无需执行该命令。

以下浏览器测试需要 Node.js、playwright-core 和 Chromium。Windows 运行时默认使用 Edge。每条命令在仓库根目录单独执行。可设置 `SHOTS` 为截图目录。

```sh
node source/njit41/sync.cjs --check
node source/njit41/entry.cjs
node source/njit41/entry.cjs mobile
node source/njit41/failures.cjs
node source/njit40/weather.cjs mobile
node source/njit40/browser.cjs
```

入口测试暂缓一个分片，确认进度不会越过实际值，随后验证 100% 停留、键盘和触控操作、轮换一整年、自动融雪、手动接管、跨模式状态及缓存重载。设置 `WEB_ROOT` 为结尾带斜杠的站点 URL 可直接运行入口的线上检查。故障注入只在本地执行。用 `node source/njit41/print.cjs` 可离线重新绘制 `jiangning-print.webp`，网页运行时不会执行此脚本。
