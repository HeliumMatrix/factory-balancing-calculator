# C++ 重写分支（cpp-rewrite）

目标：在保留 Python 版作为参考实现与数据提取工具的前提下，把配平计算器核心和界面逐步迁到 C++。

## 当前进度

### 第一阶段：核心规划内核（已完成）

- `src/core.hpp`：`planner.py` 核心规划逻辑 C++ 移植，无第三方依赖，C++11/14 可编译。
  已实现：`ceil_div`、`choose_producer`（投入种类最少 > 单座产量最高 > id 字典序）、
  依赖后序/断环、需求传播、现有建筑抵扣、副产物统计（不计入供给）、建材库存抵扣、
  建材自产线最多 N 层展开、`plan`、`plan_best` 局部换线贪心、`build_producers`、链式明细。
- `tests/test_core.cpp`：27 项黄金测试全部通过（GCC 13.1 + CMake + Ninja 与旧 GCC 4.9.2 均验证）。

### 第二阶段：Qt 6 界面原型 v0.1（可运行，首版原型）

运行：`cpp/build/mingw/fbc_qt.exe`（已用 windeployqt 部署 Qt DLL/插件与 MinGW 运行库，可脱离开发环境直接双击；源码根目录含 `packs/`、`icons/`，exe 会自动向上定位）。也可重新构建：

```bash
call D:\devtools\env.cmd
cmake -S cpp -B cpp/build/mingw -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=g++
cmake --build cpp/build/mingw
```

无界面自检（离屏）：`set QT_QPA_PLATFORM=offscreen && cpp\build\mingw\fbc_qt.exe --selftest --report D:\tmp\fbc_selftest.txt`
截图：`fbc_qt.exe --pack sample --scale 100 --screenshot D:\tmp\fbc_main.png`；`--pack foundry --scale 125 --screenshot ...`；`--dialog-screenshot ...`。

首版原型已实现（对应真实用户反馈）：

- **界面重做**：Qt 6 Widgets 现代扁平风：蓝紫到青绿渐变标题栏、圆角卡片、四张 KPI 卡片（新增建筑/净新增电力/建材需求/副产物）、分组表格；中文字体 Microsoft YaHei UI。
- **设置项 UI 缩放**：标题栏「界面与缩放设置」打开对话框，滑杆 80%–160% + 预设 80/90/100/110/125/150；应用后统一重建字体、图标、间距、控件尺寸并写入 QSettings；**不启用 Ctrl+滚轮缩放**，外层面板与内层内容共用同一倍率，避免双重缩放。
- **图标显示**：物品/产线/建材图标放大为 32–40px 平滑缩放（原来约 20px）；缺少图片的条目运行时绘制彩色首字徽章，不再空白；图标路径 `icons/<pack>/<id>.png`，页签图标 `icons/games/<pack>.png`。
- **配方书分类**：新对话框 `RecipeBookDialog`，物品按数据自动分为「成品（有产出配方且不作为其他配方投入）」「中间产物（有产出且被消耗）」「原材料 / 暂无配方（无产出配方，单独一大类，默认折叠）」；支持搜索中文名/英文名/id、分类筛选胶囊按钮、分组计数、36px 图标、双击选择、返回选择结果。无产出配方的原材料不会和可生产成品混在一起。
- **汉化缺口显式化**：优先使用含中文的 `zh` 名称；缺中文名的条目显示原文并标为琥珀色「未汉化」，配方书顶部显示「共 N 种，已汉化 M 种（百分比）」。真实数据统计：FOUNDRY 540/541、DSP 172/172、sample 4/4、CivIdle 112/243、Industry Idle 79/87、Satisfactory/Factorio/Mindustry 0（这些包仍待补译名）。
- **页签拖拽**：游戏页签使用 `QTabWidget::setMovable(true)` 的原生可拖动标签栏，拖动时页签本身平滑移动作为视觉反馈；页签带游戏图标。
- **实时配平结果**：真实读取 8 个数据包 JSON（QJsonDocument），调用 C++ `fbc::plan`：自动选择默认目标并出方案；数量快捷 10/60/100/1000；勾选「建材也纳入扩建链」；显示缺口/无产线警告、每座产出投入、新增座数、建材表（已扣库存逻辑在核心中保留）。
- 截图：`docs/prototype-main.png`（示例包 100%）、`docs/prototype-scale-125.png`（FOUNDRY 125%）、`docs/prototype-recipe-book.png`（FOUNDRY 配方书）。

**验证**：`fbc_qt.exe --selftest` 离屏自检退出码 0；8 个包全部加载（FOUNDRY 541 物品/887 产线等）；配方分类计数合计与各包物品数一致；示例包 gear×10 新建 6 座、净电力 -70、建材 70、3 条产线；勾选建材扩建链后总建筑 16 座；与 Python 版结果一致。100% 与 125% 离屏截图均成功渲染（尺寸 1480×920），配方书截图 900×700；部署后的 exe 在最小 PATH 下 offscreen 与 windows 平台均自检通过。

首版原型暂未实现（后续迭代）：旧版 Python 的存档导入/产消平衡/现有建筑表格/增益插件/桑基图/Shapez 页面/方案保存导出等尚未迁入；中文名仍缺游戏较多，需要补译名数据；未打包安装器；只做了浅色主题；截图是离屏渲染的基础外观，仍需要真实桌面上人工体验后继续打磨细节。


### v0.2 原型迭代（2026-12-26，按用户实测反馈）

- **夜间模式 + 统一设置窗口**：标题栏「设置」打开统一窗口，内含外观主题（浅色/夜间）与界面缩放（80–160%）；应用后同步重建 QSS/字体/图标/控件尺寸并写入 QSettings（`uiScale`、`theme`），下次启动恢复；仍不启用 Ctrl+滚轮缩放。QSS 深浅两套配色在 `theme.hpp` 中由调色板重映射生成，行内颜色通过 `fbcC()` 适配；截图 `docs/prototype-main-dark.png`、`docs/prototype-recipe-book-dsp-dark.png`。
- **DSP 图标可见性修复**：定位到 `icons/dsp/` 的 88 个官方提取 sprite 是纯白线稿透明底（平均 RGB≈255），放在浅色列表/选中背景上几乎不可见。原型现在运行时检测近白图标，把它们叠加到按物品 id 生成的蓝/青/紫渐变圆角底板上（`fbcComposeDspTile`），恢复游戏内「彩色物品按钮 + 白色符号」的观感；其余来自原图/badge 的图标保持原样。仍需后续把 84 个 badge 占位条目替换为游戏原图标。截图 `docs/prototype-recipe-book-dsp-light.png`。
- **程序化应用图标**：`cpp/tools/make_app_icon.py` 用 Pillow 自己绘制，不依赖外部生图 AI；产出 `cpp/assets/app.png`（512）与 `cpp/assets/app.ico`（256/128/64/48/32/16），通过 `app.rc`/windres 嵌入 exe，并在运行时设置 `QApplication`/窗口图标。图案为蓝紫到青绿渐变圆角底 + 白色天平，象征「配平」。
- **分类口径收紧（启发式，非官方分类）**：`ItemCategory` 扩为 5 类：`最终产物/阶段目标`、`中间产物`、`自然资源（自然方块）`、`建筑与机器`、`暂无配方`。配方书同步增加分组、筛选胶囊、计数、提示。
  - `建筑与机器`：使用数据包 `buildings` 表识别可放置建筑/机器/装饰（FOUNDRY 265 个、CivIdle 131、DSP 35），不再把它们当最终产物。
  - `自然资源（自然方块）`：无产出配方但被配方消耗的天然原料；Mindustry 另按已知自然物清单（煤炭/铜/铅/水/钛/沙/钍/铍/钨/原油）强制归类（共 11 个）。天然物与「暂无配方」已分开；Satisfactory 自然资源 20、暂无配方 22。
  - `最终产物/阶段目标`：显式阶段目标清单优先（DSP 6001–6006 六种科研矩阵 + 5201 黑雾矩阵，共七种）；其余为未被其他配方作为投入的产物。FOUNDRY `_base_steel_mixture` 与 `_base_advanced_steel_mixture`（异铁石-伊格尼姆矿石混合物，因高炉未建模而没有被下游输入）现通过名称/语义覆盖归为中间产物；自检 `CHECK` 行验证。分类仍是数据+规则启发式，不是游戏官方标签，后续需补全阶段目标/配方缺口。
- **v0.2 自检**：`fbc_qt.exe --selftest` 退出码 0；新计数：FOUNDRY 541=最终134+中间69+自然18+机器265+暂无55；DSP 172=49+81+7+35+0；Mindustry 22=8+3+11+0+0；sample 4=2+2+0+0+0，其余见报告。示例 gear×10 结果仍为 6 座/-70 电力/70 建材，与 Python 对齐。

- **v0.2 UI 打磨与缺陷修复（goal round 1）**：删去配方书右上角与筛选胶囊重复的五类统计，减少拥挤；暗色主题下打开设置切到「浅色模式」时预览框原先会继承暗色背景导致深色文字不可读，现显式应用浅色预览底；新增建筑/建材为空时隐藏空表并显示居中的友好说明，而不是空白表格；修复「保存 125% 后重启窗口仍按 100% 尺寸创建」的问题，现在启动和应用新缩放时按当前倍率重设窗口并夹紧到实际可用屏幕区域（避免高缩放撑出屏幕）；设置按钮提示快捷键 `Ctrl+,`；结果区技术味过重的标签改为「离线计算 · 即时刷新」；版本徽章更新为原型 0.2。验证：GCC13 编译通过；`--selftest` PASS；离屏截图 100%=1480×920、125% 暗色=1850×1150、DSP 配方书=900×700。
### v0.2 仍待做

- ~~Mindustry 两星球混用~~ → **已在 goal round 4 修复**：见下方 v0.4 说明；旧条目仅保留作历史记录。
- ~~桑基图尚未迁回 C++/Qt~~ → 已在 goal round 6 恢复原生流向图页签（见 v0.6）；导出 SVG/PNG 与点击节点联动仍待做。
- 各游戏原图标：现有图标来源是 Wiki/官方仓库/客户端提取/自生成 badge；FOUNDRY 116、Satisfactory 全有 Wiki 图、Factorio 17、CivIdle 97、Industry Idle 全部 87、DSP 84、sample 4 仍是生成的 badge 占位，需要后续从各游戏原资源/官方资料补齐。
- ID 展示目前直接用数据包的物品 id（DSP 为游戏内部数字 id、FOUNDRY `_base_*` 等）；需逐个核对提取脚本是否改写了原游戏标识，再决定显示/映射。
- 产物与机器只做了大类拆分，机器尚未按冶炼/装配/化工/物流等进一步分类；游戏阶段目标清单目前只补了 DSP，其他游戏需人工/数据补全。

### v0.4 Mindustry 双星球彻底拆分（2026-12-26，goal round 4）

- **数据源依据**：`data/_dl/mindustry_blocks.java` 明确把建筑列表分成 `//crafting`（Serpulo）和 `//crafting - erekir`（Erekir）。之前提取器没有保留这一信息导致两星球配方混在一个包。
- `tools/extract_mindustry.py`：新增 `EREKIR_BUILDINGS = {silicon-arc-furnace, oxidation-chamber, carbide-crucible, slag-centrifuge, surge-crucible, phase-synthesizer, heat-reactor}`，按 `bid`（建筑 id）判断而非捕获的通用 Java 类名；每个 unit 增加 `planet: serpulo|erekir`。踩坑：第一次按 `cls` 判断导致全部标成 serpulo，已修正并用计数校验。重新生成的 `packs/mindustry.json` 仍 22 物品/18 建筑/18 单元：Serpulo 11 单元、Erekir 7 单元；`tools/check_packs.py mindustry` 仍 OK。
- C++ `fbcLoadPack` 新增可选 `planetFilter, variantKey`：按 unit 的 `planet` 过滤配方，并把物品表裁剪为该星球配方/建材实际引用的条目。读取 Mindustry 时生成两个独立虚拟包 `mindustry-serpulo`（11 产线、17 物品）与 `mindustry-erekir`（7 产线、12 物品），共用 `icons/mindustry` 资源目录但数据不再混算。
- 主界面游戏页签从 8 个变为 **9 个**：`Mindustry · 塞普罗`、`Mindustry · 埃里克尔` 各自独立计算/配方书/KPI；不再需要在混合包里猜测星球。截图 `docs/prototype-mindustry-serpulo.png`、`docs/prototype-recipe-book-mindustry-serpulo.png`。
- 自检：`PACK mindustry-serpulo items=17 units=11 final=6 intermediate=1 natural=10`；`PACK mindustry-erekir items=12 units=7 final=6 intermediate=1 natural=5`；`CHECK mindustry ... splitOk=yes` 验证 E 包不含石墨压机、S 包不含氧化室；S 包无 tungsten/carbide，E 包无 sporePod/plastanium；`PACKS 9`；`SELFTEST PASS`。部署版最小 PATH 复测 PASS，ctest 通过。
- 仍待核对：Mindustry 两星球共享物品（如 graphite 在 Erekir 数据中无产出线，可能需要共享建筑或官方配方来源）以及完整科技树解锁条件，当前严格按原文件注释分组。

