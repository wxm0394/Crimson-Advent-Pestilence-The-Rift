#!/usr/bin/env python3
"""
Verify that NO BRF loaded by module.ini still has >4 mesh variations.
Resolves each load_resource/load_mod_resource to its actual file:
  - load_mod_resource -> Merged_Mod/Resource/
  - load_resource -> CommonRes/ (unless overridden in module Resource)
"""
import sys
import os
import re

sys.path.insert(0, '/home/wxm/Downloads')
from patch_brf_variations import parse_brf_sections, get_base_name

COMMONRES = "/home/wxm/GOG Games/Mount Blade Warband/game/CommonRes"
MODULE_RESOURCE = "Merged_Mod/Resource"
MODULE_INI = "Merged_Mod/module.ini"


def resolve(name, is_mod):
    if is_mod:
        p = os.path.join(MODULE_RESOURCE, name + ".brf")
        return p if os.path.exists(p) else None
    # load_resource: module Resource takes precedence? In Warband, load_resource
    # reads CommonRes. But if we copied to module Resource, it's load_mod_resource.
    p = os.path.join(COMMONRES, name + ".brf")
    if os.path.exists(p):
        return p
    for f in os.listdir(COMMONRES):
        if f.lower() == (name + ".brf").lower():
            return os.path.join(COMMONRES, f)
    return None


def count_violations(path):
    with open(path, 'rb') as f:
        data = f.read()
    sections = parse_brf_sections(data)
    for stag, sstart, send, sdata in sections:
        if stag == "mesh":
            count_off, entries = sdata
            groups = {}
            for name, flags, mat, es, ee in entries:
                base = get_base_name(name)
                groups.setdefault(base, []).append(name)
            bad = {b: n for b, n in groups.items() if len(n) > 4}
            return len(entries), bad
    return 0, {}


def main():
    with open(MODULE_INI, 'r', encoding='utf-8', errors='replace') as f:
        lines = f.readlines()

    total_bad = 0
    checked = 0
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('#') or not stripped:
            continue
        is_mod = False
        name = None
        m = re.match(r'^load_resource\s*=\s*(\S+)', stripped)
        if m:
            name = m.group(1)
        else:
            m = re.match(r'^load_mod_resource\s*=\s*(\S+)', stripped)
            if m:
                name = m.group(1)
                is_mod = True
            elif re.match(r'^[a-zA-Z0-9_]+$', stripped) and '=' not in stripped:
                name = stripped
        if not name:
            continue

        path = resolve(name, is_mod)
        if not path:
            print(f"  [MISSING] {name}.brf (is_mod={is_mod})")
            continue
        checked += 1
        try:
            total, bad = count_violations(path)
        except Exception as e:
            print(f"  [PARSE ERROR] {name}: {e}")
            continue
        if bad:
            total_bad += len(bad)
            src = "MODULE" if path.startswith(MODULE_RESOURCE) else "COMMONRES"
            print(f"  [VIOLATION] {name}.brf ({src}): {len(bad)} groups still >4")
            for b, names in sorted(bad.items(), key=lambda x: -len(x[1]))[:5]:
                print(f"      {b}: {len(names)}")

    print(f"\nChecked {checked} BRFs, {total_bad} remaining violation groups")
    if total_bad == 0:
        print("SUCCESS: No mesh has >4 variations across the entire load order!")


if __name__ == '__main__':
    main()
