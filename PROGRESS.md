# 制作日志
1. 读完 live-scene 与四篇参考、AGENTS、QA 与导出说明。全新目录。原图和估计见 reference。npm install。node_modules/.bin/esbuild src/block.js --bundle --outfile=cache/block.js，python tools/block.py。review/blockout/initial.jpg 与 grid.jpg 保留三组镜头及侧后、俯仰、桥上检查。45° 近构图切翼，35° 远构图桥偏小，采用 src/layout.json 的 40°，左右翼错深，花亭上移 2.2 m，外柱下补台。灰盒中心线长 29.38 m，已走查 50 个采样，实门碰撞待正式模型。下一步制作分片翼面与弧形框架。
2. blender/create.py -- --iris 产生单独的 Iris.blend，重开执行 blender/export.py 后 node build.mjs --lab 和 python tools/lab.py。已看中性/玻璃正反、侧上下、节点与局部。材料实验在 review/materials，A 物理透射背光时变暗，B 反射在叠片上较白，采用 C 单侧封闭壳体＋受控透光与虹彩着色，细化外沿，压低过亮的内部散射。玻璃压缝、焊接壳体后单片内部近重叠检出从 1572 降到 0，跨金属装饰仍有报警，见 review/logs/iris-qa2.txt。下一阶段检验装配与通路。
3. 装配图 review/blockout/assembly.jpg 显示中轴柱与拱架问题。错开柱环、连接翼架，制作环阶、伸出式平台、花桥、侧亭、晶石岩层、瀑布及植物。通过 blender/create.py 和重开后 blender/export.py 构建。花株位置表与水流参数随 .blend 导出。
4. node build.mjs，python tools/look.py pass1 1440 0 1 2 3 6 9 10 11。首轮修复 GLSL 变量冲突，检查首屏与回廊。pass2 矫正阴影相机投影、入口过亮、预设陷入叶片和云层前遮。pass3 加柱拱及厅内设施，更新花园、地面镶嵌、翼脉和云层。发现近岛下晶体显得孤立、局部岩块朝向异常，回源修正。
5. 键鼠与模式在 src/controls.js，碰撞在 src/walk.js。node tools/route.mjs 第一轮 6 处碰到座椅，按实测调整内圈走线半径到 6.12 m，往返 546 采样点未再被挡。待正式入口键鼠与性能测试。
6. node build.mjs --lab、python tools/lab.py、python tools/verify.py。最终核查原图对照、14 个视角、交叠、天空、花卉、光照和多时刻截图。背向天空收敛经线接缝，玻璃增加局部色差。独立源和总装通过重开导出，复导和原始 GLB、花园表逐字节相同。碰撞代理与几何近重叠边界见验收记录。
7. python tools/input.py 及 Edge 同测，两个引擎实例均通过 44 项。python tools/walkthrough.py 使用真实浏览器拖动与键盘完成 25 个目标点。python tools/bench.py 按 base1、release1、release2、base2 重测，python tools/report.py 生成性能报告。最后以 python tools/package.py 和 python tools/unpacked.py 复验工程包。

## 深度优化 · 运行阶段
原始发布已保存为独立检查点 2a24e28。基线、试验及取舍见 review/optimization/audit.md。完成矩阵按需更新、暂停免绘制、云图恢复、步行边界和自动失败判定。浏览器交互、截图、路线、实验页及独立上下文恢复检查通过。下一步验证无损封装、输入失败保护与解压复建。

## 深度优化 · 无损打包阶段
运行改动检查点为 ff6a7ed，封装与可靠性检查点为 16a25ef。两份 Blender 工程在后台重新打开，导出与原始模型和花园数据一致。15 组错误输入、独立翼、双浏览器键鼠、路线、实走、GL 恢复、同会话逐像素对照与 1080p 交替基准已经复核。性能指标、命令和限制详见 review/optimization/报告.md。工程包验证使用 tools/package.py 和 tools/unpacked.py，从 cache/current-extract.txt 指向的全新目录复建两个入口。