### v0.3 第一步：开采提示卡片 + 离线资料数据层（2026-12-26，goal round 2）

- 新增 `knowledge/acquisition/factorio.json`：Official Factorio Wiki 7 个自然资源条目的中文摘要（获取方式/所需设施/说明/来源 revision/许可）；设计见 `docs/OFFLINE_KNOWLEDGE.md`。
- `PackPage` 在配平方案需要的上游自然资源有可靠资料时显示「获取提示 · 需要采集 / 抽取的原料（离线资料）」卡片；对这类原料不再用「没有可扩建的产出配方」误报错误。亮/暗主题均有独立柔和蓝色卡片样式，长文本自动换行、可选择复制。截图 `docs/prototype-acquisition-factorio.png`。
- 自检：`FACTORIO iron-plate x10` 与目标 `iron-ore` 显示卡片且 warning 隐藏；示例 gear×10 结果不变。目前只覆盖 Factorio 7 项，其余游戏待官方资料补全。
- **UI 紧凑化（goal round 3）**：首个实现里上游多种原料时展开的说明+来源卡片实测高达 340px，占据右栏近一半高度、挤压 KPI 和表格，违背简洁目标。现改为默认一行一种原料的紧凑摘要（只显示获取方式与所需设施），标题右侧「展开详情 ▾」按需展开完整说明、来源 revision 与许可，按钮切换为「收起详情 ▴」；卡片高度降到 113px，浅色/暗色截图实测一致。自检新增 `FACTORIO acquisition compact=ok expanded=ok`（检查折叠/展开文本与许可、rev 219487 元数据），部署版最小 PATH 复测 PASS。新增暗色截图 `docs/prototype-acquisition-factorio-dark.png`。

### v0.5 首批官方 Wiki 中文译名（2026-12-26，goal round 5）

- 从 Official Factorio Wiki 的中文子页面（`<English title>/zh`）批量核对并提取**首段首加粗中文术语**，生成 `knowledge/i18n/factorio.json`：Factorio 194 个物品中 **66 个**获得 Wiki 中文名（iron-ore→铁矿、copper-ore→铜矿、coal→煤矿、advanced-circuit→集成电路、processing-unit→处理器、electronic-circuit→电路板等），每条带 source_title/revision/timestamp/url，CC BY-NC-SA 3.0。
- 没把表格里的加粗字误当物品名：如 steam-engine 的 `{{Translation|Steam engine}}` 仍未翻译，就拒收而不是取后面的「输出电力」；iron-plate/water/gear wheel 等 128 项保留英文并标「未汉化」。前期宽松提取曾误收「煤炭消耗」「Empty barrel配方：」，已废弃并改为只认首段第一个加粗术语。
- `fbcLoadPack` 合并 `knowledge/i18n/<pack>.json` 且只补缺失项；`ItemInfo` 记录 `zhFromOfficialWiki/zhSourceTitle/zhSourceRevision`。配方书/主界面目标信息 tooltip 标明译名来源与 revision；搜索仍支持英文名、中文名、id 别名。
- 自检：`FACTORIO wiki-zh localized=66/194 iron-ore=铁矿 rev=222231 untranslated-fallback(steam-engine)=en`，PASS；其余 selftest 全过。截图 `docs/prototype-recipe-book-factorio-zh.png`。

### v0.6 恢复原生桑基流向图（2026-12-26，goal round 6）

- 新增 `cpp/src/qt/sankey_widget.hpp`（纯 Qt QPainter 绘制，无第三方依赖）：按方案结果自动计算资源/建筑拓扑列：无投入产线/原料在左，沿「建筑 → 产出物料 → 下一层建筑」向右展开；节点按物料类别着色（原料青绿、中间产物靛蓝、最终产物/外供琥珀、建筑蓝色），连线为贝塞尔曲线带，宽度与每周期额定流量成比例；节点显示名称与周期流量/座数，悬停显示输入/输出汇总。
- 右侧结果区改为内嵌两个视图页签：`明细视图`（原 KPI + 建筑表 + 建材表不变）与 `流向图（桑基）`。流向图放在透明背景滚动区，较大链路可滚动画布；完全离线下实时计算，切换数量/勾选建材扩建会同步刷新。命令行 `--view sankey` 可直接打开该页截图。
- 当前定位为**桑基原型**：采用各产线额定产能的总流量（含取整带来的富余产出），用于看结构/上下游，不等于最终消费结算；尚未实现旧 Python 版导出的 SVG/PNG 文件或点击节点切换目标。
- 自检新增 `SANKEY sample nodes=6 edges=5`（mine::ore→ore→smelter::plate→plate→assembler::gear→gear 链），PASS；部署版最小 PATH 复测 PASS，ctest 通过。截图 `cpp/docs/prototype-sankey-sample.png`（浅色 100%）、`cpp/docs/prototype-sankey-factorio-dark.png`（Factorio 暗色）。

### v0.7 DSP 矩阵层级与黑雾矩阵修正（2026-12-26，用户 dsp 反馈）

- 用户指出 DSP「七矩阵最终目标」有层级且黑雾矩阵并非合成获取。核对 `packs/dsp.json`：6001–6005 均有 2 个矩阵研究站生产者且被后续配方消耗，6006 宇宙矩阵有生产者不被消耗；5201 黑雾矩阵**没有任何产出配方**却被若干建筑当投入。此前强行把 5201 列入阶段最终目标是错的。
- `fbcIsStageTarget(dsp)` 现在只包含 6001–6006 六种可合成科研矩阵；新增 `fbcStageLevel`：6001 电磁=第1级、6002 能量=第2级、6003 结构=第3级、6004 信息=第4级、6005 引力=第5级、6006 宇宙=第6级；配方书最终产物组里按「阶段目标 · 第N级」标出，tooltip 列出完整等级顺序。
- 新增枚举 `CatSpecial=5`「特殊获取（不可合成）」，DSP 5201 黑雾矩阵归入该类（不再藏进中间/自然/最终）；配方书新增第 6 个大类「特殊获取（不可合成）」，计数为零的分类筛选按钮自动隐藏，减少拥挤。tooltip 明示当前数据无合成线路、不计入六种可合成阶段矩阵；具体黑雾获取细节待补官方资料后再写入获取提示。
- 新计数 DSP 172 = final 48 + intermediate 81 + natural 7 + machine 35 + norecipe 0 + special 1。自检 `CHECK dsp stages 6001..6006=Lv1..Lv6 ok=yes ; final=48 special=1`；其余 Factorio/Sankey/Mindustry/sample selftest 全部保持 PASS。截图 `cpp/docs/prototype-recipe-book-dsp-special.png`。
- 尚未实现：用户建议的「制造设备不同等级选择选项卡」。核对数据 DSP 164 个有产出的物品里 160 个有多个候选生产者：如铁块可由电弧熔炉/位面熔炉/负熵熔炉，齿轮可由制造台 Mk.I/Mk.II/Mk.III/重组式制造台，塑料可由化工厂/量子化工厂，矩阵可由矩阵研究站/自演化研究站，铁矿可由采矿机/大型采矿机。下一步应做可切换设备档位/族的 UI 并通过 PlanOptions.forced 或 family 偏好影响规划，而不是继续只靠默认 choose_producer。用户给出的参考网站：https://dsp-calc.pro/ 与 https://factory.ef.yituliu.cn/aef?v=11（尚未分析交互）。

### v0.8 DSP 制造设备等级选择器（2026-12-26，goal round 7）

- 新增 `knowledge/device_tiers/dsp.json`（schema `fbc-device-tiers-v1`）：5 个设备族与档位——熔炉（电弧 2302 / 位面 2315 / 负熵 2319）、制造台（Mk.I 2303 / Mk.II 2304 / Mk.III 2305 / 重组式 2318）、化工厂（化工厂 2309 / 量子化工厂 2317）、研究站（矩阵研究站 2901 / 自演化研究站 2902）、采矿机（采矿机 2301 / 大型采矿机 2316）。
- `fbcLoadDeviceFamilies` 读取 cfg；DSP 页左侧新增 5 个下拉选择器，默认「自动（核心择优）」，可按设备族分别指定档位，修改立即重算。`runPlan` 根据选项构建 `fbc::Forced`（资源 id → 该族对应产线 unit），传给已有 `PlanOptions.forced`，不影响未选设备族的配方，也不修改核心算法。
- 自检：制造台选 Mk.I 后规划齿轮 1201×10：`2303::5` 存在、Mk.II/III/重组产线全部排除；熔炉选负熵后规划铁块 1101×10：`2319::1` 存在、电弧/位面排除；两项恢复自动后齿轮重新使用高阶产线。报告 `DSP device tier ...` 全部符合；Factorio/Sankey/Mindustry/sample 既有检查仍 PASS。
- 界面实测截图 1480×920：DSP 左侧 5 个下拉后主按钮紫色区域 y=787–836 仍在窗口内，未挤出屏幕。截图 `cpp/docs/prototype-dsp-device-tiers.png`。
- 局限：仅 DSP 配了设备族数据；`plan_best` 的自动局部搜索未在 UI 启用，当前自动仍是核心 `choose_producer` 规则；建材自产展开使用默认选线不受设备偏好影响；尚未分析用户给的 dsp-calc.pro / yituliu 参照站。

### v0.9 自然资源提示去干扰（2026-12-26，goal round 8）

- 修复跨游戏体验问题：此前只有录入 `knowledge/acquisition` 的 Factorio 自然资源不再被当作错误；其他游戏（DSP/Satisfactory/Mindustry 等）的天然原料仍会进黄色警告「没有可扩建的产出配方」，看起来像方案失败，实际只是需要在游戏内采集。
- `runPlan` 现在把所有 `CatNatural` 的不可自产物料统一从 warning 分流到右侧蓝色「获取提示」卡：有核对资料的（Factorio 7 项）仍显示紧凑获取方式并可展开来源/许可；没有核对资料的显示一行「【物品】自然资源 · 需在游戏内采集 / 抽取（离线获取资料待补全）」，标题标明「离线获取资料待补全」，不显示无用的展开按钮，底部说明不猜测开采方式、资料将逐步补全。混合已知+未知时标题标明其中 X 项待补全，已知项仍可展开。
- 自检新增：Mindustry Serpulo 目标 `copper` 时 `MIND natural-resource pending hint: card=shown title=…待补全 toggleHidden=yes warningHidden=yes` PASS；Factorio 已知资料 compact/expanded、DSP 设备偏好、Sankey、示例计算、Mindustry 双星、ctest 与部署版最小 PATH 复测全部通过。
- 已重新渲染 DSP 截图 `docs/prototype-dsp-device-tiers.png`（含设备选择器与待补全自然原料提示卡）。

### v0.10 切换主题/缩放不再丢失用户输入（2026-12-26，goal round 9）

- 发现并修复交互回归：`applyScale` 切换浅色/夜间或界面缩放时会清空重建所有 `PackPage`，导致已选目标、目标数量、勾选的「建材也纳入扩建链」以及 DSP 各设备族档位全部恢复默认，设置一次主题就白填一遍。
- `PackPage` 新增 `PageState{target,qty,expandMaterials,deviceBuildings}` 捕获/恢复接口；`MainWindow::applyScale` 在清理旧页签前保存每页状态到 `m_pageStates`（按 pack variant 索引，Mindustry 两星球与其它包各自独立），新页面创建后调用 `restoreState` 恢复目标、数量、选项、全部 DSP 设备下拉并重算。启动首次构建仍用默认值。只在本次进程内保留；跨进程启动的偏好仍只有 QSettings 中的 `uiScale/theme`。
- 自检新增 `STATE retention across UI rebuild: target=1201 device=2303 retainedAfterScale=ok retainedAfterRestore=ok`：在 DSP 页选齿轮 1201、制造台 Mk.I（2303），先重建到 110% 再还原，目标/设备/数量 10/选项均保持；其余全部旧检查与 ctest、部署版最小 PATH 复测通过。

### v0.11 新增《明日方舟：终末地》数据包（2026-12-26，用户新游戏请求）

- 用户要求加入终末地及其他常见自动化游戏。先落地终末地：来源链 rmxlinux/EndfieldData 1.7 解包 → OoWJZZoO/endfield-recipes 整理的 `endfield_recipes.json`（MIT 构建代码；游戏数据/美术版权归鹰角/GRYPHLINE，非官方同人）；原始快照保存 `data/_dl/endfield_recipes.json` sha256 `90ed9157…`。
- 新增 `tools/make_pack_endfield.py`：267 物品全部保留（中文名 267/267）；23 设施中 20 个用于常驻物品配方；400 原始配方剔除活动限时 21 条、无物品产出纯发电 12 条、无效0 → **367 条常驻物品配方**。速率 `amount*60/craftingTime` 每分；建筑 `powerConsumption` 记负值；construction 为空（造价未建模），producedPowerW 正发电未建模。生成 `packs/endfield.json` 约200KB，`tools/check_packs.py endfield` OK（267物品/20建筑/367单元/225产出/0纯发电/0问题）。
- C++ 原型 main order 加 `endfield`，页签标题「终末地」（tab icon 暂时为 E 兜底徽章，物品/游戏图标尚未导入，使用中文首字彩色徽章）。PackPage 通用计算直接支持；自检 PACKS=10；`PACK endfield items=267 units=367 final=53 intermediate=172 natural=23 machine=0 norecipe=19 localized=267`；默认目标自动选 `item_Ingredient_flour_1` 面粉 → 1 座、电力 -5，`ENDFIELD default-plan ... status=ok`；其余全部回归 PASS，部署版最小PATH与ctest通过。截图 `docs/prototype-endfield.png`。
- 文档：`docs/ENDFIELD_DATA.md` 来源链/转换口径/局限；根 README 支持游戏表新增行；DISCLAIMER 新增来源与免责声明。其他自动化游戏待逐个确认可追溯数据源与许可后按同一流水线加入；Endfield 的图标、采集提示、官方类别、设备档位、科技/气体环境后续补全。

