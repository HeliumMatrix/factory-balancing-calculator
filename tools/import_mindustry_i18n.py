# -*- coding: utf-8 -*-
"""Build knowledge/i18n/mindustry.json from the official zh_CN bundle shipped with the locally installed Steam copy of Mindustry.
Only tiny name mappings are stored; the game jar itself is not redistributed.
Usage: python tools/import_mindustry_i18n.py [path/to/desktop.jar]
"""
import hashlib, json, os, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
DEFAULT_JAR = r"D:/software/Games/Steam/steamapps/common/Mindustry/jre/desktop.jar"
def main():
    jar = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_JAR
    z = zipfile.ZipFile(jar)
    raw = z.read('bundles/bundle_zh_CN.properties')
    kv = {}
    for line in raw.decode('utf-8-sig').splitlines():
        if '=' in line and not line.startswith('#'):
            k, v = line.split('=', 1); kv[k.strip()] = v.strip()
    pack = json.load(open(os.path.join(ROOT, 'packs', 'mindustry.json'), encoding='utf-8'))
    item_keys = {i: 'item.' + i + '.name' for i in pack['items']}
    item_keys.update({'liquid-water': 'liquid.water.name', 'liquid-oil': 'liquid.oil.name', 'phaseFabric': 'item.phase-fabric.name', 'surgeAlloy': 'item.surge-alloy.name', 'fissileMatter': 'item.fissile-matter.name', 'sporePod': 'item.spore-pod.name'})
    items, missing = {}, []
    for iid in pack['items']:
        if iid.startswith('unit-'): key = 'unit.' + iid[5:] + '.name'
        elif iid.startswith('liquid-'): key = 'liquid.' + iid[7:] + '.name'
        else: key = item_keys.get(iid)
        if key and kv.get(key): items[iid] = {'zh': kv[key], 'source_key': key}
        else: missing.append(iid)
    buildings = {}
    for bid in pack['buildings']:
        key = 'block.' + bid + '.name'
        if kv.get(key): buildings[bid] = {'zh': kv[key], 'source_key': key}
    units = {}
    for u in pack['units']:
        bkey = 'block.' + u['building'] + '.name'
        if u.get('combat_unit') and u.get('output_unit'):
            ukey = 'unit.' + u['output_unit'] + '.name'
            if kv.get(bkey) and kv.get(ukey): units[u['id']] = {'zh': kv[bkey] + '－' + kv[ukey], 'source_key': bkey + ' + ' + ukey, 'unit_name': kv[ukey]}
        elif kv.get(bkey): units[u['id']] = {'zh': kv[bkey], 'source_key': bkey}
    out = {
        'schema': 'fbc-i18n-v1', 'pack': 'mindustry', 'locale': 'zh_CN',
        'source_name': 'Mindustry 官方简体中文语言包（本机已安装 Steam 版 jre/desktop.jar: bundles/bundle_zh_CN.properties）',
        'source_title': 'bundle_zh_CN.properties', 'source_sha256': hashlib.sha256(raw).hexdigest(),
        'license': '游戏自带本地化文本，版权归 Mindustry / Anuke 及贡献者；仅保存名称映射用于非官方中文显示',
        'items': items, 'buildings': buildings, 'units': units,
    }
    dst = os.path.join(ROOT, 'knowledge', 'i18n', 'mindustry.json')
    json.dump(out, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('items %d/%d missing=%s buildings=%d units=%d sha256=%s' % (len(items), len(pack['items']), missing, len(buildings), len(units), out['source_sha256'][:16]))
if __name__ == '__main__': main()
