"""Build per-uploader indexes from the account-day ledger and the original plots."""
import io, csv, json, re, sys
from pathlib import Path
from collections import defaultdict
from validate import ROOT, CAP, load

DATA = ROOT.parent
OUT = DATA / "by-uploader"
SPECIES = dict(ice="冰凌花", ma="大花马齿苋", bell="风铃草", rose="月季")

def sources():
    with (DATA/"sources.csv").open(encoding="utf8") as f:
        rows=list(csv.DictReader(f))
    meta={(r["date"],r["source"]):r for r in rows}
    keys={(p.parent.name,p.stem) for p in ROOT.glob("*/*.json")}
    if len(rows)!=len(meta) or set(meta)!=keys:
        raise ValueError("data/sources.csv must contain one row per record")
    with (DATA/"preselected.csv").open(encoding="utf8") as f:
        pre={(r["date"],r["source"]) for r in csv.DictReader(f)}
    if pre!={k for k,v in meta.items() if v["sampling"] in ("事前选定","历史预选组")}:
        raise ValueError("preselected.csv and sources.csv disagree")
    for key,r in meta.items():
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}",r["uploader"]):
            raise ValueError(key)
        if any(not v or any(c in v for c in "|\r\n") for k,v in r.items() if k not in ("reference","image_reference")):
            raise ValueError(key)
        if r["image_reference"] and not re.fullmatch(re.escape(r["reference"])+r"#issuecomment-[0-9]+",r["image_reference"]):
            raise ValueError(key)
        if (r["channel"].startswith("Issue") or r["reference"]) and not re.fullmatch(r"https://github.com/kazari-qwp/petit-planet-flower-breeding/issues/[0-9]+",r["reference"]):
            raise ValueError(key)
    return meta

def generate():
    load()
    groups=defaultdict(list)
    seen=set()
    for (day,s),m in sorted(sources().items(),reverse=True):
        d=json.loads((ROOT/day/(s+".json")).read_text(encoding="utf8"))
        if "uid" in d:
            key=(day,d["uid"])
            if key in seen:raise ValueError("duplicate UID and date")
            seen.add(key)
        groups[m["uploader"]].append((m,d))
    index=["# 按 GitHub 上传者查观测","",
           "[下载逐地块明细 CSV](../observations.csv) · 点击用户名查看每个地块的来源、采样依据、好友浇水次数、子代、新色、复制和触顶情况。上传者指投稿或整理入库者，同一上传者可对应多个游戏账号。","",
           "|GitHub 上传者|记录文件|子代|新色|复制|","|---|---:|---:|---:|---:|"]
    pages={}
    buffer=io.StringIO()
    flat=csv.writer(buffer,lineterminator="\n")
    flat.writerow("date source uid uploader channel collection image_reference sampling confidence water_basis unit reference plot species water depth children new_color copies blocks daily_new cap reached_cap".split())
    for user,items in sorted(groups.items(),key=lambda pair:pair[0].lower()):
        lines=[f"# {user} 的观测","", "[全部上传者](../README.md) · 点击日期打开原始 JSON。坐标和颜色见对应记录的备注。",""]
        n=k=0
        for m,d in items:
            day,s=d["date"],d["source"]
            link=m["reference"]
            ref=f" · [Issue #{link.split('/')[-1]}]({link})" if link else ""
            if m["image_reference"]:
                ref+=f" · [原图评论]({m['image_reference']})"
            lines += [f"## [{day}](../../records/{day}/{s}.json) · {s}"+ref,"",
                      f"{m['channel']} · 采集方式 {m['collection']} · {m['unit']} · 游戏 UID {d.get('uid','未提供')}","",
                      f"采样方式 {m['sampling']} · 采样依据或可信度 {m['confidence']} · 浇水依据 {m['water_basis']}","",
                      "|地块|花种|好友浇水|深度|子代|新色|复制|亲本网格|同深度当日新色|","|---|---|---:|---:|---:|---:|---:|---|---|"]
            totals=defaultdict(int)
            for p in d["plots"]:
                for r in p["results"]:totals[r["depth"]]+=r["new_color"]
            for p in d["plots"]:
                for r in p["results"]:
                    a,b,t=r["children"],r["new_color"],r["depth"]
                    n+=a;k+=b
                    flat.writerow([day,s,d.get("uid",""),user,m["channel"],m["collection"],m["image_reference"],m["sampling"],m["confidence"],
                                   m["water_basis"],m["unit"],link,p["id"],p["species"],p["water"],t,a,b,a-b,
                                   len(p.get("blocks",[])),totals[t],CAP[t],int(totals[t]==CAP[t])])
                    cap=f"{totals[t]}/{CAP[t]}"+(" 达假设上限" if totals[t]==CAP[t] else "")
                    lines.append(f"|{p['id']}|{SPECIES[p['species']]}|{p['water']}/4|{t}|{a}|{b}|{a-b}|{'有' if p.get('blocks') else '无'}|{cap}|")
            lines.append("")
        index.append(f"|[{user}]({user}/README.md)|{len(items)}|{n}|{k}|{n-k}|")
        pages[OUT/user/"README.md"]="\n".join(lines)
    index+=["","## 统计口径","","- 记录文件按日期和来源代号去重。早期外源编号仅在当天有效，12 月 17 日按截图分组。记录文件数不能当作独立玩家数。",
    "- 采样可信度只描述选样依据。连续投稿的可信度较高，但与明确预选分列。事后分享和未确认样本只入原始汇总。历史预选组沿用原研究分类，不声称逐条重新确认。",
    "- 好友浇水 0 次是实报数值。浇水依据区分自报、确认、历史记录和沿用假设。每行按地块和目标深度记录，同日上限合并计算。",
    "- [来源台账](../sources.csv)与[原始观测](../records)为唯一输入。索引由 python scripts/catalog.py 生成，不重复计数。",""]
    pages[OUT/"README.md"]="\n".join(index)
    pages[DATA/"observations.csv"]=buffer.getvalue()
    return pages

if __name__=="__main__":
    pages=generate()
    if "--check" in sys.argv:
        if set(OUT.rglob("README.md"))!={p for p in pages if p.suffix==".md"} or any(p.read_text(encoding="utf8")!=s for p,s in pages.items()):
            raise SystemExit("Run python scripts/catalog.py")
    else:
        for p,s in pages.items():
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(s,encoding="utf8")