### v0.12 终末地图标导入 + 通用产线图标解析（2026-12-26，goal round 10）

- 从 `OoWJZZoO/endfield-recipes` 快照 `165138e`（MIT 构建代码；美术不属于 MIT）获取 assets，Pillow 将 WebP 转成 128px PNG：`icons/endfield/` 共 **267 个物品图标（267/267 全覆盖）+ 17 个设施图标（20 设施中）**，`icons/games/endfield.png` 使用设施 artwork 作页签图标；原始 NOTICE/LICENSE 存 `docs/third_party/endfield-recipes-NOTICE` / `-LICENSE`，DISCLAIMER/ENDFIELD_DATA.md 更新归属。
- 修复/增强 `fbcItemIcon`：当传入的是**产线 unit id**（结果建筑表 / 桑基图）时，不再直接拿 unit id 找图标变成下划线占位，而是优先用其 `building` 机器/设施图标，缺失时回退到该配方主产物物品图标，最后才用中文徽章。惠及所有游戏（如 FOUNDRY 建筑显示机器图标/产物图标、sample 显示矿机/熔炉/装配机或对应产物）。
- 验证：编译通过；ctest通过；selftest PACKS=10、ENDFIELD默认规划正常、全部旧回归 PASS；离屏截图 `docs/prototype-endfield.png`（1480×920，2928色）与 `docs/prototype-recipe-book-endfield.png`（900×700，3474色）显示真实图标。

### v0.13 多页签溢出修复、图标缓存与 Endfield 审计（2026-12-26，goal round 11）

- 新游戏后主界面已有 10 个游戏页签；此前 `QTabWidget::setUsesScrollButtons(false)` 在最小宽度 1120px 或高缩放时会截断靠右页签且无法访问。改为允许滚动箭头（`setUsesScrollButtons(true)`），宽屏外观不变，窄屏可用左右箭头访问隐藏页签。
- 性能：`PackPage::runPlan` 每次改数量/勾选项都会重建表格图标，持续解码/缩放 PNG。`PackData` 增加 `iconCache`（按 pack variant + icon key + logical size 缓存），`fbcItemIcon` 改为带缓存的 wrapper，保留旧逻辑为 `fbcItemIconUncached`；实时重算不再重复解码。
- 对新加入的 Endfield 数据用 Python `tools/audit_plans.py endfield` 做了 40 目标×4 数量不变量压力审计：全部通过。
- 验证：GCC13 编译通过；ctest通过；部署版最小PATH离屏 selftest PASS（PACKS10、ENDFIELD默认规划、状态保持、全部旧回归）；Endfield 100%截图重新渲染成功。

### v0.14 会话状态跨重启保存（2026-12-26，goal round 12）

- Round9 只做到同一次会话内切换主题/缩放不丢状态，关闭程序后仍会回到全默认。现增强：`MainWindow::closeEvent` 调用 `persistSession`，把每页 `PageState`（目标/数量/是否展开建材链/DSP 各族设备档位）与当前所在游戏页签 variant 编码为 `sessionStateV1` JSON 存入 QSettings；下次启动 `loadSession` 读取，`applyScale` 首次建页时逐页 `restoreState` 并定位上次游戏页签，随后仍只保存用户的 uiScale/theme 偏好。损坏/旧数据自动忽略并回退默认。
- 兼容：旧存档里某 target 或设备 building 已不存在时 restore 会忽略并回退安全默认；不在 selftest/离屏截图时主动可写（只有真实关闭窗口触发持久化）。
- 自检新增 `SESSION persistence round-trip: current=dsp target=1201 device=2303 qty=10 expand=false result=ok`，并在测试中备份/还原原有 `sessionStateV1`，不污染用户设置；部署版最小 PATH 复测 PASS，ctest通过，所有旧回归保持。

### v0.15 终末地采用上游官方类别，修正自然资源/最终品误分（2026-12-26，goal round 13）

- 审计数据时发现：旧版只靠「有产出+是否被消耗」启发式，把终末地可由采种/种植设施产出的种子、作物、气体等（上游 `endfield_category=natural_resource`）误归成最终产物或中间产物。新增 `ItemInfo.sourceCategory/isBaseResource`，`fbcLoadPack` 读取 `endfield_category`；`endfield` 包中官方 category 为 `natural_resource` 或 `collection_material` 的物品统一归类为 `CatNatural`（其获取提示走自然原料卡；有产出也只表示可种植/制取，并不改变其自然资源属性）。
- 计数变化：final53→**40**、intermediate172→**157**、natural23→**51**、machine0、norecipe19；267 总数不变。原因：28 个有产出的 natural_resource 中13个不再误当最终品、15个不再误当中间品；另2个归自然使51。自检新增 `ENDFIELD categories ... countsOk=yes`；其余既有回归通过。

### v0.16 终末地 KPI 语义修正：耗电不冒充净电力，造价未知不冒充 0（2026-12-26，goal round 14）

- 核对终末地数据时发现两个会误导用户的显示问题：核心目前只建模设施 `powerConsumption` 负值、未纳入正发电，KPI 却统一写「净新增电力（正值发电 / 负值耗电）」显示 -5，容易被理解成电网缺电；建筑造价数据尚未收录，`materials` 为空导致「建材需求 0 件」看起来像不需要建材，其实只是数据缺失。
- `StatCard` 增加 `setTitle/setUnitHint/valueText`。Endfield 页面专用展示：第二张卡改为「预计设备耗电」+「正值耗电 · 暂未计发电」，显示绝对值 `5`；第三张卡改为「建材造价」+「暂未收录建筑造价数据」，值显示 `—`；其它游戏卡片标题/口径不变。
- 自检新增 `ENDFIELD KPI semantics: consumptionShownPositive=5 constructionUnavailableDash=— ok=yes`（仍保留核心 `power=-5` 检查），部署版最小PATH复测、ctest及所有旧回归通过；重新渲染 `cpp/docs/prototype-endfield.png`。

### v0.17 键盘快捷键（2026-12-26，goal round 15）

- 之前主窗口只有 `Ctrl+,` 打开设置；现新增 `Ctrl+F` 直接打开当前游戏页签的配方书搜索（调用现有 `showRecipeBook`），以及 `Alt+1`…`Alt+9`、`Alt+0` 直接跳到第 1…10 个游戏页签（顺序按当前标签栏，可拖动排序）。
- 自检新增 `SHORTCUTS find=Ctrl+F tabHops=10/10`；部署版最小PATH、ctest及全部旧回归通过。`python -m unittest discover -s tests -q` 113 tests OK（新 Endfield 包未破坏 Python 版旧测试）。

### v0.18 游戏化文案清理：自然资源标题不再只写「自然方块」（2026-12-26，goal round 16）

- 新增终末地后，配方书仍把自然资源统一写成「自然资源（自然方块）」——这是 Mindustry 专有说法；Factorio/DSP/Satisfactory/Endfield 等展示都不准确。现按游戏定制标题：Mindustry 保持「自然资源（自然方块）」，Endfield 为「自然资源（野生 / 种植 / 抽取）」（对应其官方 natural_resource 包含矿、液体、种子、作物），其余游戏统一简洁「自然资源」。筛选按钮仍为「自然资源 N」。
- 主界面顶部版本徽章从早期「C++ / Qt 6 原型 0.2」改为「C++ / Qt 6 原生原型 · 多游戏」，不再显得停留在最初原型阶段。
- 重渲染终末地配方书截图 `cpp/docs/prototype-recipe-book-endfield.png`（900×700）；编译、ctest、部署版最小PATH selftest 全过，所有旧回归保持通过。

### v0.19 流向图内联颜色图例（2026-12-26，goal round 17）

- 用户第一次切到「流向图（桑基）」不一定知道色块含义；在提示行补充「颜色：原料/自然 青绿、中间产物 靛蓝、最终产物 琥珀、建筑 蓝色」并保留连线带宽=每周期额定流量、悬停节点汇总、大方案可滚动说明。无需额外图例面板，不增加布局负担。
- 构建、核心 ctest、部署版最小PATH selftest全部通过（本轮只改提示文案）。

### v0.20 数据包即插即用发现与扩展兼容（2026-12-26，goal round 19，新目标）

- 之前所谓「加入 packs/<game>.json 就自动出现」并不完全真实：`main.cpp` 里写死了 `order` 列表，每加一个游戏都要改 C++ 重新编译。现新增 `fbcPackOrder(root)`：保留 9 个内置 key 的稳定展示顺序（其中 Mindustry 两星球变体），随后扫描 `packs/*.json` 自动追加未被列出的合法新包（忽略 `_` 开头模板/草稿），无需修改代码或重编译。
- 兼容/健壮性：内置包加载失败仍是启动错误；**额外 drop-in 包 JSON 损坏/加载失败只输出 stderr 警告并跳过，不影响内置包正常启动**。自检页签数断言从 `==10` 改为 `>=10`，为未来插件包留空间。现有 packs JSON 格式、QSettings 旧字段与 sessionStateV1 回退策略均不变。
- 验证：GCC13 构建、ctest、部署版最小PATH selftest 全过（PACKS10）。另用 `ops_write_file` 生成临时 `packs/zz_smoke_dropin.json`（复制 sample 改 key），离屏 selftest 自动发现为 **PACKS 11，SELFTEST PASS**；测试后已用 `ops_remove` 清理，无临时文件残留。

### v0.21 一键复制方案摘要（2026-12-26，goal round 20）

- 用户配平完往往要贴给朋友/群聊或记笔记，之前只能截图或手抄。结果标题行新增轻量「复制方案摘要」按钮：一键把纯文本摘要写入剪贴板，按钮短暂显示「已复制 ✓」后恢复。不增加弹窗或主流程负担。
- 摘要内容：游戏标题；目标名 ×数量/每周期；新增建筑座数；净新增电力（正值发电/负值耗电）或 Endfield 专用「预计设备耗电（仅计耗电，暂未计发电）」；建材需求件数（已扣库存）或 Endfield 专用「建材造价：暂未收录」；副产物（不计入供给）；按座数排序的建筑清单（机器名 ×N 座：产物输出 ← 投入 /周期）；末尾注明离线计算仅供规划参考。中英文/中文名称走 pack 本地化与 fallback，和界面一致。
- 新增 `PackPage::summaryText()`，自检：`SUMMARY sample plain-text: chars=198 checks=ok`（目标/6座/-70/建材70/建筑清单/×2座）；`ENDFIELD summary-text semantics honest=yes`（耗电正绝对值、造价注明暂未收录）。重新截图 `cpp/docs/prototype-plan-summary-button.png`。构建、ctest、部署版最小PATH selftest全部通过。

### v0.22 启动失败可见诊断 + --root 路径校验（2026-12-26，goal round 21）

- 兼容性/健壮性：Windows GUI 子系统（WIN32_EXECUTABLE）下 stderr 对普通双击用户不可见。此前数据目录缺失或内置 pack 损坏时程序只静默退出；现在在非离屏/selftest 场景弹出 `QMessageBox::critical`，说明找不到含 packs/sample.json 的根目录，或指出具体内置数据包 key + 加载错误，提示重新获取完整发布包 / 查看 selftest。额外可选 drop-in 损坏仍只警告跳过，不弹窗打扰。
- 修复 `findProjectRoot(explicitRoot)` 的校验漏洞：以前任意 `--root` 路径（即使不存在）直接返回，最终变成晦涩的 `load pack foundry failed: 无法打开 …`；现在显式 root 也必须存在 `packs/sample.json`，否则返回空并走统一「找不到数据目录」诊断（fprintf + GUI 弹窗）。
- 验证：GCC13 编译通过；`--root D:/tmp/definitely_missing_fbc_root --selftest` 退出码 **2**、stderr `Cannot find project root with packs/sample.json. Use --root <repo> or FBC_ROOT.`；离屏 selftest PACKS10/SELFTEST PASS，核心 ctest通过。

### v0.23 记住窗口大小与位置（2026-12-26，goal round 22）

