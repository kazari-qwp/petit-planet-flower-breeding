# 星布谷地花朵杂交研究

玩家共同记录《星布谷地》每天的花田结果，研究哪些因素影响生花和新花色，并用模拟比较不同库存下的布局。当前收录冰凌花、大花马齿苋、月季。非官方项目，模型会随证据更新。

**[填写观测表](https://github.com/kazari-qwp/petit-planet-flower-breeding/issues/new?template=observation.yml)** · [数据投稿指南](CONTRIBUTING.md) · [机制与配方](references/rules.md) · [概率结果](references/status.md) · [AI 操作说明](SKILL.md)

## 我想贡献一天的数据

有 GitHub 账号即可填表。请按结算日记录浇水次数、目标深度、子代总数和新色数。**零子代也值得记录**，只报出稀有颜色的日子会高估概率。能附上结算前的文字网格更好。请勿上传游戏 UID 或私人截图。表单由维护者核对后入库。

## 目前观察到了什么

截至 2026-12-14，21 条地块及深度记录，共 62 株子代，其中 16 株新色。下表分子为新色数，分母为全部子代数。

|好友浇水|目标深度 1|目标深度 2|目标深度 3|合计|
|---|---:|---:|---:|---:|
|4 次，账号 1、2|8/31|1/3|—|9/34|
|4 次，外部|3/12|0/3|1/1|4/16|
|2 次|2/8|1/4|—|3/12|
|1 次|—|0/0|—|0/0|

“—”表示未观测，0/0 表示有观测但没有子代。满浇合并样本为 13/50。假设各深度共享新色概率 q，后验均值为 **26.92%**，95% 可信区间为 15.89%–39.63%。深度 3 仅一例，外部分享可能偏向成功案例。

合并满浇样本时，逐邻判定模型权重为 67.86%，逐株为 32.14%。仅用账号 1、2 时逐株约占 72%。目前无法确定游戏采用哪种机制。[比较模型、参数和历史布局](references/status.md)

## 自己复算或设计布局

在项目根目录运行，Python 3.10 以上，仅用标准库。Windows 可用 `python -X utf8` 替代 `python`。

```sh
python scripts/validate.py --export observations.csv
python scripts/count.py
python scripts/replay.py
python scripts/day.py examples/account2.json --trials 5000
python scripts/plan.py examples/account2.json --days 17 --trials 300 --out candidate.json
```

- **更新统计** · validate 和 count 读取 [按日期整理的观测](data/records)。导出文件请用新文件名。count 计算生花后出现新色的概率 q，触顶时只报原始计数。
- **重放研究** · replay 使用 12 月 14 日留存的似然网格。新增数量不会自动更新生花概率 p 或判定模型权重。重新拟合需要开局布局和联合模拟，见 [方法与复算说明](references/methods.md)。
- **计算布局** · 复制 [库存及网格示例](examples/account2.json)，按 [花色图例](references/rules.md) 修改。day 评估一天，plan 比较截止日前的累计金花采收量。17 是示例剩余天数。工具默认采用历史满浇估计，结果是模拟期望，不保证全局最优。
- **交给 AI** · 让助手先读 [SKILL.md](SKILL.md)，再提供当前库存、目标日期、浇水和场地约束。截图留在本地核对。

## 数据与代码位置

|路径|内容|
|---|---|
|[data/records](data/records)|持续更新的实测数据，每个来源每天一个文件|
|[data/snapshots](data/snapshots) · [库存表](data/inventory.csv)|最初的 CSV 快照、原交接包校验记录及历史库存|
|[history](history)|按账号、日期整理的观测、纠错、实摆与建议，另存外部样本、概率表和暂停的价值函数实验|
|[scripts](scripts) · [examples](examples)|Python 工具、Windows 历史复算入口和示例|
|[work](work)|历史 C# 模拟、候选方案、似然网格及复测文件|

历史推算库存、布局建议和模拟结果均不计入实测。原始截图和本机环境未纳入公开仓库。
