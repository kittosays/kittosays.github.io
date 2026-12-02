"""Kitto's card maths: what a card pays back in a year, from bank-stated figures only.

Three views at each monthly spend in taxonomy.json -> maths.monthly_spends_inr:
  floor    all spend earns the card's base ("everything else") rate
  typical  the fixed mix in maths.typical_mix_pct, the same for every card
  best     spend placed in the card's best-paying rules, up to the caps
Anything the bank doesn't state (a point value, a coin value) is left out and reported, never guessed.
Phase 3's finder runs the same rules in the browser with the visitor's own spends."""
import itertools

GST = 0.18


def rate_inr(card, rule):
    """Rupees back per rupee spent, or None when the bank doesn't state enough to know."""
    r = rule.get("rate")
    if not r or r.get("paid_as_unknown_value"):
        return None
    if "pct" in r:
        return r["pct"] / 100
    if "points" in r:
        pv = (card.get("point_value") or {}).get("inr")
        return None if pv is None else r["points"] / r["per_inr"] * pv
    return None


def _cap(card, rule):
    """(pool key, monthly ₹ cap) for an absolute cap, ('rel', k) for 'k times base', or None."""
    cap = (rule.get("rate") or {}).get("cap")
    if not cap:
        return None
    if "times_base" in cap:
        return ("rel", cap["times_base"])
    per = cap.get("per", "month")
    div = 3 if "quarter" in per else 12 if "year" in per else 1
    if "inr" in cap:
        amt, unit = cap["inr"], "inr"
    else:
        pv = (card.get("point_value") or {}).get("inr")
        if pv is None:
            return None
        amt, unit = cap["points"] * pv, "pts"
    # Rules on one card with the same cap and period share one pool. Where the bank says "shared" this is exact;
    # otherwise it's the cautious reading (it can only lower the figure).
    period = "quarter" if div == 3 else "year" if div == 12 else "month"
    # cap.pool names a separate cap where the bank says each category caps on its own.
    return ((unit, cap.get("inr", cap.get("points")), period, cap.get("pool")), amt / div)


def earned(card, alloc):
    """Monthly ₹ back for alloc = {rule index: ₹ spend}. Applies pooled and relative caps."""
    rules = card["earn"]
    raw = {i: s * rate_inr(card, rules[i]) for i, s in alloc.items() if s and rate_inr(card, rules[i]) is not None}
    base = sum(v for i, v in raw.items() if rules[i]["category"] == "other")
    pools, total = {}, 0.0
    for i, v in raw.items():
        c = _cap(card, rules[i])
        if c is None:
            total += v
        elif c[0] == "rel":
            total += min(v, c[1] * base)
        else:
            p = pools.setdefault(c[0], [0.0, c[1]])
            p[0] += v
    return total + sum(min(a, cap) for a, cap in pools.values())


def base_rule(card):
    for i, r in enumerate(card["earn"]):
        if r["category"] == "other":
            return i
    return None


def _yearly_fee(card, monthly_spend):
    f = card["fees"]
    a = f["annual"]
    inr = a.get("inr") or 0
    if a.get("gst_extra") or "GST" in (a.get("bank_says") or ""):
        inr *= 1 + GST
    w = f.get("waiver") or {}
    waived = False
    if f["type"] in ("lifetime_free",):
        waived = True
    elif f["type"] == "conditional_free":
        inact = card.get("inactivity_fee") or {}
        charged = monthly_spend * 12 < (inact.get("if_spend_below_inr_year") or 0)
        return (inact.get("inr", 0) if charged else 0), False
    elif w.get("by_use"):
        waived = True
    elif w.get("spend_inr_year"):
        waived = monthly_spend * 12 >= w["spend_inr_year"]
    return (0 if waived else round(inr)), (waived and (a.get("inr") or 0) > 0)