- 之前启动总是强制回到 1480×920 默认几何形状，用户拖大/移动窗口后下次又复原。现在真实交互启动（非 selftest/截图）时：`closeEvent → persistSession` 额外把 `saveGeometry()` 存入 QSettings `windowGeometry`；下次构造完 `applyScale` 后 `restoreGeometry` 恢复上次位置/大小。
- 兼容保护：仅真实交互启动启用 `m_restoreUiState`，离屏/截图/selftest 不读取也不写入几何状态；恢复后若因换显示器/分辨率变化小于当前 `minimumWidth/minimumHeight` 会钳回合法最小尺寸；Qt `restoreGeometry` 自己处理坐标系/多屏可用区域校正。
- 自检新增 `WINDOW geometry round-trip: bytes=66 storedMatch=yes restoreAccepted=yes savedSize=1497x931 offscreenActual=1120x774 min=1120x720 result=ok`（测试先备份真实 QSettings 的 windowGeometry/sessionStateV1 再还原）。说明：离屏平台虚拟屏幕仅 800×800，会按可用屏幕钳制到 min 宽度附近；验证重点是持久化字节完整、restoreGeometry 接受且结果不低于最小尺寸，真实桌面会按用户屏幕恢复位置。部署版最小PATH、ctest及全部旧回归通过。

### v0.24 启动/重建单次规划优化（2026-12-26，goal round 23，高效）

- 新目标加入「高效」后检查启动路径：此前保存过会话时，启动或切换主题/缩放重建页面，每个 `PackPage` 先构造默认目标并 `runPlan()` 一次，随后 `restoreState()` 再改目标/设备/数量并 `runPlan()` 第二次；10 个页面都会重复算与重绘图标/表格。
- 优化：`PackPage` 构造函数新增可选 saved 参数（target/qty/expand/devices）。在构造末尾、首次 `runPlan()` 之前用 `QSignalBlocker` 一次性设置 DSP 设备下拉、建材展开勾选、数量并采用已保存且仍存在的目标，只做一次首次规划；`MainWindow::applyScale` 创建页面时直接把 `m_pageStates` 状态传入构造，不再构造后调用 `restoreState()`。无保存状态时仍用默认目标/数量10；`restoreState` 保留作兼容接口。
- 验证：GCC13 编译通过；状态保持 `STATE retention ... retainedAfterScale=ok retainedAfterRestore=ok`、会话 `SESSION persistence ... ok`、窗口 `WINDOW geometry ... ok`、部署版最小PATH selftest与全部旧回归/ctest全部通过，证明单次初始化仍完整保留用户目标和 DSP Mk.I 档位。

### v0.25 恢复本页默认（2026-12-26，goal round 24）

- 会话状态现在会跨重启记住目标/数量/选项/设备档位，但用户想回到干净起点时没有快捷入口。结果标题行新增轻量「恢复本页默认」按钮：清空 DSP 各设备族为自动、勾选「建材也纳入扩建链」为 false、数量恢复 10、目标恢复 `fbcDefaultTarget`，然后重新规划；只影响当前游戏页签。
- 实现 `PackPage::resetPageDefaults()`（public，QSignalBlocker 批量设置后仅 runPlan 一次）。自检新增 `RESET page defaults: target=1131 deviceAuto=yes qty=10 expand=false result=ok`（DSP 默认目标1131），部署版最小PATH、ctest及全部旧回归（状态保持/会话/窗口/摘要/游戏）通过；截图 `cpp/docs/prototype-reset-defaults.png`。

### v0.26 界面内查看数据来源与覆盖（2026-12-26，goal round 25）

- 之前 packs JSON 的 `notes/data_version` 只在文件里，用户界面看不到；多游戏/多来源后透明度重要。`PackData` 新增 `dataVersion/notes`，`fbcLoadPack` 读取可选字段（旧包缺字段安全为空）。
- 主界面顶部新增轻量「数据来源」按钮：按当前游戏页签弹出 `QMessageBox`，展示数据包标识、规模（物品/产线/配方）、中文化覆盖 N/M、未汉化保留原文不做机翻、数据版本、通用计算口径、该包 notes 来源/范围说明；无 notes 的旧包显示明确兜底提示查看 README/DISCLAIMER/docs；详细信息另列离线源码与文档路径。
- 自检新增 `SOURCE dialog text: carriesVersion=yes attribution=yes localizedCoverage=yes ok=yes`（Endfield 显示数据版本1.7、rmxlinux/EndfieldData 归属、267物品、中文化267/267）；部署版最小PATH、ctest及全部旧回归通过；刷新 `cpp/docs/prototype-endfield.png`。

### v0.27 把 Qt 离屏 selftest 纳入 CTest（2026-12-26，goal round 26，质量/兼容）

- 之前 `ctest` 只跑纯 C++ 核心测试 `fbc_core_tests`，UI/数据加载/状态恢复全靠手工单独运行 `fbc_qt --selftest`；改 UI 时容易漏回归。
- `CMakeLists.txt`：`fbc_qt` target sources 增加实际依赖的 `src/qt/sankey_widget.hpp`（IDE/打包依赖完整）；Qt6 找到时新增 CTest `fbc_qt_selftest`：运行 `fbc_qt --selftest --report ${CMAKE_BINARY_DIR}/fbc_qt_selftest_report.txt`，测试属性设 `ENVIRONMENT=QT_QPA_PLATFORM=offscreen`、`TIMEOUT=60`。非 Qt 构建仍只跑核心测试，不增加依赖。
- 验证：重新 `cmake -G Ninja` 配置成功并构建；`ctest --test-dir cpp/build/mingw --output-on-failure` 现在 **2/2 tests passed**：`fbc_core_tests` 0.01s、`fbc_qt_selftest` 2.03s；生成的报告含 PACKS10、SOURCE dialog、SUMMARY、SELFTEST PASS。以后每轮应要求核心 ctest 与 Qt 界面回归一起通过。

### v0.28 自动化测试彻底隔离用户设置（2026-12-26，goal round 27）

- 上轮把 `fbc_qt --selftest` 纳入 CTest 后复查发现：selftest 虽会备份/还原 `sessionStateV1`，但运行在真实应用 QSettings 命名空间（`FactoryBalancingCalculator/FactoryBalancingCalculatorQtPrototype`），仍会短暂改写真实注册表/INI；若测试进程被强杀可能残留测试状态。
- main 在识别 `--selftest` 后、构造任何 QSettings 前切换到独立命名空间：org `FactoryBalancingCalculatorSelfTest` / app `QtPrototypeSelfTest`。真实交互启动（含主题、缩放、会话、窗口几何）仍用原命名空间，用户既有设置不受影响；自动测试无论通过/失败/被终止都不会污染真实用户配置。
- 验证：GCC13 编译通过；`ctest --test-dir cpp/build/mingw --output-on-failure` **2/2 passed**（core 0.01s、Qt selftest 2.64s），报告含 PACKS10、SOURCE dialog、SUMMARY、SELFTEST PASS；部署版最小PATH selftest继续 PASS。

### v0.29 构建脚本跨编译器兼容：GCC 专属 UTF-8 编译选项不再套给 Clang（2026-12-26，goal round 28）

- 复查 CMake 可移植性：`fbc_qt` 原先对一切非 MSVC 编译器都加 `-finput-charset=UTF-8 -fexec-charset=UTF-8`，这是 GCC 选项；Clang（尤其 macOS/Xcode Clang）对字符集参数支持不同，可能产生未知参数警告甚至构建失败。中文源码字面量需要 UTF-8，但不能用 GCC 专属参数换跨平台构建风险。
- 现在分支：MSVC 保持 `/utf-8 /W3`；`CMAKE_CXX_COMPILER_ID STREQUAL GNU`（MinGW/Linux GCC）保持 UTF-8 字符集参数 + `-Wall -Wextra`；其他编译器（Clang/AppleClang）只加通用的 `-Wall -Wextra`，其源码/执行字符集默认 UTF-8。纯核心 target 仍只要求标准 C++17，无 Qt/平台依赖。
- 验证：重新 CMake Ninja 配置成功、构建无错误警告；`ctest` **2/2 passed**（core 0.01s、Qt selftest 2.02s），既有全部回归保持通过。注：本机只有 GCC/MinGW 实测，Clang/macOS 分支为静态兼容修正，仍待对应平台真机构建验证。

### v0.30 无 Qt 纯核心构建/多语言回归复验（2026-12-26，goal round 30，兼容）

- 为验证核心确实独立于 Qt/Windows 界面，使用单独临时目录 `/d/tmp/fbc_core_only_build` 配置：`cmake -S cpp -B <tmp> -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=g++ -DCMAKE_DISABLE_FIND_PACKAGE_Qt6=TRUE`。输出 `Qt6 Widgets not found: only core test target will be built`，成功只构建 172KB `fbc_core_tests.exe`；`ctest` **1/1 passed**（0.30s）。这验证了纯核心 target 不需要 Qt、不依赖界面环境，可独立跨平台编译。
- 全套 Python 旧版回归复验：`python -m unittest discover -s tests -q` → **Ran 113 tests, OK**；`tools/check_packs.py` 9 个数据包全部 OK（含终末地 267/20/367）。完整带 Qt 的 GCC13 构建 `ctest 2/2 passed`（core + offscreen Qt selftest）仍成立。当前验证矩阵：MinGW GCC13 完整 Qt；MinGW GCC13 无 Qt 核心；Python3.13 113 tests。Clang/macOS 仍未实机。

### v0.31 异常 drop-in 数据包拒绝验证（2026-12-26，goal round 31，兼容）

- 对 Round19/20 的 drop-in 兼容策略做反向冒烟：临时创建 `packs/zz_bad_dropin.json` 内容为损坏的 `{ broken json`，离屏运行完整 selftest。结果退出码0、`PACKS 10`、`SELFTEST PASS`；stderr 明确输出 `load pack zz_bad_dropin failed: JSON 解析失败：… (unterminated object)` 与 `extra pack zz_bad_dropin skipped; built-in packs remain usable.`，十个内置页面全部正常。测试后已用 ops_remove 清理，无残留。
- 同时从 selftest 输出确认十个内置页签统计：FOUNDRY541/887、Satisfactory152/211、Factorio194/188、Endfield267/367、CivIdle243/131、IndustryIdle87/104、Mindustry Serpulo17/11、Erekir12/7、DSP172/611、sample4/4；所有既有断言通过。
- 本轮只补验证与文档，不改运行时逻辑；GCC13 构建与 ctest 2/2 通过状态保持。

### v0.32 页面内效率快捷键：复制摘要 / 恢复默认（2026-12-26，goal round 33）

- 给 Round20/24 的两个常用动作补键盘入口：`Ctrl+Shift+C` 复制当前页方案摘要到剪贴板；`Ctrl+Shift+R` 恢复当前页默认（只影响当前游戏页签）。使用 `Qt::WidgetWithChildrenShortcut` 限定在 PackPage 内，焦点在主窗口顶部/设置按钮时不会误触发；按钮 tooltip 已同步标注快捷键。
- 自检新增 `SHORTCUTS page actions: copy=Ctrl+Shift+C reset=Ctrl+Shift+R ok=yes`；GCC13 构建通过，CTest **2/2 passed**（core 0.01s、Qt offscreen selftest 2.94s），全部旧回归通过。

### v0.33 新增实验性 Evospace 数据包（2026-12-26，goal round 34，第二个新游戏）

- 用户希望继续扩展更多游戏。落地 Evospace（MIT `doubleaxe/daxfb-calculator` version19 社区解析数据）：快照 `data/_dl/evospace_data.json`、转换器 `tools/make_pack_evospace.py`、`packs/evospace.json`。原始54字典/714物品，剔除946条 Constructor/Deconstructor 建筑蓝图+93条无物品产出/资源转换，保留27字典的**301条基础生产配方、234个物料、146种机器档位**；每条配方按可用机器档位展开，共 **1786个单元**。
- 产速严格采用上游 `calculator.ts`：每秒 = `count × UnitMul × 1.5^(machineTier - startTier) × 20 / Ticks`，每分×60；不再使用错误的 amount×60/Ticks。说明：146种机器为上游 Items 中指向这些生产字典的机器实体（含各金属档位），输出 unit id `machineId::recipeName`。
- 诚实限制：Evospace 目前只有英文 Label，无图标，全部显示原文并标未汉化（localized=0），不做机翻；未建模电力/热/动能 ResourceInput/Output（含泵特殊倍率仅用于速度档位）、建筑造价、科技、流体 Capacity、资源采集等，定位实验性配平参考。
- 通用化界面：`PackData.hasPowerModel/hasConstructionModel` 从 `features.power/construction` 读取（旧包缺省 true 兼容）。任何 `power=false` 的包 KPI 显示「电力 — / 该数据包暂未建模电力」，summary 同步如实说明；`construction=false` 的包显示「建材造价 — / 暂未收录建筑造价数据」。Endfield 保持耗电正值专用文案，普通包保持原样。
- 数据包自动发现生效：无需改 C++ 列表，selftest 现在 **PACKS 11**；`PACK evospace items=234 units=1786 final=53 intermediate=161 natural=20 machine=0 norecipe=0 localized=0`；默认目标 `AluminiumBlockStaticItem` Aluminium Block → 8座。新增自检 `EVOSPACE experimental: target=AluminiumBlockStaticItem buildings=8 powerModel=no constructionModel=no KPI-dash=yes summaryHonest=yes result=ok`。
- 验证：`check_packs.py evospace` OK（234/146/1786/214/0问题）；`audit_plans.py evospace` 40目标×4数量全部通过；CTest **2/2 passed**（Qt offscreen selftest ~3s）；截图 `cpp/docs/prototype-evospace.png`，文档 `docs/EVOSPACE_DATA.md`，根 README 支持表与 DISCLAIMER 已更新。

