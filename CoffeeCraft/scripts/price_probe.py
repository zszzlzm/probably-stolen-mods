# -*- coding: utf-8 -*-
"""价格草案试算台：把两个草案的算式摊在这里，改上面那排数就能看结果。

    python scripts\\price_probe.py

不是游戏代码的一部分，只用来对平衡性；数字和 src/Balance.cs、src/Coffee.cs
对得上（改了那边记得同步这里）。
"""
import math

# ── 可调参数（改这里）───────────────────────────────────────────────
PRICE_BASE = 22.0          # 方案一：每杯底价
PRICE_PER_Q = 2.0          # 方案一：每点 Q 值多少钱
DOSE_TOL = 4.0             # 剂量分分母（ml）
W_GRIND, W_DOSE, W_WATER = 45.0, 25.0, 30.0
WATER_PER_PULP = 1.62      # 1 ml 浆要多少 ml 水才萃干净
TARGET_CONC = 0.26         # 浓度基准
CONC_FLOOR = 0.0           # 浓度系数下限（线上现在是 0；原来是 0.5）
DOSE_UNCLAMPED = True      # 方案一：剂量分不夹 0（草案）/ False = 夹 0（旧行为）

K_CAF = 70.0               # 方案二：每 ml 咖啡因值多少 cr
F_LOW, F_HIGH = 0.5, 1.0   # 方案二：f(Q) = F_LOW + (F_HIGH-F_LOW)·Q/100
CAF_PER_BEAN = 4.40        # 一颗豆的咖啡因 ml
PULP_PER_BEAN = 25.84      # 一颗豆的浆 ml
OPT_DOSE = 18.5            # 浅烘最优剂量（中 18 / 深 17.5）
# ────────────────────────────────────────────────────────────────


def s1_of(grind, best=3, tol=6.0):
    return max(0.0, min(1.0, 1.0 - abs(grind - best) / tol))


def s2_of(extracted, opt=OPT_DOSE, tol=DOSE_TOL):
    v = 1.0 - abs(extracted - opt) / tol
    return v if DOSE_UNCLAMPED else max(0.0, min(1.0, v))


def s3_of(purity):
    z = 0.96
    return (purity - z) / (1 - z) if purity >= z else (purity - z) / z


def extract(pulp, water):
    """萃出量 ml：受浆量和水两头夹。"""
    if pulp <= 0:
        return 0.0
    return pulp * min(1.0, water / (WATER_PER_PULP * pulp))


def conc_factor(pulp, water):
    total = pulp + water
    if total <= 0:
        return CONC_FLOOR
    return min(1.0, max(CONC_FLOOR, (pulp / total) / TARGET_CONC))


def quality(s1, s2, s3, cf):
    q = (W_GRIND * s1 + W_DOSE * s2 + W_WATER * s3) * cf
    return max(0.0, min(100.0, q))


def scheme1(pulp, water, purity=1.0, grind=3):
    """方案一：22 + 2Q，Q 里剂量分可为负。"""
    e = extract(pulp, water)
    q = quality(s1_of(grind), s2_of(e), s3_of(purity), conc_factor(pulp, water))
    return q, int(math.floor(PRICE_BASE + PRICE_PER_Q * q + 0.5))


def scheme2(pulp, water, purity=1.0, grind=3):
    """方案二：k · 杯中咖啡因 · f(Q)，没有底价。"""
    rate = min(1.0, water / (WATER_PER_PULP * pulp)) if pulp > 0 else 0.0
    caf = CAF_PER_BEAN * pulp / PULP_PER_BEAN * rate
    e = pulp * rate
    q = quality(s1_of(grind), s2_of(e), s3_of(purity), 1.0)   # 方案二不乘浓度
    f = F_LOW + (F_HIGH - F_LOW) * q / 100.0
    return q, caf, int(math.floor(K_CAF * caf * f + 0.5))


def table(water):
    print("  水 %2.0f ml   %-22s %-22s" % (water, "方案一 Q / 价", "方案二 Q / 价"))
    for pulp in (0.1, 5, 10, 14.5, 18.5, 25.84):
        q1, p1 = scheme1(pulp, water)
        q2, caf, p2 = scheme2(pulp, water)
        print("   浆 %6.2f ml   Q %5.1f → %4d cr      Q %5.1f → %4d cr (caf %.2f)"
              % (pulp, q1, p1, q2, p2, caf))


def splits(water):
    print("  一颗豆 %.2f ml 拆杯（每杯 %.0f ml 水）：" % (PULP_PER_BEAN, water))
    for n in (1, 2, 3, 4, 5):
        per = PULP_PER_BEAN / n
        _, p1 = scheme1(per, water)
        _, _, p2 = scheme2(per, water)
        print("    %d 杯 × %5.2f ml → 方案一 %4d / 方案二 %4d cr"
              % (n, per, p1 * n, p2 * n))


if __name__ == "__main__":
    print("== 单杯价格 ==")
    for w in (20.0, 30.0, 60.0, 90.0):
        table(w)
        print()
    print("== 拆杯 ==")
    for w in (30.0, 60.0):
        splits(w)
        print()
