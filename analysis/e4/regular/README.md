# E4 布局复算

[首页格子图](../../../README.md#e4-布局推荐)采用白冰凌花 A 与浅蓝冰凌花 B。仅 AB 有效。# 是可落地空格，斜杠分行。所有结果是模型预测。

- [固定亲本数的输入](best.txt)与[逐布局结果](best.csv)使用模式 3。图外另有一圈空地，模拟每天的实际品质限额。D6 为 6×10 斜排菱形，D8 为紧凑菱形，D4 为小菱形。AB30、AB31 分别是对齐双排、两端退格。shiftline 为错位长条，cross 为疏排浅蓝。
- [大田输入](period.txt)与[大田结果](period.csv)使用模式 1。重复图案后按周期边界连接，不截断品质上限，只比较出苗效率。dense 为每四格留一空，offset 为隔格错行。输入列依次为代号、格子图、纵向重复数、横向重复数、模拟次数、模式。
- children 是出苗均值，se 为该均值的模拟标准误，per100 按每百格折算，perplant 按单株亲本折算。模式 3 的 per100 包含外围一圈。仅模式 3 使用 gold、hit、one，分别为寒霜均数、出满 6 株和至少 1 株的概率。
- [双排穷举](Exact.cs)在每个状态对剩余相邻花对及发起方向取平均。双排外沿开放，每株花有独享的正交外侧格，因此无需跟踪落点。exact.csv 按宽度与两色株数各保留一份最优示例，交换两色等价。[封闭 2×5 穷举](closed.py)额外跟踪已占用的空格，closed.csv 列出 3150 种排法。

在该目录打开新的 PowerShell 7 会话，使用 Python 3。以下命令会重新生成 CSV。不同运行时的随机数实现可能影响末位。

~~~powershell
[Environment]::CurrentDirectory = (Get-Location).Path
Add-Type -Path ./Field.cs,./Exact.cs -CompilerOptions '/optimize'
[Field]::Run('best',512)
[Field]::Run('period',704)
[Exact]::Run()
python closed.py
~~~