### v0.34 Evospace 文档同步与旧测试复验（2026-12-26，goal round 35）

- 更新 `docs/EXPANSION_RESEARCH.md`：Evospace 从「暂缓」改为已落地实验性支持，并更新下一步排序（Captain of Industry 仍待清洗）。
- 验证新增 Evospace 数据包未破坏旧 Python 版：`python -m unittest discover -s tests -q` → **Ran 113 tests, OK**；`tools/check_packs.py` 10 packs OK；CTest 2/2 passed（11 个 C++ 页签）。

### v0.35 Evospace 补齐真实图标（2026-12-26，goal round 36）

- 从 MIT 上游 `daxfb-calculator` 的 `data/evospace/parsed/images.png`（320×2304 RGBA，32px格）与 `images.json`（714 imageKey→[col,row]）提取图标：保存原始快照 `data/_dl/evospace_images.json/png`、新增可复现脚本 `tools/import_evospace_icons.py`，输出 `icons/evospace/` **380个PNG：234物品 + 146机器全部匹配，无缺失**；`icons/games/evospace.png` 选 T_CopperMacerator 作页签图标。上游 LICENSE 副本存 `docs/third_party/daxfb-calculator-LICENSE`，DISCLAIMER/EVOSPACE_DATA 已归属。
- 通用图标解析（Round10）生效：物料显示自身图标，结果表/桑基建筑优先显示机器实体的32px图标（缺失才回退产物/徽章）。离屏截图验证：主界面1480×920、配方书900×700均成功渲染，更新 `cpp/docs/prototype-evospace.png`、新增 `cpp/docs/prototype-recipe-book-evospace.png`。
- 本轮仅资源/脚本/文档；上一轮编译与 CTest 2/2、selftest PACKS11、check_packs10 packs、audit_plans evospace 全通过状态保持；本轮无需重编核心。

### v0.36 Evospace 像素图标高清化（2026-12-26，goal round 37，高效/兼容高DPI）

- Evospace 原始解析图集只有32px单元格，之前直接保存32px，Qt在125%/160%下放大图标会虚化。`tools/import_evospace_icons.py` 改为用 Pillow `Image.Resampling.NEAREST` 整数最近邻放大到128×128再保存，保持像素风硬边；icons/evospace全部380个重新生成，总大小约541KB，页签 evospace.png 也128px。
- 验证：380文件全部128×128；重新以 `--pack evospace --scale 125 --screenshot` 离屏渲染成功（46KB PNG），保存 `cpp/docs/prototype-evospace-125.png`；资源变更不改代码，上一轮完整 CTest2/2/selftest PACKS11仍有效。

### v0.37 可复现 Windows 便携发布包（2026-12-26，用户发布请求）

- 用户确认 `cpp-rewrite` 已 push 并要求像之前一样发布下载包。新增 `tools/make_cpp_release.py --version v0.36.0`：从 Release 构建的 `cpp/build/mingw/fbc_qt.exe` 复制为中文 `配平计算器.exe`，打包 `packs/ icons/ knowledge/ docs/ cpp/docs cpp/assets README DISCLAIMER LICENSE CHANGELOG 运行说明.txt`；调用 Qt `windeployqt --release --compiler-runtime --no-opengl-sw --no-system-d3d-compiler` 自包含部署 Qt，显式补 `qoffscreen.dll/qminimal.dll` 与 MinGW `libgcc_s_seh-1/libstdc++-6/libwinpthread-1`；zip level9 与 SHA256SUMS.txt。输出默认在 `../_local/factory-balancing-calculator/release-cpp/` 不污染仓库。
- 本机产物：`factory-balancing-calculator-v0.36.0-cpp-prototype-win64.zip` 约28.33MB，1642文件、解压49.2MB，zip 的校验值以发布附件 `SHA256SUMS.txt` 为准（避免把 zip 自身 hash 写进包内文档造成自引用漂移）；部署版在剥离 Qt/Python 的最小 Windows PATH 下运行 `配平计算器.exe --selftest` 退出0、`PACKS 11`、所有关键 Assertions/SELFTEST PASS，并且 `--pack evospace --scale100 --screenshot` 成功。

### v0.38 传统艺能：Release 增加自解压 SFX（2026-12-26，用户发布请求）

- 用户要求保持传统：Release 除了便携 zip，再提供自解压单文件 exe。新增自有 MIT 启动桩 `tools/sfx_launcher/LauncherCpp.cs`（.NET Framework WinForms 零第三方依赖），沿用旧 Python 版思路但使用独立标记 `<<<FBC-CPP-ZIP-V1>>>` 与新缓存目录 `%LOCALAPPDATA%/Programs/FactoryBalancingCalculator/cpp-portable-<sha12>`，不干扰旧 `IdleHelper` 缓存。
- `tools/make_cpp_release.py` 扩展：调用 Windows 自带 .NET Framework csc（`/target:winexe /optimize+ /win32icon:cpp/assets/app.ico`）编译 stub，随后追加 marker + 将 `stage` 内容置于根的内层 zip 压缩载荷，生成 `factory-balancing-calculator-v0.36.0-cpp-prototype-win64-sfx.exe`；SHA256SUMS.txt 同时列出 zip 与 sfx。
- SFX 行为：首次运行校验载荷 SHA256、解压到带哈希的独立缓存目录并写 `.ready`，之后直接复用；支持 `--extract-only`（仅解压不启动，便于验证）、`--where`，其余参数透传原样给 `配平计算器.exe`；防目录穿越检查沿用旧版。
- 实测：本机 SFX `--extract-only` 退出0，缓存 `cpp-portable-1cb913c5baa6` 共1643文件含 Qt qwindows/qoffscreen DLL与主 exe；以仅 Windows 系统 PATH、无 Qt/Python 启动缓存内 exe `--selftest`：退出0、PACKS11、SELFTEST PASS。最终 zip/sfx 的 SHA256 以 Release 附件 SHA256SUMS.txt 为准（避免包内文档自引用漂移）。

### v0.39 用户实测反馈批量落地（2026-12-26，本地提交，未发布）

- **标题与示例**：`packs/foundry.json` 标题改为「FOUNDRY 铸造厂」；示例数据包 `sample.json` 不再作为游戏页签出现，只保留为离屏自检的隐藏回归夹具（启动根目录哨兵仍存在）。
- **DSP 真实物品/建筑图标**：新增 `tools/import_dsp_icons.py` 与快照 `data/_dl/dsp_calc_icons/Vanilla/`，从同一 MulanPSL-2.0 上游 dsp-calc 的 `icon/Vanilla` 导入全部 172 个物品 + 35 个建筑的彩色 80×80 游戏图标，替换 88 个白色线稿 sprite 与 84 个文字徽章；详见 `docs/DSP_DATA.md`。
- **DSP 电力建模与速度纠正**：`tools/extract_dsp.py` 从 `items[].Speed / WorkEnergyPerTick` 读取机器速度与额定耗电（kW=×60/1000），`features.power=true`，`units[].power` 为负 kW；重组式制造台/自演化研究站按上游 Speed 纠正为 3×（旧硬编码 2/1，148 个 unit 速率更新）。建筑造价上游缺失，仍诚实显示 —。实测「宇宙矩阵(白糖) 6006×100」：424 座、-1,369,200 kW、副产物净富余 0（联产氢被内部消耗完）、建材卡为 —，写入自检 `DSP plan 6006 ...`。
- **设备等级与合成速率**：`DeviceOption` 支持 `speed / power_kw / note`；DSP 五族下拉每项显示速度倍率与额定 kW，并加「合成速率说明」提示；新增 `knowledge/device_tiers/foundry.json`（装配机 I/II/III 速度 1/1.5/2），自检 `DEVICE_TIERS foundry ... ok=yes`。
- **页签手势**：新增 `FbcTabBar/FbcTabWidget`。移除滚动小箭头；短拖/滑动切换相邻页签；按住约 1 秒时在指针处绘制环形蓄力条（满环打勾变绿），蓄满后拖动才重排页签。自检 `TABS gesture: swipeChangesCurrent=yes holdMs=1000 ringArmed=yes holdDragReorders=yes`。
- **同游戏多配方书合并**：新增 `PackHost` 堆叠宿主与页签下方「配方书 / 星球」下拉框。默认 Mindustry 塞普罗/埃里克尔合并为一个页签，在其中切换、各自保留状态；`设置 → 外观与缩放` 新增「允许全部拆分显示」默认关闭（QSettings `splitPacks`）。数据包可用可选 `group / group_title / variant_label` 让 Mod 等加入同组。自检 `PACK_GROUPS defaultMerged: tabs=9 rawPages=10 ... ok` 与 `splitSetting: tabs=10 ... ok`。
- **设置重构**：新增 `PreferencesDialog`（旧 SettingsDialog 保留未用）。三个分页：外观与缩放（主题/缩放/预览/页签分组）、快捷键与操作（全部快捷键可编辑、清空即禁用、重名先到先得；操作方式说明）、关于（逐按钮解释主界面功能、计算口径与限制）。所有快捷键集中到 MainWindow，`rebuildShortcuts()` 支持禁用/自定义并即时生效。自检 `SETTINGS tabs=3 aboutGlossary=ok`、`SHORTCUTS customizable ... ok`。
- **滚轮防误触**：Qt 下拉框/数值框/滑杆默认响应滚轮并非有意功能；新增 `WheelGuard` 吞掉数量框、全部设备下拉框、配方书切换下拉与设置缩放滑杆的滚轮事件。自检 `WHEEL guard: qtyUnchanged=yes deviceComboUnchanged=yes sliderUnchanged=yes ok`。
- **配方书图标网格**：RecipeBookDialog 增加「列表视图 / 图标网格」切换（48px 图标、112px 网格单元、QSettings `recipeBookView` 记住选择；搜索/分类胶囊共用筛选；未汉化仍标琥珀色）；CLI 新增 `--book-view grid`。自检 `BOOK view toggle: listItems=172 gridItems=172 ... ok`。
- **明细视图层级排列**：建筑表按从目标向下游的深度排序（◎目标层 → ↳ 上游第 N 层，用全角空格缩进），同层再按数量降序；建材自产线排在主链之后；提示文字改为「按上下游层级排列」。新增 `unitDepths()` 仅用于展示不改核心算法。自检 `DETAIL hierarchy sample gear x10: order=assembler::gear > smelter::plate > mine::ore result=ok`。
- **分类与文案**：`PackData::categoryTitle()` 为 DSP/FOUNDRY/Endfield/Mindustry 等提供各自的分类名称（如 DSP 科研矩阵阶段目标、黑雾特殊获取，FOUNDRY 矿石/液体/气体自然资源），配方书分组标题沿用；物品数据可选 `category` 字段显式覆盖启发式（`final/intermediate/natural/machine/norecipe/special`）。
- **视觉清理**：移除左侧配置卡中无说明的 `QFrame#divider` 横线；副产物口径提示更明确为「净富余」；底部过时文案更新。
- **验证**：GCC13/Qt6.8.3 构建通过；CTest **2/2 passed**（core、offscreen Qt selftest 全部旧断言 + 上述新断言 PASS，约 11s）；`python tools/check_packs.py dsp` OK；旧版 `python -m unittest discover -s tests -q` **113 tests OK**；离屏渲染 DSP 主界面、DSP 图标网格配方书、Mindustry 合并页签、DSP 桑基图均成功。
- **尚未完成（用户反馈的后续项）**：更多游戏的汉化与社区汉化包核对；更多游戏获取提示/本地安装游戏语言资料挖掘；FOUNDRY/CivIdle/IndustryIdle/Factorio 的剩余徽章图标；更细的每游戏独立分类数据（本轮仅设施+标题+显式覆盖，未逐物品审计）；DSP 建筑造价上游缺失；Evospace/Endfield 等更多设备族的档位选择；未打包/推送/发布。

### v0.40 UI 可读性/响应式打磨与离屏冒烟矩阵（2026-12-26）

