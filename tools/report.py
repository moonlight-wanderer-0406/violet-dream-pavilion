import json,hashlib,statistics
from pathlib import Path
read=lambda path:json.loads(Path(path).read_text(encoding='utf-8-sig'))
d=Path('review/performance')
sha=hashlib.sha256(Path('dist/蝶梦云庭.html').read_bytes()).hexdigest()
runs=[read(d/(s+'.json')) for s in ['base1','release1','release2','base2']]
assert all(p['file']==sha and p['errors']==[] for p in runs)
probe=runs[1]['scenarios']['Home']['samples'][0]
notes=f"""# 实测性能 · 蝶梦云庭

发布入口 SHA-256 为 `{sha}`。

Chrome {runs[1]['browser']}，Playwright 无头桌面，浏览器上下文离线。渲染后端为 {probe['backend']}。系统还枚举到 RTX 4060 Laptop，以下数字不代表该独显。Windows 报告屏幕 1920 × 1080，测试页面和内部绘图缓冲均为 1920 × 1080，DPR 1，高画质。WebGL 2 默认帧缓冲请求 MSAA，3072² 定向光 PCF 阴影首次渲染后缓存。运行时未自动降分辨率。流畅按钮会改为 72% 边长，未用它代替本表。

按基准 1、发布 1、发布 2、基准 2 顺序在新浏览器进程运行。基准使用同一文件的 `?still&baseline`，保留原网格索引、完整远花株数与标准远花材质，先绘天空。发布用 `?still`，远距使用离线简化的索引，花株分距离切换、远花简化光照，天空移到不透明物体之后。这是多项合并的对照，不能分配单项贡献。冷启动用页面导航至首次 draw 调用返回、可交互信号置位的时间，不等同于屏幕实际呈现，也没有清空操作系统文件缓存。

|运行|启动 ms|全景 FPS|翼面 FPS|花丛 FPS|瀑布 FPS|飞行 FPS|
|---|---:|---:|---:|---:|---:|---:|
"""
for r,n in zip(runs,['基准 1','发布 1','发布 2','基准 2']):
 notes+='|'+n+'|'+str(round(r['startup_ms']))+'|'+'|'.join('%.2f'%a['fps'] for a in r['scenarios'].values())+'|\n'
notes+="""
## 逐机位结果

各次预热 16 帧，随后收集 80 个前台 requestAnimationFrame 实际间隔，帧率为总帧数除以用时，P95 使用最近秩。动画从第 2 秒起每帧按 1/30 秒取样。飞行按相同 80 个位置由初始位置沿弧线接近正门，独立键鼠验证另见操作日志。每 10 帧读取一次 Three.js 统计，表中为这八个时点的平均值。调用与三角数为正常主画面提交，含透明物与实例，不含启动期间的环境贴图、云图生成和首次阴影绘制。几何及纹理是 renderer.info 的已分配计数。早期压测在统计时每十帧同步查询 GPU 名称，会污染延迟统计，现已把该查询移至启动时。原始结果见 performance 中对应的 JSON。

|运行|区域|FPS|平均 ms|P95 ms|调用|三角形|几何|纹理|
|---|---|---:|---:|---:|---:|---:|---:|---:|
"""
for r,n in zip(runs,['基准 1','发布 1','发布 2','基准 2']):
 for a,tag in zip(r['scenarios'].values(),['全景','蝶翼','紫罗兰','瀑布','飞行']):
  counts='|'.join(str(round(statistics.mean(x[k] for x in a['samples']))) for k in ('calls','triangles','geometries','textures'))
  notes+=f"|{n}|{tag}|{a['fps']:.2f}|{a['mean']:.2f}|{a['p95']:.2f}|{counts}|\n"
notes+="""
全景与飞行在两次对照中均有改善。花丛近景受观察方向和遮挡影响，短样本有波动。所有数据仅代表这台机器在该浏览器、该分辨率下的短测，未达到稳定 60 FPS。这里没有 GPU 时间戳或长时间散热压力测试，场景切换和初次编译也可能有停顿。
"""
print(notes[:1180])
Path('review/性能.md').write_text(notes,encoding='utf8')
