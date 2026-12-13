# 蝶梦云庭
*Violet Dream — The Celestial Butterfly Pavilion*

[![Live Demo](https://img.shields.io/badge/在线体验-GitHub%20Pages-8a63d2)](https://moonlight-wanderer-0406.github.io/violet-dream-pavilion/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Three.js r187](https://img.shields.io/badge/Three.js-r187-000000?logo=three.js)
![Blender 5.2](https://img.shields.io/badge/Blender-5.2-F5792A?logo=blender&logoColor=white)

一座悬浮在云海之上的蝶翼玻璃楼阁。场景在 Blender 中程序化建模，用 Three.js 实时渲染，并打包成可离线运行的单个 HTML 文件。支持自由飞行、环绕观察和第一人称步行。

> A floating glass pavilion with butterfly wings above a sea of clouds. Modeled procedurally in Blender, rendered in real time with Three.js, and packed into a single offline HTML file. Supports free flight, orbit and first-person walk modes.

![蝶梦云庭全景](review/screenshots/Home.png)

|细节 · 一|细节 · 二|
|---|---|
|![细节一](review/screenshots/details-1.jpg)|![细节二](review/screenshots/details-2.jpg)|

本次优化保留画面与操作，将离线页缩小到 19.97 MB。查看 [同画质性能与回归报告](review/optimization/报告.md) 和 [34 组画面对照](review/optimization/paired-final.json)。

## 打开场景

**在线体验：** <https://moonlight-wanderer-0406.github.io/violet-dream-pavilion/>（首次加载约 20 MB）。

**本地离线：** 下载 [`dist/蝶梦云庭.html`](dist/蝶梦云庭.html)，用桌面 Chrome 或 Edge 双击打开，可离线运行。浏览器需要启用 WebGL 2 和硬件加速。画面加载后即可飞行。首屏上方显示当前速度，下方选单有 14 个机位。单文件已内置模型、着色器、动画、纹理、路径、远景索引和运行库，原画只用于独立对照。

## 操作

|操作|输入|
|---|---|
|自由飞行 / 环绕 / 步行|V / O / B 或下方模式按钮|
|移动与升降|W A S D 移动，Q 下降，E 上升。步行时自动跟随地面|
|转头|按住鼠标拖动或双击画面锁定，Esc 释放|
|调整速度|滚轮调基础速度，Shift 加速，按住 Ctrl 或空格慢移。部分浏览器保留 Ctrl 组合键，可用空格|
|环绕|左键拖动旋转，右键拖动平移，滚轮调整距离，双击实体重选中心。WASD 可连同目标一起平移|
|常用观察点|数字 1 到 9 依次对应全景、蝶翼、入口、花桥、阳台、俯瞰、背面、岛下和侧面。下拉选单还有瀑布、花丛、大厅、花亭和翼根|
|复位|Home 或 1 回到原始构图，恢复初始飞行速度和基准时间。暂停、画质与界面选择会保留|
|画面|P 暂停或继续环境动画，F 全屏，H 隐藏或恢复界面，/ 打开说明|
|画质|高画质按 CSS 尺寸渲染，DPR 上限 1。流畅档各轴约 72%，适合核显。两档均使用硬件抗锯齿与缓存阴影|

推荐先按 4，再按 B 沿桥走向圆庭。在圆庭往右转向阶梯，穿过门厅后，向左沿内柱外圈走至侧门。出侧门往左即可到达翼下观台，回头向西沿小桥上坡即到花亭。可直接选“月下花亭”从桥中央开始。飞行和观察点不设碰撞，允许穿过结构。若步行切换处没有适合的地面，会落到主桥起点附近。步行眼高 1.65 m。

## 源文件与导出

- `blender/Pavilion.blend` 是当前总装。前立面朝 Blender −Y，1 单位为 1 米，Z 向上。主楼、桥、岛屿和装饰按功能分集合，重复拱间与花卉共用网格，编辑前可按需独立化。花色和釉彩存于 Tint 顶点色，在实体着色的顶点模式检查。外观以浏览器为准。
- `blender/Iris.blend` 可独立编辑蝶翼。总装内的同名组件为本地网格，二者没有外链。若只改独立文件，请将改动同步或追加回总装再发布。独立检查页由 `node build.mjs --lab` 生成，使用 `python tools/lab.py` 取各视角。
- `blender/export.py` 读取已保存的工程，只在后台导出进程内把 FLORA_Planting 的重复花实例转换为表，绝不在该步骤保存源文件。花以根为原点，位置、绕 Z 旋转、统一缩放和 species 编号进入 `assets/models/Garden.json`。原型网格、振翅关键帧和其他可见物件进入 `Pavilion.glb`。布局、灯与瀑布锚点来自 .blend 内的 Garden.json 文本块。移动桥、楼梯、灯或水流时请同时维护锚点、`src/layout.json` 与 `src/walk.js` 的碰撞配置。
- `blender/create.py` 是初始程序化造型的制作记录，运行会重写 Pavilion.blend，带 `-- --iris` 会重写 Iris.blend。已有手动编辑时只运行 export.py。不要在打开的 Blender 交互会话里执行批量导出脚本。
- `src/core.js` 管理玻璃、环境贴图、模型解包和相机，`main.js` 负责机位、光照与帧循环，`effects.js` 和 `contact.js` 处理表面光照、植被、水、花瓣和蝴蝶，`sky.js` 负责天空与多层云。相机初始参数在 `src/layout.json`，`controls.js` 负责交互，`detail.js` 切换远景索引。构建时只作离线资源整合和网格细节级别预处理。

### 在工程根目录执行

克隆仓库后先执行 `npm ci` 安装依赖。已核对 Blender 5.2.2 LTS、Node 24.22.3、Three.js r187、esbuild 0.28.2 和 meshoptimizer 1.3.0。完整工程包（含 node_modules 与全部测试截图）可在 [Releases](https://github.com/moonlight-wanderer-0406/violet-dream-pavilion/releases) 下载。仅打开 HTML 无须安装任何开发工具。

```powershell
$env:TEMP = (New-Item -ItemType Directory -Path cache -Force).FullName
$env:TMP = $env:TEMP
$env:npm_config_cache = "$env:TEMP/npm"
$bl = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $bl --factory-startup -b blender/Pavilion.blend --python-exit-code 1 -P blender/export.py
node build.mjs
```

若改了独立翼文件，第一条导出命令的 blend 路径改为 blender/Iris.blend，然后执行 `node build.mjs --lab`。请保留网格材质 ID、花卉前缀、蝶翼枢轴和动画通道，方便运行时识别。构建时对模型与远景索引做可逆字节差分，浏览器使用原生 gzip 解压后由 src/codec.js 恢复原数据。构建脚本在替换入口前校验 GLB、网格索引、种植表、动画和往返字节。可用 node tools/invalid.mjs 验证拒绝异常输入。

## 复核与范围

测试使用系统 Chrome 和 Edge、Python 3.12.10、Playwright 1.65.2、Pillow 13.0.0。以工程为工作目录，可运行以下命令。

```powershell
node tools/route.mjs
python -B tools/input.py
python -B tools/input.py dist/蝶梦云庭.html msedge
python -B tools/verify.py
python -B tools/bench.py dist/蝶梦云庭.html base1
python -B tools/bench.py dist/蝶梦云庭.html release1
```

上面的 base1 与 release1 用于比较同一文件的诊断模式和正常模式。第二轮交换顺序，名称用 release2 和 base2。比较优化前后两个实际发布文件时，请用 [优化报告](review/optimization/报告.md) 里的 old1、new1、new2、old2 命令。测试输出在 review 下。核对来源、实测数据、碰撞与画面限制请看 [验收记录](review/验收记录.md) 和 [性能记录](review/性能.md)。`blender/check.py`、`blender/contact_check.py` 的额外检查需要本机的 blender-asset-qa 技能。制作阶段存档在 PROGRESS.md。


## 许可

项目代码与资源以 [MIT License](LICENSE) 发布。第三方库（three.js、meshoptimizer、esbuild）的许可声明见 [LICENSES.txt](LICENSES.txt)。