- **溢出防护**：`PackHost::addPage` 用无边框 QScrollArea 包裹每个 PackPage（widgetResizable、隐藏水平滚动条），小窗口/高缩放不再把左下主按钮或结果区挤出屏幕；常规 1480×920 无额外滚动条（冒烟尺寸正常）。
- **KPI 自适应**：`StatCard` 记录基线与当前文本，在 `setValue`/resize 时按 QFontMetrics 逐步缩小数值字号（最低约 S(13)px），DSP 的 `-1369200` 等长数值不裁切；PackPage 在宽度 < S(1240) 时把四张 KPI 由 1×4 切为 2×2；左侧配置卡宽度夹在 S(280) 与 34% 页面宽之间（最大 S(360)），为右栏让出空间。
- **配方书**：新增无外部依赖的 `FlowLayout`，7 个分类胶囊在窄宽/高缩放下自动换行；对话框尺寸在真实可用屏幕 ≥1024×700 时钳制到屏幕内；列表/网格切换的选中同步改为“隐藏视图信号忽略”，点击父分类或空白可清空选择；列表与网格增加 Enter/激活确认。
- **设置**：`PreferencesDialog` 宽度钳制到可用屏幕（最小 S(560)），QKeySequenceEdit 增加与输入框一致的主题样式；夜间配色映射补上选中文字 #1e1b4b→#e0e7ff，修正表格/树/网格选中项深色对比度。
- **页签顺序持久化**：QSettings `tabOrderV1` 记录拖动后的游戏分组顺序，启动、切换主题/缩放、开关拆分后按保存顺序重建；新出现/未知分组排到末尾。长按重排后同步保存，恢复到原顺序。
- **自动冒烟**：新增 `tools/ui_smoke.py`（Pillow 图像可读性/尺寸/颜色数检查；默认输出临时目录），并给 CLI 增加 `--settings-screenshot <png>`、`--settings-tab 0|1|2` 以便离屏渲染设置三页。16 项矩阵（DSP/FOUNDRY/Mindustry 合并、流向图、列表/网格配方书、设置三页；100/125/160%，浅/深）全部 PASS。
- **验证**：GCC13/Qt6.8.3 构建通过；CTest 2/2 passed（约 13s，旧断言全部保持）；旧 Python 113 tests OK；`python tools/ui_smoke.py` **UI_SMOKE PASS cases=16**（尺寸示例：DSP 100% 1480×920、125% 1850×1150、160% 2368×1472；设置 100% 700×612、125% 875×758）。
- **说明/未完成**：本轮完成的是自动化可读性与渲染冒烟 + 代码级响应式修补，未进行真实桌面人工逐像素审美验收，也没有接截图 OCR/控件矩形重叠报告；旧未调用的 `SettingsDialog` 仍保留作历史代码；快捷键冲突目前仍按“先到先得”提示，未做行内冲突高亮；网格名称两行省略委托未单独实现（已有 tooltip 与完整名称列在列表视图）。

### v0.41 真实窗口审批与控件裁切审计（2026-12-26，goal round 1）

- **目标与审批**：创建持续优化目标；按用户要求通过电脑控制授权打开最新构建真实窗口，但发现窗口已被其他会话操作（选中页签变化）且截图报尺寸变化中，未再发送点击/按键、未关闭窗口，后续继续离屏验证。
- **可重复控件裁切审计**：CLI 新增 `--ui-report <txt>`；`MainWindow::uiGeometryReport()` 遍历可见控件，按 QFontMetrics 检查 QLabel（单行/换行高度）、QPushButton、QCheckBox、QComboBox 的实际文字宽度，并检查非滚动区控件是否越出窗口。报告输出 WINDOW/ISSUES 明细。
- **审计发现并修复**：Evospace「Aluminium Block」在 125% 夜间需要 450px 而目标按钮仅 392px、100%/160% 同样裁切；Satisfactory「Portable Miner」125% 也裁切。`PackPage` 现在保存目标完整名称与图标，`refreshTargetText()` 用 QFontMetrics::elidedText 按按钮实际 contentsRect 扣掉图标、箭头、前后缀与安全边距后省略显示，完整名称放入 tooltip，并在 resizeEvent 布局完成后用零延时刷新。
- **冒烟扩展**：`tools/ui_smoke.py` 新增几何矩阵（9 个游戏 × 100%浅/125%深/160%浅 = 27 项），每项要求退出码 0 且报告 ISSUES 0。快速模式含 10 张截图 + 27 项几何全部 PASS；完整模式另含 6 张高缩放/暗色截图。
- **验证环境说明**：因真实窗口仍占用 `cpp/build/mingw/fbc_qt.exe` 导致链接 Permission denied，本轮在独立临时目录 `D:/tmp/fbc_build_r1` Release 构建并验证：`FBC_ROOT=<repo> QT_QPA_PLATFORM=offscreen fbc_qt.exe --selftest` 退出0、SELFTEST PASS；`python tools/ui_smoke.py --exe D:/tmp/fbc_build_r1/fbc_qt.exe --quick` → screens=10 geometry=27 全 PASS。默认构建目录需关闭占用窗口后执行 `cmake --build cpp/build/mingw` 更新。
- **局限**：审计只覆盖主窗口当前页，不含打开中的模态对话框与逐像素审美；夜间/弹窗仍依靠渲染冒烟与人工观感。

### v0.42 对话框裁切审计与图标网格自适应（2026-12-26，goal round 2）

- **审计扩展到模态对话框**：CLI 新增 `--ui-dialog book|prefs` 与 `--ui-dialog-tab N`，复用 `fbcAuditWidgetText` 检查配方书/设置窗口文字。配方书 7 组（`--ui-report` 报告均 ISSUES 0）。
- **修复设置页真实裁切**：
  - `PreferencesDialog` 外观页缩放说明长文本（needH 24/30/39px，实得仅 18/21/26px 一行）被压扁；设置 `desc->setMinimumHeight(S(42))` 后消除。
  - 修复该说明后暴露出预览 QLabel 仅得 4px 高（needH 35/43/56px）；给新对话框 `m_preview` 设置 `setMinimumHeight(S(58))` 与 Expanding/MinimumExpanding 策略，对话框自然高度 100% 666、125% 827、160% 1042；三页在各缩放/主题下复测 ISSUES 0。
- **图标网格名称自适应**：`RecipeBookDialog` 不再强制 `setUniformItemSizes(true)`；用 QFontMetrics 估算每种物品名称在 S(106)px 宽下换行高度，逐项设置高度并在包内取最大值统一 gridSize（宽 S(116)，高 max(S(112), S(74)+maxTextH)），避免英文长名称第三行被裁切；图标仍为真实 48px，未汉化琥珀色与 tooltip 保留。
- **冒烟脚本完善**：`ui_smoke.py` 始终给子进程设 `FBC_ROOT=ROOT`（临时构建也能找到 packs）；几何矩阵新增 14 项对话框审计。完整运行结果：**UI_SMOKE PASS screens=16 geometry=41**（27 主窗口 + 14 对话框全 issues=0）；临时构建 `D:/tmp/fbc_build_r1` 的离屏 selftest 再次退出0/SELFTEST PASS。
- **说明**：默认 `cpp/build/mingw/fbc_qt.exe` 仍被此前审批后打开的真实窗口占用，未关闭它；最新源码只在临时构建验证，提交后需关闭占用窗口重建默认目录。仍缺真实桌面逐张审美验收与网格自定义 delegate 的像素级测试。

### v0.43 重负载方案审计与表格悬浮全文（2026-12-26，goal round 3）

- **测试态方案注入**：CLI 新增仅用于截图/审计的 `--audit-target <id> --audit-qty <n> --audit-expand 0|1`，通过 `PackPage::auditPlan` 设置目标、数量与建材展开，便于对真实大方案做离屏几何检查。
- **重负载状态审计**：覆盖 12 组状态——DSP 宇宙矩阵(白糖) 6006×100 与 ×1000、建材展开开/关、100%浅/125%深/160%深；Endfield/FOUNDRY/Satisfactory/Factorio/CivIdle/IndustryIdle/Evospace/Mindustry 埃里克尔目标；全部主窗口控件裁切审计 ISSUES 0。含 DSP 长耗电数值、获取提示卡、短窗口滚动兜底均无标签溢出。
- **表格悬浮全文**：QTableWidget 默认对超长单元格省略，DSP 每座投入/产出等长配方清单易被截断且无全文。现在建筑表列0 tooltip 同时包含完整产线名、unit id、层级说明；列1/列2 tooltip 保留完整产出/投入文本；建材表 tooltip 包含完整物品名+id。
- **冒烟矩阵**：`ui_smoke.py` 的几何/对话框审计新增 5 项重负载 plan 状态；本轮 `--quick` 结果 **UI_SMOKE PASS screens=10 geometry=46**；临时构建 `D:/tmp/fbc_build_r1` 离屏 selftest 退出0/SELFTEST PASS。
- **说明**：默认构建仍被审批后运行中的真实窗口占用；未发送窗口输入。表格长文本目前通过 tooltip 与复制摘要保证可读，未做逐行自动换行增高。

### v0.44 快捷键逐行状态反馈与恢复默认补全（2026-12-26，goal round 4）

- **快捷键冲突可见化**：`PreferencesDialog` 快捷键与操作页每个 QKeySequenceEdit 右侧新增状态列（`keyStatus_<id>`），随 `keySequenceChanged` 实时刷新：绿色「已启用」、灰色「已禁用」（清空/×）、琥珀色「冲突：不生效」；冲突项 tooltip 指明与前面哪项共用组合键，与 `rebuildShortcuts()` 的“先到先得”规则一致。空键 tooltip 说明不会触发。
- **恢复默认补全**：设置窗口「恢复默认」现在同时标记重置配方书视图偏好；点「应用」后除主题/缩放/合并页签/快捷键外，`recipeBookView` 也恢复默认列表视图。
- **自检增强**：在设置对话框中实际改写 `key_summary.copy` 为 Ctrl+F → 断言状态含“冲突”；清空 → 断言“禁用”；恢复 Ctrl+Shift+C → “已启用”。新增 `SHORTCUTS live row status: enabled=yes conflictWarn=yes disabledWarn=yes result=ok`。
- **验证**：临时构建 `D:/tmp/fbc_build_r1` 重编通过；离屏 selftest 退出0、SELFTEST PASS（新断言与全部旧断言保持）；快捷键设置页 100%浅/100%深/125%深/160%浅 对话框裁切审计 ISSUES 0；`ui_smoke.py --quick` → **UI_SMOKE PASS screens=10 geometry=46**。
- **说明**：默认构建仍被先前打开的真实窗口占用；未发送真实窗口输入。旧未调用 SettingsDialog 仍保留。

### v0.45 审计模式彻底隔离真实用户设置与窗口几何（2026-12-26，goal round 5）

- **发现隐患**：`--ui-report` 之前只在 selftest 名称空间隔离；单独跑几何审计时仍会读取真实 QSettings（主题/缩放/快捷键/tabOrder）并在 offscreen 中尝试恢复真实窗口几何，导致不同机器结果受用户配置影响，也可能触碰真实配置。
- **修复**：main 中把 `!uiReportPath.isEmpty()` 与 `--selftest` 同等切到 `FactoryBalancingCalculatorSelfTest / QtPrototypeSelfTest` 名称空间；`MainWindow` 的 `m_restoreUiState` 条件增加 `uiReportPath.isEmpty()`，审计只使用本次显式参数、不读取也不写真实窗口几何/会话。
- **效果**：几何审计现在使用实际首选窗口尺寸：100%=1480×920、125%=1850×1150、160%=2368×1472（此前 offscreen 会误入几何恢复分支而夹到 1120×774 等较小尺寸）。更大真实尺寸下重新验证仍无裁切。
- **验证**：临时构建 `D:/tmp/fbc_build_r1` 重编通过；离屏 selftest 退出0/SELFTEST PASS；DSP 白糖×100 125%深色窗口 1850×1150 ISSUES 0、FOUNDRY 160%浅色 2368×1472 ISSUES 0；`ui_smoke.py --quick` → **UI_SMOKE PASS screens=10 geometry=46**（全部 46 项几何审计在隔离模式下通过）。
- **真实窗口只读检查**：已获准的窗口仍在运行；再次尝试只读 CUA 截图仍返回 `WINDOW_CHANGED: The window size changed during capture; capture the window again`，未发送任何输入、未关闭窗口。默认构建仍待窗口释放后重建。

### v0.46 测试状态隔离修复与 UI 收敛复验（2026-12-26，goal round 6）

- **最终复验发现真实测试隐患**：加入隔离后的 `--ui-report` 运行过多次后，CTest 的 `fbc_qt_selftest` 出现 `STATE retention ... retainedAfterScale=FAIL` 与 `SESSION ... expand=true result=FAIL`；直接重跑也复现。原因是测试专用 QSettings namespace 只做了“切换”但从未清理，之前某次运行残留的 `sessionStateV1` 被 selftest 启动时读入，导致页面初始 expand=true；随后 selftest 的备份/还原又把这个被污染的值留存下来，形成自锁。
- **修复**：main 在 selftest 或 `--ui-report` 模式下切到 `FactoryBalancingCalculatorSelfTest / QtPrototypeSelfTest` 后立即 `QSettings testSettings; testSettings.clear(); testSettings.sync();`。只清理测试专用 namespace，不触碰真实用户配置（真实 namespace 为 `FactoryBalancingCalculator/FactoryBalancingCalculatorQtPrototype`）。
- **复验证据**：临时构建 `D:/tmp/fbc_build_r1` 重编通过；直接 `--selftest` 退出0/SELFTEST PASS（STATE 两项 ok、SESSION expand=false ok）；`ctest --test-dir D:/tmp/fbc_build_r1` **2/2 passed**；紧接着跑 `ui_smoke.py --quick` → **UI_SMOKE PASS screens=10 geometry=46**；再跑一次 ctest 仍 **2/2 passed**（core 0.01s、Qt selftest 13.54s），证明审计不再污染后续测试。旧 Python 113 tests 此前复跑 OK（本轮未改数据/旧版）。
- **收敛结论**：按计划标准，连续多轮矩阵审查无阻断/重要 UI 项，核心 selftest 与 46 项离屏几何/对话框审计全部通过。剩余均为已记录次要项/环境限制：默认构建被此前打开的真实窗口占用、CUA 截图持续报 WINDOW_CHANGED 未做人工像素验收、未调用的旧 SettingsDialog 仍在源码中、模式对话框逐像素美术观感未自动判定。目标可标记完成，后续新反馈再开新目标。

