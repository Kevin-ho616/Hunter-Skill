"""Content-led selection. A layout is a reading structure, never a colour or count preset."""

from dataclasses import dataclass
from math import isfinite

from native_drawing import length

# id / reader-facing name / item range / semantic family / ideal number of items.
# 'basic' layouts use the original native_diagrams drawer.
BASIC = set(
    """dial index list illustrated ribbon itinerary branch join iris twin wheel exchange track tree layers
fan_in fan_out overlap hub quadrants table pyramid funnel camera aperture detail compare""".split()
)

GROUPS = {
    "agenda": (
        "目录",
        """
dial 章节刻度盘 2 6 定位 4
folio 章首大字与分册 1 6 定位 2
concertina 立体折页 3 6 导览 4
arcindex 拱形导览 3 5 导览 3
tabbook 双页书签 4 10 查阅 8
ascend 递升篇章 3 6 进阶 5
paired_index 分篇检索 4 10 分组 6
stripes 通栏垂签 2 5 导览 5
transit 上下交错站点 4 8 进阶 7
spot_index 当前章与后续索引 3 9 定位 7
register 索引书脊 4 8 查阅 5
index 长目录 2 10 查阅 10""",
    ),
    "list": (
        "列表",
        """
illustrated 实物并列 2 4 实物 3
emphasis 主项与旁注 2 6 强调 4
hive 六边形组合 3 6 同级 5
rosette 径向分瓣 3 6 同级 3
shelf 物件陈列台 2 5 图标 3
brace 成对核对 2 8 配对 6
checklist 双栏核查单 4 12 核对 8
ledger 按编号查阅 5 12 检索 10
spread 大序号横排 2 4 同级 2
badges 悬挂式徽章 3 5 图标 5
cluster 分组清单 4 12 分组 9
list 单项与逐行说明 1 10 同级 8""",
    ),
    "flow": (
        "流程",
        """
ribbon 连续折带 2 5 顺序 3
stations 榫接箭头 2 6 顺序 5
timeline 里程碑 3 7 日期 5
handover 岗位交接 2 5 交接 4
lanes 跨岗泳道 3 7 泳道 6
switchback 往复式长流程 5 10 顺序 9
gates 放行门槛 2 5 条件 3
escalate 升阶路径 3 6 进阶 4
logbook 作业与输出对照 3 9 交接 7
branch 条件分支 3 16 分支 5
join 并行汇合 4 8 并行 4
itinerary 双排归档路径 2 8 顺序 7""",
    ),
    "cycle": (
        "循环",
        """
iris 四段咬合环 4 4 反馈 4
twin 共享节点双环 5 5 双环 5
exchange 双向交接 2 2 反馈 2
track 双排回程跑道 5 8 反馈 6
rotor 旋叶飞轮 3 6 循环 3
perimeter 直角循环 4 4 循环 4
feedback 主链与反馈线 3 7 回传 5
tilt 立体椭圆轨道 3 6 循环 5
orbit 卫星节点环 3 8 循环 7
linked 回环接力 3 5 回传 3
turn 双列折返 4 10 回传 9
wheel 环图与宽栏解释 3 8 反馈 3""",
    ),
    "hierarchy": (
        "层次结构",
        """
layers 分层剖视 2 6 架构 4
house 战略屋 4 7 支撑 5
org 上下组织树 3 12 从属 7
nest 嵌套区域 2 5 包含 3
outline 分级目录树 3 11 从属 10
icicle 分区树 3 12 从属 6
departments 共享底座 3 6 共用 4
onion 包含半圆 2 5 包含 4
core 圈层架构 2 5 包含 5
stack 分层侧签 2 7 架构 6
rack 机架拆解 2 6 设备 4
tree 横向从属树 2 16 从属 8""",
    ),
    "relation": (
        "关系",
        """
hub 多源与多端 3 9 中转 7
fan_in 多源汇合 3 7 汇合 4
fan_out 同源分发 3 7 分发 5
overlap 两个集合与交集 3 3 相交 3
versus 对立两面 2 2 对照 2
balance 杠杆权衡 2 2 权衡 2
web 有向网络 3 7 依赖 5
trinity 三方共同点 4 4 共有 4
cause 鱼骨归因 3 9 归因 7
radial 中心辐射 3 8 分发 7
bipartite 跨组映射 4 10 映射 6
chain 环环相扣 2 5 互依 4""",
    ),
    "matrix": (
        "矩阵",
        """
quadrants 双轴判断 2 2 交叉 2
heat 数值热区 2 7 强度 5
bubbles 圆面积对照 2 6 数量 4
coverage 逐项覆盖 2 7 覆盖 5
raci 责任分配 2 7 责任 4
schedule 时段排期 2 7 排期 5
band 组内占比 2 6 构成 4
stagegrid 阶段与责任表 2 5 阶段 4
comparegrid 逐行双方案 2 7 对照 4
priority 优先级定位 2 4 象限 3
diagonal 对称关联三角表 3 6 对称 5
table 多维原生表格 1 8 交叉 6""",
    ),
    "pyramid": (
        "棱锥",
        """
pyramid 分面棱锥 2 6 支撑 4
funnel 分段漏斗 2 6 筛选 4
ziggurat 立体台基 2 5 支撑 3
slices 分层三角切片 2 6 支撑 6
inverted 倒锥截面 2 6 筛选 3
cone 圆锥剖面 2 5 支撑 5
ridge 斜面递进 2 6 进阶 3
hourglass 收束与展开 3 7 收放 5
nozzle 侧向收束 2 5 筛选 5
volume 等比筛选 2 7 数量 5
terrace 递进台阶 2 6 进阶 5
foundation 底层与尖顶 2 5 共同支撑 4""",
    ),
    "creative": (
        "创意图示",
        """
camera 成像分解 3 3 成像 3
aperture 光圈叶片 2 5 观察 3
optics 光学平台 3 5 光路 4
gears 传动齿轮 2 5 联动 3
bridge 拱桥与支柱 2 5 支柱 4
beacon 灯塔与方向 2 5 指引 3
bullseye 箭靶 2 5 聚焦 4
puzzle 拼图 3 5 拼合 4
chip 芯片引脚 2 6 模块 5
rollers 卷材输送 3 5 卷材 4
prism 分光棱镜 2 5 分解 3
compass 方位罗盘 4 4 方向 4""",
    ),
    "other": (
        "其他",
        """
detail 同源局部放大 2 2 放大 2
compare 原图与标注 2 2 前后 2
metric 核心数值与口径 1 5 指标 1
delta 起点与终点 2 2 变化 2
trend 折线趋势 3 10 趋势 6
mix 构成与占比 2 6 构成 4
bars 同尺度横条 2 8 排序 5
ranges 两次观察 2 7 差异 5
quote 原话与出处 1 1 引述 1
verdict 结论与论据 2 6 论证 3
bullet 目标与达成 2 6 达成 4
waterfall 增减桥图 3 8 增减 5""",
    ),
}