def typical_alloc(card, spend, mix, bonuses=True):
    """Spread the spend by the fixed mix; each slice goes to the rule a normal person would hit.
    bonuses=False gives the floor: the same mix, but nothing hits a bonus category."""
    rules, alloc, notes, unknown = card["earn"], {}, [], 0.0
    excl = (card.get("excluded") or "").lower()
    b = base_rule(card)
    for cat, pct in mix.items():
        amt = spend * pct / 100
        cands = [i for i, r in enumerate(rules) if r["category"] == cat and cat != "other"
                 and (not r.get("where") or r.get("counts_in_typical_mix"))]
        if not bonuses:  # floor: keep only category rules that pay *less* than the base rate
            br = rate_inr(card, rules[b]) if b is not None else None
            cands = [i for i in cands if br is not None and rate_inr(card, rules[i]) is not None and rate_inr(card, rules[i]) < br]
        if cands:
            known = [i for i in cands if rate_inr(card, rules[i]) is not None]
            if not known:
                unknown += amt
                continue
            i = min(known, key=lambda i: rate_inr(card, rules[i]))  # cautious: lowest stated rate
        elif cat == "upi":
            if b is not None and rules[b].get("includes_upi"):
                i = b
            else:
                notes.append("UPI")
                continue
        elif cat == "fuel":
            notes.append("fuel")
            continue
        elif cat == "bills" and "utilit" in excl:
            notes.append("bills")
            continue
        else:
            i = b
            if i is None:
                notes.append(cat.replace("_", " "))
                continue
            if rate_inr(card, rules[i]) is None:
                unknown += amt
                continue
        alloc[i] = alloc.get(i, 0) + amt
    return alloc, notes, unknown


def best_alloc(card, spend):
    rules = card["earn"]
    known = [i for i, r in enumerate(rules) if rate_inr(card, r) is not None]
    if not known:
        return None
    if any((_cap(card, rules[i]) or ("",))[0] == "rel" for i in known):
        # Relative caps (Airtel Axis): search allocations on a grid, since bonus only unlocks with base spend.
        steps, best, best_a = 60, -1, None
        for cut in itertools.combinations(range(steps + len(known) - 1), len(known) - 1):
            parts, prev = [], -1
            for c in cut + (steps + len(known) - 1,):
                parts.append(c - prev - 1); prev = c
            a = {i: spend * p / steps for i, p in zip(known, parts)}
            v = earned(card, a)
            if v > best:
                best, best_a = v, a
        return best_a
    # Otherwise greedy by rate is optimal: fill the best rule up to its (pool) cap, then the next.
    alloc, room, left = {}, {}, spend
    for i in sorted(known, key=lambda i: -rate_inr(card, rules[i])):
        if left <= 0:
            break
        r, c = rate_inr(card, rules[i]), _cap(card, rules[i])
        if r == 0:
            continue
        if c is None:
            take = left
        else:
            room.setdefault(c[0], c[1])
            take = min(left, room[c[0]] / r)
            room[c[0]] -= take * r
        if take > 0:
            alloc[i] = alloc.get(i, 0) + take
            left -= take
    if left > 0:
        b = base_rule(card)
        if b is not None and b in known:
            alloc[b] = alloc.get(b, 0) + left
    return alloc


def card_maths(card, tax):
    m = tax["maths"]
    out = []
    for s in m["monthly_spends_inr"]:
        fee, waived = _yearly_fee(card, s)
        row = {"spend": s, "fee": fee, "fee_waived": waived}
        ba = best_alloc(card, s)
        row["best"] = None if ba is None else round(earned(card, ba) * 12) - fee
        fa, _, funk = typical_alloc(card, s, m["typical_mix_pct"], bonuses=False)
        row["floor"] = None if (ba is None or (not fa and funk)) else round(earned(card, fa) * 12) - fee
        ta, notes, unknown = typical_alloc(card, s, m["typical_mix_pct"])
        row["typical"] = None if (not ta and unknown) else round(earned(card, ta) * 12) - fee
        row["typical_zero"] = notes
        row["typical_unknown_inr"] = round(unknown)
        row["best_alloc"] = {card["earn"][i]["category"] + (" (" + card["earn"][i]["where"] + ")" if card["earn"][i].get("where") else ""): round(v) for i, v in (ba or {}).items()}
        out.append(row)
    return out


def unvalued(card):
    """Rules Kitto can't put a ₹ figure on, with the reason."""
    out = []
    for r in card["earn"]:
        if rate_inr(card, r) is None:
            out.append(r)
    return out