### v0.47 用户晚间反馈第一批：真实游戏图标、页内配方书切换、显式调整顺序、懒加载图标（2026-12-26，新目标 round 1）

- **真实游戏页签图标（已装游戏）**：用 Windows 关联图标提取本机 Steam 已安装的 FOUNDRY / DSP / Mindustry / CivIdle / IndustryIdle / shapez 可执行文件真实图标，LANCZOS 放大为 128×128 写入 `icons/games/`；替换之前的字母渐变徽章。Satisfactory、Factorio 本地未安装，网络仅取到窄幅 Steam 胶囊图，暂未替换；Endfield/Evospace 沿用现有真实上游素材（Evospace 为上游机器图标非 Logo），待补真正游戏图标。
- **配方书切换器移位**：删除全局悬在页签上方的「配方书 / 星球」栏；`PackHost` 内部、当前游戏标签页内的内容顶部新增「配方书」分段胶囊按钮（如 Mindustry 塞普罗 / 埃里克尔），视觉上明确属于当前游戏页；拆分模式单页自动隐藏。
- **移除抽象页签手势**：`FbcTabBar` 的短拖滑动、长按 1s 环形蓄力、拖动重排全部停用；页签只响应普通点击（需要时点击标准溢出箭头）。新增 `wheelEvent` 吞掉滚轮，杜绝滚轮切换游戏页签。
- **最右端「调整顺序」按钮 + 小窗口**：`QTabWidget::setCornerWidget` 在页签栏最右侧提供「调整顺序」；打开 `TabOrderDialog` 列表，通过「上移」「下移」「恢复默认顺序」「应用」显式调整，复用持久化 `tabOrderV1`。字体间距随 UI 缩放；主题补充按钮/列表浅深色样式。
- **缓解选物品卡顿第一步**：RecipeBookDialog 不再构造时同时解码每个物品的 36px 列表图标与 48px 网格图标；网格项先只建文字，切换到网格或筛选露出时才按需加载 48px 图标，减少大包打开配方书时的同步图标开销。
- **自检更新**：旧 TABS swipe/hold 断言退役（代码保留但 if(false)），新增 `TABS interaction: wheelIgnored=yes dragDoesNotReorder=yes orderDialogMovesAndRestores=yes result=ok`；PACK_GROUPS 改为断言 PackHost 内部切换条。临时构建 `D:/tmp/fbc_build_r1` 重编通过；离屏 selftest 退出0、SELFTEST PASS；Mindustry/FOUNDRY160%/DSP125% 主窗口几何审计 ISSUES 0；离屏渲染新版合并 Mindustry 截图成功。
- **尚未完成（后续轮次）**：剩余 Satisfactory/Factorio/Evospace 等真实图标；汉化补齐与社区源核对；界面中英语言切换 + 首次启动语言选择（当前 UI 文案仍为中文硬编码）；目标产物多选模式及图标尺寸调整；卡死根因的完整定位（懒加载仅降低开销，尚需真实交互复现/压力测试）；默认构建仍被旧真实窗口占用。

### v0.48 新反馈目标 round 1：Mindustry 官方中文名接入（2026-12-26）

- **汉化进展（Mindustry）**：新增 `tools/import_mindustry_i18n.py`，从本机已安装 Steam 版 Mindustry 的 `jre/desktop.jar!bundles/bundle_zh_CN.properties`（SHA-256 dc119562…）读取官方简体中文名称，生成 `knowledge/i18n/mindustry.json`：22/22 物品、18/18 使用到的建筑、18 个产线单元显示名全部有官方中文（如 phaseFabric 相织布、phase-weaver 相织布编织器、liquid-oil 石油）。仅保存名称映射与来源哈希，不再分发游戏本体。
- **加载器通用化**：`fbcLoadPack` 的 `knowledge/i18n/<pack>.json` 除原有 items 外，可选读取 buildings / units 映射；unit 显示名更新为中文，物品来源标题支持顶层 source_title（官方游戏语言包）与条目级来源。UI 的配方书 tooltip / 目标元信息不再硬编码“Official Factorio Wiki”，有 revision 显示来源标题+rev，无 revision 的官方语言包明确显示来源文件名。
- **效果**：Mindustry 塞普罗 17/17、埃里克尔 12/12 物品已汉化，配方书/主界面/结果表/摘要中机器名与物品名均为中文，不再标黄“未汉化”；Factorio 66/194 原有 Wiki 译名断言保持不变。其他包汉化缺口仍待后续（Satisfactory 0、Factorio 128、CivIdle、IndustryIdle、Evospace 等）。
- **验证**：临时构建重编通过；离屏 selftest 退出0/SELFTEST PASS，新增断言 `CHECK mindustry official-zh serpulo=17/17 erekir=12/12 phaseFabric=相织布 unit=相织布编织器`。
- **仍未完成**：界面中英语言切换、首次启动语言选择、多目标选择、卡死根因完整定位、其余游戏真实图标。界面文案仍是中文硬编码。

### v0.49 新反馈目标 round 2：全部页签改用真实游戏图标素材（2026-12-26）

- **补齐剩余页签图标**：从官方站点获取 Factorio（factorio.com/static/img/favicon.ico）、Satisfactory（satisfactorygame.com/favicon.ico）、Endfield（endfield.gryphline.com/favicon.ico）官方 favicon，转 128×128 RGBA 写入 `icons/games/`。结合 v0.47 从本机 Steam 已安装游戏 exe 提取的 FOUNDRY/DSP/Mindustry/CivIdle/IndustryIdle/shapez，当前所有可见游戏页签均为真实游戏图标/官方素材；Evospace 仍为上游 MIT 图集里的 Copper Macerator 机器像素图（真实游戏素材但非 Logo，后续有可靠 Logo 可替换）。旧的字母渐变占位图已全部退出可见页签。
- **验证**：临时构建下 `ui_smoke.py --quick` → **UI_SMOKE PASS screens=10 geometry=46**（Mindustry 中文名称/单元名替换后各游戏主界面、配方书、设置三页仍无裁切）；此前 selftest 退出0/SELFTEST PASS（含 Mindustry 官方中文断言）。
- **仍未完成**：界面中英语言切换与首次启动语言选择、目标产物多选、卡死根因完整定位、Satisfactory/Factorio/CivIdle/IndustryIdle/Evospace 的进一步汉化。

### v0.50 默认构建恢复最新、CTest 正式复验（2026-12-26，新反馈目标 round 3）

- 旧真实窗口已关闭，不再锁定 `cpp/build/mingw/fbc_qt.exe`；执行 `cmake --build cpp/build/mingw` 成功链接最新 v0.49 源码（exe 1,384,503 字节，20:14 更新）。
- `ctest --test-dir cpp/build/mingw --output-on-failure`：**2/2 passed**（fbc_core_tests 0.08s、fbc_qt_selftest 13.67s）；`python tools/check_packs.py mindustry` OK（22 物品/18 建筑/18 单元/13 本地化项）。现在可直接从默认目录运行最新界面：真实游戏页签图标、页内配方书胶囊、调整顺序按钮、Mindustry 官方中文名。
- 仍未完成：界面中英语言切换/首次启动语言选择、多目标选择、卡死根因完整复现、其余汉化与 Evospace Logo。

### v0.51 移除两条无意义的页签基线（2026-12-26，用户追问）

- **定位**：对用户 1920×1040 截图逐行取色，发现两条 #a0a0a0 横线：① 主游戏页签条下方（只从圆角胶囊间隙露出，y≈211）；② 内层「明细视图 / 流向图（桑基）」页签条下方（y≈542，x≈612-1897 长线）。它们是 Qt Windows 风格 QTabBar 默认绘制的 base line，不是设计元素，没有功能。
- **修复**：主题 QSS 增加 `QTabBar { qproperty-drawBase: 0; }`；内层 `m_viewTabs->tabBar()` 显式 `setDrawBase(false)` 与 setExpanding(false)。主 FbcTabBar 原本已 setDrawBase(false)，QSS 属性进一步确保样式表下不绘制。
- **验证**：默认 `cpp/build/mingw` 重建成功，CTest **2/2 passed**（core 0.04s、Qt selftest 14.43s）。以批准权限启动重建后的真实窗口仅做只读 CUA 截图，仍遇 WINDOW_CHANGED 无法取图；按工具规范已仅关闭本次自己启动的验证窗口。离屏 Fusion 截图原本不显示该原生线，最终真机视觉请以新默认程序为准。

### v0.52 新反馈目标 round 4：配方书列表图标也改懒加载（2026-12-26）

- **卡顿减压继续**：QTreeWidget 创建时不再给全部物品立即解码 36px 图标；仅当分类展开（含搜索/筛选使其展开）且子项可见时由 `itemExpanded` 信号与 `ensureTreeIcons()` 按需加载；折叠分类和隐藏匹配项不耗图标解码。配合 v0.47 的网格 48px 懒加载，打开配方书首屏只解码默认展开分类的可见图标。
- **自检新增**：DSP 配方书打开时 172 个物品中初始仅加载 129 个树图标（最终产物+中间产物展开），其余按需加载；`BOOK view toggle ... initialTreeIcons=129 ... lazyOk=yes result=ok`。`ctest --test-dir cpp/build/mingw` 在默认构建重建后 **2/2 passed**（core 0.05s、Qt selftest 13.97s），SELFTEST PASS。
- **说明**：这是性能与卡顿风险降低，不宣称已完全复现/根治用户遇到的无响应；后续仍需真实交互压测与事件循环阻塞定位。默认 `cpp/build/mingw/fbc_qt.exe` 已包含本改动。

### v0.53 Mindustry RTS 战斗单位接入（2026-12-26，用户新需求）

- **数据**：`tools/extract_mindustry.py` 新解析上游 `Blocks.java`（快照 `data/_dl/mindustry_blocks_units.java`，sha256 d7d0b7d5dc3b543b…）的 UnitFactory `UnitPlan` 与 Reconstructor `upgrades`：
  - Serpulo 35 个：陆军/空军/海军工厂生产尖刀、爬行者、新星、耀斑、单子、利索、Retusa；数增级/多幂级/多幂级/无量级重构厂逐级升级到战锤、天蝎、死星等。
  - Erekir 9 个：坦克/舰船/机甲制造厂生产围护、挣脱、天守，坦克/舰船/机甲再重构厂与高级再重构厂升级循迹/遮蔽/天赐及准绳/消散/天灾。
  - 合计 **44 个战斗单位**物品（id `unit-<name>`），新增 14 个建筑/产线；mindustry 包由 22 物品/18 建筑/18 单元扩为 **69 物品/32 建筑/62 单元**（含 3 个冷却液/氢/氮伪物品用于重构厂连续消耗）。制造厂速率 = 3600/建造 ticks；单件物料按每分钟产出等比折算；重构每次升级消耗 1 个下级单位 + 物品成本（折算到每分钟）+ 连续冷却液速率，耗电记为负。UnitAssembler 的墙体+载荷组合单位暂未纳入（缺墙体物品/载荷语义）。
  - 独立战斗单位分类 `CatUnit=6`「战斗单位（RTS 作战单位）」，配方书新增「战斗单位」筛选胶囊与分组；核心按多级 BOM 自动规划，例如目标战锤×10 会自动得到数增级重构厂×2、陆军工厂造尖刀×3 及硅/铅/煤/石墨上游。
- **汉化与图标**：`import_mindustry_i18n.py` 扩展读取官方 bundle 的 unit.* / liquid.* / 新建筑名：物品 69/69 全部中文（尖刀、战锤、天蝎、死星、围护、准绳…），战斗产线显示名如「陆军工厂－尖刀」「无量级单位重构工厂－死星」。`import_mindustry_unit_icons.py` 从 Anuken/Mindustry 上游 GPLv3 sprites/units 下载 44 个真实单位图标（原始缓存 `data/_dl/mindustry_unit_sprites/` 212KB），128px 写入 `icons/mindustry/unit-<name>.png`。
- **验证**：默认构建重建成功；`ctest` **2/2 passed**，selftest PASS，新断言 `CHECK mindustry combat-units serpulo=35 erekir=9 dagger=陆军工厂－尖刀 daggerZh=尖刀 producer=4 ok` 与 `MIND combat-unit plan target=unit-mace x10: additive-reconstructor::dagger-to-mace×2, ... ground-factory::dagger×3 ... result=ok`；`tools/check_packs.py mindustry` OK（69/32/62/57 产出/0 问题）；旧 Python 113 tests OK；Mindustry 配方书列表/图标网格与主界面几何审计 ISSUES 0。
- **限制**：冷却液/氢/氮作为自然资源伪物品尚无可扩建产出配方（获取提示待补全），UnitAssembler 产物（如征服、颠覆等）与新版额外单位待后续；产线速率来自上游 master 快照，若与本机旧版存在差异需以游戏版本为准。

### v0.54 目标产物多选模式（2026-12-26，新反馈目标 round 5）