@dataclass(frozen=True)
class Layout:
    kind: str
    name: str
    lo: int
    hi: int
    intent: str
    ideal: int


CATALOG = {}
for family, (_, spec) in GROUPS.items():
    for row in spec.strip().splitlines():
        key, name, lo, hi, intent, ideal = row.split()
        CATALOG[key] = Layout(family, name, int(lo), int(hi), intent, int(ideal))


# Extra fields are part of the layout contract, including in automatic mode.
REQUIRED = {
    "paired_index": "groups",
    "cluster": "groups",
    "illustrated": "icons",
    "shelf": "symbols",
    "badges": "symbols",
    "timeline": "tags",
    "gates": "tags",
    "handover": "roles symbols evidence",
    "lanes": "roles",
    "logbook": "roles",
    "twin": "loops",
    "hub": "pivot evidence symbols",
    "bipartite": "split",
    "stagegrid": "stages subject",
    "aperture": "subject",
    "chip": "subject",
    "prism": "subject",
    "bridge": "subject",
    "compare": "trace",
    "detail": "trace",
    "ranges": "values unit baseline series",
    "bullet": "values unit baseline series",
    **{k: "values unit" for k in ("trend", "bars", "delta", "metric", "mix", "waterfall", "volume")},
}


def required(k):
    keys = REQUIRED.get(k, "").split()
    spec = CATALOG[k]
    if spec.kind == "matrix":
        keys.append("columns")
    if spec.kind == "cycle" or spec.intent in {
        "从属",
        "分支",
        "并行",
        "中转",
        "汇合",
        "分发",
        "依赖",
        "映射",
    }:
        keys.append("links")
    return keys


