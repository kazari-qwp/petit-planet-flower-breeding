# 提交花田观测

## 方法一 · 在网页填表

[打开观测表](https://github.com/kazari-qwp/petit-planet-flower-breeding/issues/new?template=observation.yml)。每个游戏账号每天填一份，多个地块分行写。GitHub 会公开你的用户名和表单内容。请使用随机游戏账号代号，不要填写昵称、UID、联系方式或上传原始截图。只有获得授权的数据才可公开。纠错请回复原 Issue 或注明原记录位置，避免重复。

## 方法二 · 提交 JSON

复制 [示例文件](examples/observation.json)，把示例数据全部换成实测值。在 [网页新建文件](https://github.com/kazari-qwp/petit-planet-flower-breeding/new/main) 时填入类似 `data/records/2026-12-15/ext-mint72.json` 的路径，按提示创建分支或 Fork 并提交 Pull Request。同日同来源已有文件就直接编辑它。无需改 CSV。每个账号选一个不冲突的随机代号，以后沿用。

|字段|写法|
|---|---|
|date / source|结算日 YYYY-MM-DD 与账号代号，须与路径一致。新来源用 ext- 加随机小写字母或数字，全长不超过 27。历史 1–4、ext8、ext9 保留。历史外部数据未知结算日时用收到日期。|
|plots / id|每个地块一项。id 用小写字母开头，可含数字和短横线，最长 32 字符。同一片共享亲本或落点的田放在一起。|
|species / water|ice 冰凌花、ma 大花马齿苋、rose 月季。water 是本次好友浇水次数，整数 0–4。未知、同一田浇水不一致或未收录花种请走表单待核。|
|blocks 可省略|结算前的亲本网格，多个隔离区用多个等宽字符串数组。点为空位，井号为障碍，图外默认空地。[查看图例](references/rules.md)。子代不要画进亲本网格。|
|results / depth|每个目标品质写一项，蓝、紫、金为 1、2、3。混合田分深度写在同一个 results 内，未出花也填零。|
|children / new_color|非负整数，前者包含复制，后者只算配方新色。复制数由程序相减。每日同账号各深度新色上限为 10、8、6。野外补充、采摘和移栽均不计入。|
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
4. count 的 internal 固定为账号 1、2，all 包含所有满浇来源。不同浇水组分开。新增 p 模型数据需补齐布局、复算似然并更新带日期的报告。详见 [复算方法](references/methods.md)。
