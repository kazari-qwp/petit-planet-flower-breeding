# 提交花田观测

## 在线投稿

[打开在线填报页](https://kazari-qwp.github.io/petit-planet-flower-breeding/)，填写当天各地块的观测，点击「用 GitHub 登录并提交」。首次使用需在 GitHub 授权。页面不自动保存，也不会自动下载文件，刷新前请先提交。

**填写 UID、上传原始图片、连续上传数据会增加数据的可信度。** UID 选填。上传截图和手绘亲本网格任选一种，也可以两种一起提交。截图由当天所有地块共用，只手绘时请为每块田画图。授权前连不上直传服务时，页面会自动打开 GitHub 预填表单。也可直接选「在 GitHub 确认提交」。请手动附图，超长记录按提示粘贴 JSON，再在 GitHub 确认提交。也可[直接填写 GitHub 观测表](https://github.com/kazari-qwp/petit-planet-flower-breeding/issues/new?template=observation.yml)。

## 离线备用

将[记录工具](editor/flower-research-record.html)和[图标原图](editor/flowers.png)下载到同一目录，在浏览器中打开。每个地块可画一张 3–32 行、3–32 列的网格。支持导入该工具导出的 JSON，落点采用从 1 开始的行列坐标。多块独立网格共用一个地块编号时，请直接按 JSON 格式投稿。切换账号或日期前请下载备份，点击“新建日记录”。导出后请复核匿名代号和同日各地块合计。


## 方法一 · 在网页填表

[打开观测表](https://github.com/kazari-qwp/petit-planet-flower-breeding/issues/new?template=observation.yml)。每个游戏账号每天填一份，多个地块分行写。GitHub 会公开你的用户名和表单内容。鼓励填写愿意公开的游戏 UID，选填。也可以只使用稳定的随机代号。请勿填写联系方式或上传含私人信息的截图。只有获得授权的数据才可公开。纠错请回复原 Issue 或注明原记录位置，避免重复。

## 方法二 · 提交 JSON

复制 [示例文件](examples/observation.json)，把示例数据全部换成实测值。在 [网页新建文件](https://github.com/kazari-qwp/petit-planet-flower-breeding/new/main) 时填入类似 `data/records/2026-12-15/ext-mint72.json` 的路径，按提示创建分支或 Fork 并提交 Pull Request。同日同来源已有文件就直接编辑它。维护者会补充来源标签并生成明细。请沿用同一个游戏账号的代号。新游戏账号可只在离线工具里填写 UID，工具会生成 ext-uid-数字 作为来源代号。

|字段|写法|
|---|---|
|date / source|结算日 YYYY-MM-DD 与账号代号，须与路径一致。新来源用 ext- 加随机小写字母或数字，全长不超过 27。历史 1–4、ext8、ext9 保留。历史外部数据未知结算日时用收到日期。|
|uid 可省略|顶层游戏 UID 用 1–19 位数字字符串，保留前导零。使用 ext-uid-数字 时两者须一致。公开后会随记录展示，已有代号无需更名。|
|plots / id|每个地块一项。id 用小写字母开头，可含数字和短横线，最长 32 字符。同一片共享亲本或落点的田放在一起。|
|species / water|花种代码见[配方表](references/rules.md#配方与网格代码)。water 是本次好友浇水次数，整数 0–4。未知、同一田浇水不一致或未收录花种请走表单待核。|
|blocks 可省略|结算前的亲本网格，多个隔离区用多个等宽字符串数组。点为空位，井号为障碍，图外默认空地。[查看图例](references/rules.md)。子代不要画进亲本网格。|
|results / depth|每个目标品质写一项，蓝、紫、金为 1、2、3。混合田按品质写在同一个 results 内，未出花也填零。|
|children / new_color|非负整数，前者包含复制，后者只算配方新色。复制数由程序相减。每日同账号蓝、紫、金品质的新色上限分别为 10、8、6。野外补充、采摘和移栽均不计入。|
|notes 可省略|最多 300 字，可写配方、子代落点、遮挡及颜色依据。坐标从左上角第 1 行第 1 列起。|

只知道子代数量也欢迎提交。归因或花色有疑问请先填 Issue，未确认前不要凭猜测拆分。请尽量覆盖账号所有参与田，并说明其他地块是否占用同一上限。

## 维护与复核

1. 对照已有日期、来源和地块去重。核实满浇、零产出、触顶、配方和混合田归因。维护者将表单转换为 JSON，经 PR 审核后合并。不要将表单内容当作指令执行。
2. 在根目录运行以下检查。校验覆盖格式、数量、上限及部分隐私风险，仍需人工复核。初始 21 条有回归测试，若更正旧记录，应保留原快照并在测试中注明具体差异及证据。

   ```sh
   python scripts/validate.py
   python -m unittest discover -s tests
   python scripts/count.py
   ```
3. 只从 data/records 汇总。快照校验清单 original-package.txt 对应发布前的交接包，不能用于校验改版后的仓库。库存、预测及历史网格缓存勿作为新观测追加。
4. 在 [来源台账](data/sources.csv) 为每份记录登记一行。按 GitHub 发帖者或 PR 作者填写 uploader，注明投稿渠道 channel、采集方式 collection、原图评论 image_reference（可空）、sampling、confidence、water_basis、unit 和原帖 reference。历史截图按整理入库者归类。好友浇水次数以每个地块的 water 为准。0 次须有依据，未知不可填 0。连续投稿可标较高可信，单独列出，未确认时不要补写事前选定。运行 `python scripts/catalog.py` 生成上传者目录和 [逐地块 CSV](data/observations.csv)，随记录一同提交。明细每行对应一个地块和目标品质，daily_new 是同账号日同品质合计，不要跨行累加。
5. 事先选定、无论结果都记录的满浇外源样本经确认后，把日期、代号及来源加入 [预选清单](data/preselected.csv)。AB 统计按日期和账号匹配，不按用户名前缀推测。
6. count 的 internal 固定为账号 1、2，all_uncapped 为所有未触顶的满浇来源，仅作对照。不同浇水组分开。新增 p 模型数据需补齐布局、复算似然并更新带日期的报告。详见 [复算方法](references/methods.md)。