def options(d):
    """Prefer the exact relationship. Never draw an open path as a cycle."""
    items = d["items"]
    n = len(items)
    kind = d.get("kind") or ("matrix" if "columns" in d else "list")
    intent = d.get("intent")
    key = d.get("layout")
    links = d.get("links", [])
    edges = {tuple(e) for e in links}
    nodes = set(range(1, n + 1))
    if any(not isinstance(r, list) for r in items):
        raise ValueError("每行按列表提供文字")
    if "columns" in d and kind != "matrix":
        raise ValueError("列标题仅用于矩阵")
    if not items or kind not in GROUPS or not 0 <= d.get("focus", 0) <= n:
        raise ValueError("核对分类、条数与焦点")
    if len(edges) != len(links) or any(a == b or a not in nodes or b not in nodes for a, b in edges):
        raise ValueError("连接重复、自环或越界")
    if kind == "matrix":
        m = len(d.get("columns", []))
        if key == "quadrants" and m != 3:
            raise ValueError("四象限需要含行名共三列")
        if m > 7 and (key == "table" or not key and intent in (None, "交叉")):
            raise ValueError("查阅表最多七列")
        if not 2 <= m <= 9 or any(len(row) != m for row in items) or links or "focus" in d:
            raise ValueError("矩阵需含行名及等宽数据，使用 cell 标记焦点")
        if "cell" in d:
            r, k = d["cell"]
            if not 1 <= r <= n or not 1 <= k < m:
                raise ValueError("矩阵焦点越界")
    elif any(len(r) != 2 or not r[0] for r in items):
        raise ValueError("各项须按标题和说明成对提供")
    if any(not isinstance(v, str) for r in items for v in r):
        raise ValueError("条目须为文字，数值另给 values 或矩阵字符串")
    if key:
        if key not in CATALOG or CATALOG[key].kind != kind or (intent and intent != CATALOG[key].intent):
            raise ValueError("指定版式与内容类别或意图不符")
        intent = CATALOG[key].intent
    chain = {(i, i + 1) for i in range(1, n)}
    if kind == "cycle":
        if edges == {(1, 2), (2, 3), (3, 1), (1, 4), (4, 5), (5, 1)} and n == 5:
            if intent and intent != "双环":
                raise ValueError("双回路应按共享节点绘制")
            intent = "双环"
        elif edges != chain | {(n, 1)} or intent == "双环":
            raise ValueError("需明确闭环边与返回对象")
        if not intent:
            intent = (
                "回传"
                if d.get("return_label") or n > 8
                else "反馈"
                if n == 2 or max(length(r[1]) for r in items) > 17
                else "循环"
            )
    elif kind == "flow":
        if edges and edges != chain:
            join = n >= 4 and edges == {(1, i) for i in range(2, n)} | {(i, n) for i in range(2, n)}
            expected = "并行" if join else "分支"
            if intent and intent != expected:
                raise ValueError("连线不是指定的流程")
            intent = expected
        elif intent in ("并行", "分支"):
            raise ValueError("缺少分支的具体连接")
        if not intent:
            if d.get("roles"):
                intent = (
                    "泳道"
                    if not d.get("evidence") and 2 <= len(set(d["roles"])) <= 4 and 3 <= n <= 7
                    else "交接"
                )
            else:
                intent = "日期" if d.get("tags") else "顺序"
    elif kind == "hierarchy":
        if links:
            if intent and intent != "从属":
                raise ValueError("父子连接应画从属关系")
            intent = "从属"
        elif intent == "从属":
            raise ValueError("从属树需要明确父子连接")
    elif kind == "pyramid":
        if d.get("values") and not intent:
            intent = "数量"
        if d.get("narrowing") and intent and intent not in ("筛选", "数量"):
            raise ValueError("收窄不能画作支撑或扩展")
    elif kind == "relation":
        if not intent:
            if "pivot" in d:
                intent = "中转"
            elif len({a for a, b in edges}) == 1:
                intent = "分发"
            elif len({b for a, b in edges}) == 1:
                intent = "汇合"
            elif links:
                intent = "依赖"
        if intent in ("依赖", "映射", "汇合", "分发", "中转") and {v for e in edges for v in e} != nodes:
            raise ValueError("所有对象都要有对应连接")
        if intent in ("汇合", "分发") and len({e[int(intent == "汇合")] for e in edges}) != 1:
            raise ValueError("需要唯一中心")
        if links and intent not in ("依赖", "映射", "汇合", "分发", "中转"):
            raise ValueError("该关系会遗漏指定的有向边")
    elif links:
        raise ValueError("该类别不接受有向连接")
    if not intent and d.get("groups") and kind in ("agenda", "list"):
        intent = "分组"
    if not intent and kind == "agenda":
        if n == 1:
            intent = "定位"
        elif max(length(v) for r in items for v in r) > 17 or n >= 10:
            intent = "查阅"
        elif n == 2 or d.get("focus"):
            intent = "定位"
        else:
            intent = "查阅" if n > 6 else "导览"
    if (
        not intent
        and kind == "list"
        and not d.get("symbols")
        and not d.get("icons")
        and n <= 10
        and max(length(v) for r in items for v in r) > 17
    ):
        intent = "同级"
    if not intent:
        intent = {
            "list": "实物"
            if d.get("icons")
            else "图标"
            if d.get("symbols") and 2 <= n <= 5
            else "强调"
            if d.get("focus") and 2 <= n <= 6
            else "检索"
            if n > 7
            else "同级",
            "matrix": "阶段" if d.get("stages") else "交叉",
            "pyramid": "筛选" if d.get("narrowing") else "支撑",
            "hierarchy": "架构",
        }.get(kind)
    if not intent:
        raise ValueError("请根据实际内容给出 intent，创意图示和展示任务不按数量猜测")
    choices = [
        k
        for k, s in CATALOG.items()
        if s.kind == kind and s.intent == intent and s.lo <= n <= s.hi and (not key or k == key)
    ]
    if "brace" in choices and n % 2:
        raise ValueError("配对需要偶数项")
    if "hourglass" in choices and not n % 2:
        raise ValueError("沙漏需要唯一的中间项")
    if kind == "matrix" and not key and intent == "交叉":
        choices = ["quadrants", "table"] if n == 2 and m == 3 else ["table"]
    if not choices:
        raise ValueError(f"{kind} · {intent} 无法容纳 {n} 项，请保持关系并分组或另画")
    valid = [k for k in choices if all(d.get(attr) for attr in required(k))]
    if not valid:
        raise ValueError(
            "请核对必填字段 " + " / ".join(f"{k} 需提供 {', '.join(required(k))}" for k in choices)
        )
    choices = valid
    for field in ("values", "baseline"):
        if field not in d:
            continue
        if (
            any(field not in required(k) for k in choices)
            or len(d[field]) != n
            or any(type(x) not in (int, float) or not isfinite(x) for x in d[field])
        ):
            raise ValueError(f"{field} 需要与布局匹配的逐项有限数值")
    if "series" in d and (len(d["series"]) != 2 or not all("series" in required(k) for k in choices)):
        raise ValueError("请提供两组系列名称")
    if "evidence" in d:
        choices = [
            k
            for k in choices
            if k
            in (
                "illustrated",
                "dial",
                "hub",
                "handover",
                "ribbon",
                "iris",
                "twin",
                "layers",
                "pyramid",
                "camera",
                "detail",
            )
        ]
    if "pivot" in d:
        choices = [k for k in choices if k == "hub"]
    if "loops" in d:
        choices = [k for k in choices if k == "twin"]
    if "icons" in d:
        choices = [k for k in choices if k == "illustrated"]
    if "trace" in d:
        choices = [k for k in choices if k in ("compare", "detail")]
    if "split" in d:
        choices = [k for k in choices if k == "bipartite"]
    if "motif" in d:
        choices = [k for k in choices if k == d["motif"]]
    if "counts" in d:
        choices = [k for k in choices if k == "quadrants"]
    if "return_label" in d:
        choices = [k for k in choices if k == "feedback"]
    if "tags" in d:
        choices = [k for k in choices if k in ("gates", "timeline")]
    if "roles" in d:
        choices = [k for k in choices if k in ("lanes", "handover", "logbook", "ribbon")]
    if "groups" in d:
        choices = [k for k in choices if k in ("paired_index", "cluster")]
    if not choices:
        raise ValueError("所选布局不能保留补充字段，请核对语义与容量")
    long = max(length(v) for r in items for v in r)
    if not key and intent == "查阅" and (long > 17 or n >= 8 and not d.get("intent")):
        return ["index"] + [k for k in choices if k != "index"]
    if not key and kind == "hierarchy" and intent == "从属" and n <= 3:
        return ["tree"] + [k for k in choices if k != "tree"]
    if not key and not d.get("intent") and kind == "pyramid" and n <= 6 and not d.get("values"):
        base = "funnel" if d.get("narrowing") else "pyramid"
        return [base] + [k for k in choices if k != base]
    wide = {"index", "list", "wheel", "logbook", "outline", "table", "stack", "spot_index", "ledger"}
    return sorted(
        choices, key=lambda k: abs(CATALOG[k].ideal - n) + (8 if long > 17 and k not in wide else 0)
    )
