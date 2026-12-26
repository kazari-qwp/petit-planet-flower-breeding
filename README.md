# 星布谷地花朵杂交研究

[在线填报观测](https://kazari-qwp.github.io/petit-planet-flower-breeding/) · [花色与配方](references/rules.md#花色与品质) · [12 月 26 日讨论与复核](analysis/2026-12-26/review) · [观测数据](#按上传者查数据)

**杂交机制仍待验证。** 目前无法确定游戏何时检查配方、配对失败后哪一株还能再参与，以及复制是否占用品质名额。此前的布局推荐、满浇概率表和日产量预测已撤下。现有证据不足以判断哪种布局产量最高。

## 12 月 26 日研究进展

新增对照田改变了三种配对假设的排序。合并样本更支持“失败只锁发起花”，但仅去掉两组孤立配对记录，领先的就变成“先锁双方，再查配方”。两种机制都能解释大部分逐田波动，仍需独立实验区分。

[查看三种假设、样本差异和待核问题](analysis/2026-12-26/review) · [记录口径](references/rules.md)

截至 2026 年 12 月 26 日，公开记录已收录 **789 株子代**，其中 239 株为配方新色，550 株为亲本复制。复核还使用了外部汇总样本，筛选和去重方式见讨论页，未将其直接追加到公开记录。

## 我想贡献一天的数据

1. [打开在线填报页](https://kazari-qwp.github.io/petit-planet-flower-breeding/)，记录结算日、好友浇水次数、亲本、目标品质和子代。没有出苗也请填 0。
2. 截图和手绘任选一种，也可以同时提供。点击「在 GitHub 确认提交」后核对预填数据。**图片仅在本地预览，请在 GitHub 手动附图**。长记录按提示粘贴 JSON。页面不自动保存。
3. 核对公开内容后提交。UID 选填，也可固定使用同一个账号代号，便于核对连续记录和重复投稿。

尤其欢迎同一天、同配方的独立 1+1 与多邻居对照。请在看到结果前选好地块，记录实际开花株数、好友浇水次数、零产出和同账号其他花田的产量。[实验讨论 #12](https://github.com/kazari-qwp/petit-planet-flower-breeding/issues/12)

[投稿指南](CONTRIBUTING.md) · [直接填写 GitHub 观测表](https://github.com/kazari-qwp/petit-planet-flower-breeding/issues/new?template=observation.yml) · [AI 操作说明](SKILL.md)

## 按上传者查数据

[GitHub 上传者目录](data/by-uploader) · [逐地块明细](data/observations.csv) · [来源及浇水标签](data/sources.csv) · [按日期查原始记录](data/records)

58 份账号日记录，共 170 条地块与品质记录。按好友浇水次数统计，新色 / 子代为 0 次 5/9、1 次 1/4、2 次 3/12、3 次 11/36、4 次 219/728。第 16 号投稿的紫罗兰 3 株按填报值计入 4 次，实际浇水次数待确认。低浇水样本少，尚不足以估计各档加成。

同一账号日可能包含多块田，同一块田也可能按目标品质拆成多行。公开记录的行数与各轮分析的样本量不能直接相加。

## 公开记录校验与历史复算

在仓库根目录运行以下命令。后两条命令仅复现 12 月 25 日的历史候选模型。

```sh
python -X utf8 scripts/validate.py
python -X utf8 scripts/count.py
python -X utf8 analysis/2026-12-25/pair_summary.py
python -X utf8 analysis/2026-12-25/compare.py
```

[统计方法](references/methods.md) · [花色与品质图鉴](references/rules.md#花色与品质) · [历史快照](data/snapshots) · [研究档案](history)