- **配方书多选**：`RecipeBookDialog` 搜索行新增「多选模式」可切换按钮；开启后列表树与图标网格物品显示复选框，两视图勾选状态双向同步；双击切换勾选，底部按钮变为「选择 N 种目标」，信息行显示已勾选数量；单选模式完全保持原行为。新构造参数支持初始已选目标/直接以多选打开。
- **PackPage 多目标**：新增 `m_targetIds` 与 `setTargets()`；目标按钮多选时显示「已选 N 种目标」，下方用 FlowLayout 排小图标标签（24px 图标+名称，点击可移除单个目标），单选仍保持原 38px 大图标；当前数量输入作为**每种目标的共同增量**，结果标题显示「N 种目标 · 每种 ×qty」。核心 `fbc::plan` 一次传入多个 Amounts 目标并合并建筑/电力/建材/副产物，`unitDepths` 从全部目标出发排层级。
- **摘要与持久化**：多目标摘要输出「目标（N 种）：A、B · 每种 ×qty /周期」；`PageState`/`sessionStateV1` 新增 `targets` 数组，主题缩放重建/关闭重启保留多目标（旧单 target 会话兼容），「恢复本页默认」回到单选默认目标。
- **自检新增**：DSP 配方书多选模式初始勾选 1101/1201 checkoutCount=2；`selectTargetsForTest({"1101","1201"},10)` 核心 targets=2、总建筑9、摘要含「目标（2 种）」；`MULTI target: bookedChecked=2 targets=2 plannedTargets=2 buildings=9 summaryGrouped=yes result=ok`。默认构建重编，CTest/离屏 selftest SELFTEST PASS，原有单选全部断言保持。
- **说明/限制**：当前多目标共用同一个“每种目标增量”，尚未为每个目标分别设置不同数量；交互控件的真实桌面手感尚待人工验收。

### v0.55 真实窗口交互复测：FOUNDRY 配方书切网格/多选保持响应（2026-12-26，新反馈目标 round 6）

- 通过已获准的电脑控制，对默认构建（v0.54）做真实窗口交互：启动后读取无障碍树，Invoke 目标按钮打开 FOUNDRY 配方书（902×732）；再 Invoke「图标网格」（等待 2.5s）、Invoke「多选模式」（等待 1.8s）。窗口标题与内容正常更新：出现「多选模式：已勾选 1 种目标，确认后一起配平」与「选择 1 种目标」按钮，对话框与主窗均持续可读，无卡死。随后 Invoke「取消」并关闭本次自启的主窗口，窗口列表清空，未遗留进程。
- 与 v0.47 网格图标懒加载 + v0.52 树图标懒加载合计：FOUNDRY 这类 541 物品大包在本次真实交互序列中未复现卡死；但仍不能证明所有触发路径（快速连续切换、其他大包/真实鼠标事件）已完全解决，后续继续压力测试。
- 本轮仅验证并更新文档，默认构建已是 v0.54 无需重编。

### v0.56 新反馈目标 round 8：首次启动语言选择与界面语言开关（英文预览基础）（2026-12-26）

- **首次启动选择**：真实交互启动且 QSettings 无 `uiLanguage` 时弹出双语 `LanguageDialog`（简体中文完整 / English Preview），选择写入 `uiLanguage` 后续启动不再询问；自动化 selftest/截图/审计模式强制中文、不弹窗、不污染真实设置。
- **设置语言切换**：外观与缩放页顶部新增「界面语言 / Language」卡片，两枚可切换按钮；点应用后写 `uiLanguage`、即时刷新主窗外壳并重建页面。恢复默认会把语言恢复为简体中文。
- **当前英文预览范围（诚实标注）**：已翻译主窗口外壳——窗口标题、主标题/副标题/版本徽章、Settings、Data sources、Reorder、底部说明；`PreferencesDialog` 的语言卡片为双语。**仍未翻译**：游戏页左侧配置/KPI/表格标题与提示、配方书、设置其余卡片、关于页长文等大部分内部文案，因此 English 选项明确标注 Preview，不宣称完整英文版。
- **自检**：临时切换 `gUiLang=en` 调用 `applyChromeLanguage()` 断言 Settings/Data sources/Reorder/标题为英文，再切回中文断言恢复；`LANGUAGE shell preview: english=ok chinese=ok result=ok`，SELFTEST PASS；默认构建重编成功。
- **后续**：继续把 PackPage/RecipeBookDialog/PreferencesDialog 文案抽成中英词条，直到 English 不再是预览；其余挂账同前。

### v0.57 新反馈目标 round 9：英文预览扩展到主配平页并做溢出审计（2026-12-26）

- **更多英文词条**：PackPage 左栏（规划新产能、Target item(s)、Target increase / cycle、items / cycle、Quick、Also plan material lines、机器等级偏好、计算口径、Generate plan、快捷键提示）与结果区（Balancing result、Copy summary/Copied、Reset page defaults、Offline · live、New buildings/Net new power/Building materials/By-products 及单位说明、Buildings to add、四个表头、Building materials、Details/Flow (Sankey)、none needed、N line types、no extra materials、副产物提示/多目标结果标题/单目标结果标题）均已走 fbcT 中英词条；新加 `--ui-language en` 仅用于截图/审计。
- **英文布局实测修复**：首次英文几何审计在 DSP100%、Evospace125%深色、Mindustry160%、FOUNDRY100%深色均发现 6 处裁切：主标题/副标题/页脚过长、Target increase (net per cycle)、Include building materials…、Tip…。缩短英文文案为 Factory Balancer、Offline balancing for factory games · read-only、Target increase / cycle、Also plan material lines（完整说明移入 tooltip）、Enter / Generate = refresh、紧凑页脚后，四组均 **ISSUES 0**，中文界面不受影响。
- **验证**：默认构建重建成功；selftest PASS（LANGUAGE shell preview english=ok chinese=ok；全部中文断言保持）。英文仍为 Preview：配方书/设置其余/关于/获取提示/摘要正文等尚未翻译，后续继续。

### v0.58 新反馈目标 round 10：配方书英文预览与英文布局审计（2026-12-26）

- **RecipeBookDialog 英文**：窗口标题/标题/统计副标题/搜索占位、列表视图/Icon grid、Multi-select、8 个筛选胶囊（All/Final/Intermediate/Natural/Buildings/Combat units/No recipe/Special）、表头 Item/ID/Category、按游戏分类英文标题（新增 `fbcUiCategoryTitle`）、未汉化标记、阶段目标等级、双击提示、Cancel/Use this item、多选/单选已选提示等均走 fbcT。中文默认输出保持不变。
- **英文弹窗几何审计**：`--ui-language en --ui-dialog book`：FOUNDRY 列表 100%浅色、DSP 图标网格 125%深色、Mindustry 列表 160%浅色均 **ISSUES 0**。
- **自检**：默认构建重建成功；SELFTEST PASS（BOOK/MULTI/LANGUAGE 等旧断言全部通过）。
- **仍为 Preview**：配方书部分长 tooltip（分类解释、中文名来源说明等）、设置其余卡片、关于页、获取提示、方案摘要正文等仍是中文，后续继续补齐；核心新反馈项均已有落地版本，目标仍需收尾英文完整度后再评估完成。

### v0.59 新反馈目标 round 13：方案摘要英文预览（2026-12-26）

- **摘要正文英文**：`PackPage::summaryText()` 的标题、Game、单/多目标行、New buildings、Net new power/Estimated equipment draw/电力未建模、Building materials/Construction cost 未收录、By-products、Building list、每项「- 机器 ×N: 产出 ← inputs /cycle」与离线声明均走 fbcT。用户切到 English Preview 后点「复制方案摘要」/Ctrl+Shift+C 得到的不再是中文正文（物品/机器名仍按其本地化名称显示）。
- **自检**：英文模式同时断言摘要含 `[Balancing Calculator`、`Game: `、`New buildings: `、`Building list:`、`Offline calculation`；默认中文摘要原断言（含样例 198 字符）全部保持。默认构建重编成功，SELFTEST PASS（LANGUAGE shell preview english=ok chinese=ok）。
- **仍为 Preview**：设置/关于/获取提示/部分 tooltip 与旧帮助仍中文；其余游戏汉化、卡死更多边界压测尚未完成。

### v0.60 新反馈目标 round 14：设置窗口英文预览与高度自适应（2026-12-26）

- **设置英文**：PreferencesDialog 窗口标题、三页签（Appearance & scale / Shortcuts & controls / About）、界面缩放标题与说明、预览文本、配方书/页签分组标题与拆分复选框、底部说明、Reset defaults/Cancel/Apply 均已英文化；主题卡片和快捷键行/关于正文仍为中文，继续标注 Preview。
- **英文实测裁切修复**：审计发现英文设置页 4 处溢出（缩放说明/预览 QLabel 高度不足、拆分复选框英文过长、分组说明被压扁）；已将缩放说明最小高调到 S(58)、预览 S(84)、英文复选框缩为「Split every recipe book into its own tab」、分组说明 minHeight S(44)。
- **设置窗口高度自适应**：内容变高后对话框曾达 879/1093/1380px；外观页放入无边框 QScrollArea，并设首选高度 S(880)（上限为可用屏幕高-S(24)，最小 S(520)）。100%离屏得到 700×776，125%深色 875×770，160%浅色 1120×832，内容超出时在页内滚动而非撑出屏幕。
- **验证**：默认构建重建成功；中文/英文外观页 100%、英文125%深色、160%浅色对话框几何审计 **ISSUES 0**；SELFTEST PASS（SETTINGS tabs=3 aboutGlossary=ok；LANGUAGE 等保持）。

### v0.61 新反馈目标 round 15：设置主题/快捷键说明英文预览与多缩放审计（2026-12-26）

- **继续补英文词条**：fbcShortcutSpecs 的动作名与解释（Open settings / Open recipe book / Copy plan summary / Reset page defaults / Switch to tab N + 说明）改走 fbcT；PreferencesDialog 英文模式下主题标题/说明改为 Theme、Light/Dark mode 及可读说明；分组说明改为英文。快捷键状态标签沿用英文模式自动显示。
- **验证**：默认构建重编成功；英文设置三页几何审计——外观100%浅色、快捷键100%浅色、快捷键125%深色、快捷键160%浅色、关于160%深色均 **ISSUES 0**；SELFTEST PASS（SETTINGS、SHORTCUTS live row status、LANGUAGE 等全部通过）。
- **仍为 Preview**：设置中操作方式/快捷键页顶提示、关于页长文、Reset 按键 tooltip 仍中文；游戏内外获取提示与其它游戏汉化未完成。

### v0.62 新反馈目标收尾验证与结果汇总（2026-12-26）

- 最终验证（默认构建 v0.61）：`ctest` **2/2 passed**（fbc_core_tests 0.05s、fbc_qt_selftest 12.95s）；旧 Python **113 tests OK**；`tools/check_packs.py` mindustry OK（69物品/32建筑/62单元/0问题）；`ui_smoke.py --quick` **UI_SMOKE PASS screens=10 geometry=46**。
- 新反馈六项落地情况：①配方书切换移入游戏页内部胶囊按钮；②Mindustry 官方中文 69/69 + 中文战斗单位名称，首次启动双语语言选择+设置语言开关，英文覆盖主外壳/主配平页/配方书主体/设置主要卡片/摘要正文（仍标 English Preview，关于长文/部分提示未译）；③可见页签全部真实游戏图标；④图标树/网格懒加载减压，真实窗口 FOUNDRY 打开→切网格→开多选保持响应，未完全证明所有卡死路径；⑤多目标勾选与同时配平、小图标标签（共用每种数量）；⑥移除滑动/长按/滚轮切页签，改最右端「调整顺序」小窗口；并额外接入 Mindustry 44 个 RTS 战斗单位配方/图标/中文名。
- 后续非阻断遗留：英文剩余长文、其他游戏翻译数据、逐目标数量、更多压力测试与真实设备人工观感验收。

## 尚未完成 / 下一步

1. 继续打磨 Qt UI：真实运行反馈、主题/暗色模式、空状态/提示、表格列宽自适应、键盘导航、页签拖拽的进一步插入指示。
2. 完善数据层：补齐中文译名、解析 modifiers（增益）、建筑/资源按游戏展示、更多 Python 版功能的移植；CLI 与 Python 全量对拍。
3. `advice.py`、`sankey.py`、`shapez.py` 等模块按优先级逐步迁移（Python 版始终可作为 oracle）；
4. 用 `windeployqt` 打包并发布新的原型构建（当前构建目录 `cpp/build/` 被 gitignore，未入仓库）。

## 设计原则

- 纯计算核心不依赖 GUI、Qt、网络或游戏进程；数据包仍用现有 JSON 格式。
- C++ 核心是 Python 版的移植/后继，不改变既有选线、取整、抵扣规则。
- UI 缩放只在设置中提供，不用 Ctrl+滚轮；外层面板与内层内容共用同一倍率。
- 工具链：`D:\devtools` 下有 GCC 13.1.0、Qt 6.8.3 mingw_64 Widgets/Gui/Core/Svg、CMake 4.5.1、Ninja 1.13.2、GDB 11.2；用户 PATH 与 `CMAKE_PREFIX_PATH` 已设置，详见 `D:\devtools\README.md`。
