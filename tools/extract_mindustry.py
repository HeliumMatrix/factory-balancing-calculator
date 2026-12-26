# -*- coding: utf-8 -*-
"""从 Mindustry 开源仓库的 Blocks.java 提取加工方块配方 -> packs/mindustry.json。

数据源（GPLv3 开源项目）：
    https://raw.githubusercontent.com/Anuken/Mindustry/master/core/src/mindustry/content/Blocks.java

解析方式：扫描 new Xxx("id"){{ ... }}; 块，块里带 craftTime 与 outputItem 的
就当成一条"建筑×配方"。速率：Mindustry 的 craftTime 单位是 tick，60 tick = 1 秒。
液体输入（consumeLiquid）暂未纳入。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'data', '_dl', 'mindustry_blocks.java')
OUT = os.path.join(ROOT, 'packs', 'mindustry.json')

BLOCK_RE = re.compile(r'new\s+(\w+)\("([\w-]+)"\)\{\{(.*?)\}\};', re.S)
CRAFT_TIME = re.compile(r'craftTime\s*=\s*([\d.]+)f?')
OUTPUT = re.compile(r'outputItem\s*=\s*new\s+ItemStack\(Items\.(\w+),\s*([\d.]+)\)')
CONSUME_ONE = re.compile(r'consumeItem\(Items\.(\w+),\s*([\d.]+)\)')
CONSUME_MANY = re.compile(r'consumeItems\s*\(with\(([^)]*)\)\)')
REQ = re.compile(r'requirements\(Category\.(\w+),\s*with\(([^)]*)\)\)')
POWER = re.compile(r'consumePower\(([\d.]+)f?\)')
LIQUID = re.compile(r'consumeLiquid\(Liquids\.(\w+),\s*([\d.]+)f?\)')
PAIR = re.compile(r'Items\.(\w+),\s*([\d.]+)')

# Blocks.java 用注释把「crafting」与「crafting - erekir」分开；这里列出会进入配方包的 Erekir 建筑 id（bid），其余默认 Serpulo。
# 注意正则捕获的 cls 是 Java 类名（GenericCrafter/HeatCrafter 等），不是唯一建筑，必须用 bid 判断。
EREKIR_BUILDINGS = {
    'silicon-arc-furnace', 'oxidation-chamber', 'carbide-crucible', 'slag-centrifuge',
    'surge-crucible', 'phase-synthesizer', 'heat-reactor',
}

UNITS_SRC = os.path.join(ROOT, 'data', '_dl', 'mindustry_blocks_units.java')
SERULO_UNIT_PLANTS = {
    'ground-factory', 'air-factory', 'naval-factory', 'additive-reconstructor',
    'multiplicative-reconstructor', 'exponential-reconstructor', 'tetrative-reconstructor',
}
EREKIR_UNIT_PLANTS = {
    'tank-fabricator', 'ship-fabricator', 'mech-fabricator', 'tank-refabricator',
    'ship-refabricator', 'mech-refabricator', 'prime-refabricator',
}
UNIT_PLAN_RE = re.compile(r'new\s+UnitPlan\(UnitTypes\.(\w+),\s*([^,]+),\s*with\(([^)]*)\)\)')
UPGRADE_RE = re.compile(r'new\s+UnitType\[\]\{UnitTypes\.(\w+),\s*UnitTypes\.(\w+)\}')
CONSTRUCT_TIME = re.compile(r'constructTime\s*=\s*([^;]+);')
CONSUME_ITEMS = re.compile(r'consumeItems\(with\(([^)]*)\)\)')
CONSUME_LIQUID = re.compile(r'consumeLiquid\(Liquids\.(\w+),\s*([^)]+)\)')


def num(expr):
    """Evaluate simple Mindustry numeric expressions such as '60f * 35f' or '3f / 60f'."""
    s = re.sub(r'[fFdD]', '', str(expr)).strip()
    if not re.fullmatch(r'[0-9+\-*/().\s]+', s):
        raise ValueError('unsupported numeric expression: ' + str(expr))
    return float(eval(s, {'__builtins__': {}}, {}))


def extract_combat_units(items):
    """Add RTS combat units produced by UnitFactory / Reconstructor as craftable outputs.

    - UnitFactory UnitPlan(unit, ticks, with(items...)): units/min = 3600 / ticks; item inputs = cost × units/min.
    - Reconstructor upgrades lower unit -> higher unit over constructTime; one lower unit + listed items per upgrade.
      consumeLiquid is a continuous per-second rate (×60 per minute). Item-stack walls / UnitAssembler payload plans
      are intentionally not included yet (would need block payload semantics).
    """
    src = open(UNITS_SRC, encoding='utf-8', errors='replace').read()
    out = []
    for m in BLOCK_RE.finditer(src):
        cls, bid, body = m.group(1), m.group(2), m.group(3)
        if bid in SERULO_UNIT_PLANTS:
            planet = 'serpulo'
        elif bid in EREKIR_UNIT_PLANTS:
            planet = 'erekir'
        else:
            continue
        req = REQ.search(body)
        cost = pairs(req.group(2)) if req else {}
        for k in list(cost):
            items.setdefault(k, {'en': pretty(k), 'zh': None})
        pw = POWER.search(body)
        power = -num(pw.group(1)) if pw else 0.0
        if cls == 'UnitFactory':
            for pm in UNIT_PLAN_RE.finditer(body):
                unit, ticks, reqs = pm.group(1), num(pm.group(2)), pm.group(3)
                if ticks <= 0:
                    continue
                per_min = 3600.0 / ticks
                costs = pairs(reqs)
                uid = 'unit-' + unit
                items.setdefault(uid, {'en': pretty(unit), 'zh': None})
                ins = {k: round(v * per_min, 4) for k, v in costs.items()}
                out.append({
                    'id': '%s::%s' % (bid, unit),
                    'building': bid,
                    'label_zh': '%s - %s' % (pretty(bid), pretty(unit)),
                    'label_en': '%s - %s' % (pretty(bid), pretty(unit)),
                    'input': ins,
                    'output': {uid: round(per_min, 4)},
                    'construction': cost,
                    'power': power,
                    'rate_per_min': round(per_min, 4),
                    'planet': planet,
                    'output_unit': unit,
                    'combat_unit': True,
                })
        elif cls == 'Reconstructor':
            ct = CONSTRUCT_TIME.search(body)
            if not ct:
                continue
            per_min = 3600.0 / num(ct.group(1))
            item_cost = {}
            for mm in CONSUME_ITEMS.finditer(body):
                for k, v in pairs(mm.group(1)).items():
                    item_cost[k] = item_cost.get(k, 0.0) + v
            liquid_rate = {}
            for mm in CONSUME_LIQUID.finditer(body):
                lk = 'liquid-' + mm.group(1)
                liquid_rate[lk] = liquid_rate.get(lk, 0.0) + num(mm.group(2)) * 60.0
                items.setdefault(lk, {'en': pretty(lk), 'zh': None})
            for um in UPGRADE_RE.finditer(body):
                lower, higher = um.group(1), um.group(2)
                low_id, high_id = 'unit-' + lower, 'unit-' + higher
                items.setdefault(low_id, {'en': pretty(lower), 'zh': None})
                items.setdefault(high_id, {'en': pretty(higher), 'zh': None})
                ins = {low_id: round(per_min, 4)}
                for k, v in item_cost.items():
                    ins[k] = round(v * per_min, 4)
                for k, v in liquid_rate.items():
                    ins[k] = round(v, 4)
                out.append({
                    'id': '%s::%s-to-%s' % (bid, lower, higher),
                    'building': bid,
                    'label_zh': '%s - %s' % (pretty(bid), pretty(higher)),
                    'label_en': '%s - %s' % (pretty(bid), pretty(higher)),
                    'input': ins,
                    'output': {high_id: round(per_min, 4)},
                    'construction': cost,
                    'power': power,
                    'rate_per_min': round(per_min, 4),
                    'planet': planet,
                    'input_unit': lower,
                    'output_unit': higher,
                    'combat_unit': True,
                })
    return out



def pairs(text):
    return {m.group(1): float(m.group(2)) for m in PAIR.finditer(text or '')}


def pretty(name):
    return ' '.join(w.capitalize() for w in str(name).split('-'))


def main():
    src = open(SRC, encoding='utf-8', errors='replace').read()
    units, items = [], {}
    for m in BLOCK_RE.finditer(src):
        cls, bid, body = m.group(1), m.group(2), m.group(3)
        ct = CRAFT_TIME.search(body)
        out = OUTPUT.search(body)
        if not ct or not out:
            continue
        ticks = float(ct.group(1))
        if ticks <= 0:
            continue
        per_sec = 60.0 / ticks
        outs = {out.group(1): float(out.group(2))}
        ins = {}
        for mm in CONSUME_ONE.finditer(body):
            ins[mm.group(1)] = float(mm.group(2))
        for mm in CONSUME_MANY.finditer(body):
            for k, v in pairs(mm.group(1)).items():
                ins[k] = ins.get(k, 0) + v
        # 液体输入：consumeLiquid 的速率是"每秒"，换算成每分钟
        for mm in LIQUID.finditer(body):
            name = 'liquid-' + mm.group(1)
            ins[name] = ins.get(name, 0) + float(mm.group(2)) * 60
        req = REQ.search(body)
        cost = pairs(req.group(2)) if req else {}
        pw = POWER.search(body)
        for k in list(ins) + list(outs) + list(cost):
            items.setdefault(k, {'en': pretty(k), 'zh': None})
        units.append({
            'id': '%s::%s' % (bid, cls),
            'building': bid,
            'label_zh': pretty(bid),
            'input': {k: round(v * per_sec, 4) for k, v in ins.items()},
            'output': {k: round(v * per_sec, 4) for k, v in outs.items()},
            'construction': cost,
            'power': -float(pw.group(1)) if pw else 0,
            'rate_per_min': per_sec * 60,
            'planet': 'erekir' if bid in EREKIR_BUILDINGS else 'serpulo',
        })
    combat_units = extract_combat_units(items)
    units.extend(combat_units)
    pack = {
        'key': 'mindustry',
        'title': 'Mindustry 像素工厂',
        'title_en': 'Mindustry',
        'features': {'construction': True, 'power': True, 'map': False, 'rate_unit': '每分'},
        'notes': ['数据来自开源仓库 Blocks.java（GPLv3），英文名',
                  '速率按 60 tick = 1 秒换算',
                  '液体输入按每秒速率 ×60 计入（液体名以 liquid- 开头）',
                  '按 Blocks.java 的 crafting / crafting - erekir 分组标注 planet：serpulo 或 erekir，两星球不再混算',
                  '战斗单位来自同一上游 Blocks.java 的 UnitFactory UnitPlan 与 Reconstructor upgrades（快照 data/_dl/mindustry_blocks_units.java，sha256 d7d0b7d5dc3b543b…）：建造厂按单位建造时间与单件物料成本折算每分产出；重构厂每次升级消耗 1 个下级单位 + 列表物品 + 连续冷却液；不含 UnitAssembler 的墙体/载荷组合单位'],
        'items': items,
        'buildings': {u['building']: {'zh': u['label_zh']} for u in units},
        'units': units,
        'goals': {},
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(pack, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    print('包已写:', OUT)
    print('物品 %d / 建筑 %d / 单元 %d' % (len(items), len(pack['buildings']), len(units)))
    for u in units[:4]:
        print('  %-26s in=%s out=%s' % (u['label_zh'], u['input'], u['output']))


if __name__ == '__main__':
    main()
