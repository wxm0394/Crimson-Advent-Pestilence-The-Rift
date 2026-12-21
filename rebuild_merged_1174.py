#!/usr/bin/env python3
"""
Phase 1B: Idempotent reverse-import and three-way source merge
(CDA + DD + RP -> native Warband 1.174 Module System in Module_system_merged_1174/)
and full compilation to Merged_Mod_1174/.

Strict constraint: NEVER modifies any original directory
(native_1174/, native_1010/, Native/, Merged_Mod/, CDA/DD/RP source dirs).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import glob

import setup_ms_py3
import expand_10_kingdoms

# Read-only source directories
DIR_1010 = "native_1010/Native"
DIR_CDA = "Calradia_Dark_Alleys_extracted/Calradia Dark Alleys"
DIR_DD = "Death_and_Disease_1003_Mod"
DIR_RP = "Red_Planet_1.65_Mod"

# Target directories
DST_MS = "Module_system_merged_1174"
EXPORT_DIR = "Merged_Mod_1174"
MANIFEST_PATH = "merged_1174_manifest.json"

# Symbolic Warband 1.174 firearm shot trigger (replaces hardcoded 1.010 numeric IDs)
FIREARM_TRIGGER_EXPR = (
    '[(ti_on_weapon_attack, ['
    '(play_sound, "snd_pistol_shot"), '
    '(position_move_x, pos1, 27), '
    '(position_move_y, pos1, 36), '
    '(particle_system_burst, "psys_pistol_smoke", pos1, 15)'
    '])]'
)

# Bogus pistol triggers accidentally attached to gloves in CDA
CDA_STRIP_TRIGGER_IDS = {"itm_mime_gloves", "itm_ghost_hands"}


def read_lines(path):
    with open(path, "r", encoding="latin-1") as f:
        return f.read().replace("\r\n", "\n").replace("\r", "\n").split("\n")


# ---------------------------------------------------------------------------
# 1. Parsers for Mount & Blade 1.010/1.011 compiled .txt files
# ---------------------------------------------------------------------------

def parse_items_v2(filepath):
    """Parse itemsfile version 2 into list of structured dicts."""
    lines = read_lines(filepath)
    assert lines[0].strip().startswith("itemsfile version 2"), f"Unexpected header in {filepath}: {lines[0]}"
    expected = int(lines[1].strip())
    items = []
    i = 2
    n = len(lines)
    while i < n:
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        parts = s.split()
        if not parts[0].startswith("itm_"):
            i += 1
            continue
        item_id = parts[0]
        name = parts[1]
        plural = parts[2]
        n_meshes = int(parts[3])
        idx = 4
        meshes = []
        for _ in range(n_meshes):
            m_name = parts[idx]
            m_mod = int(parts[idx + 1])
            meshes.append((m_name, m_mod))
            idx += 2
        rest = parts[idx:]
        assert len(rest) == 17, f"Expected 17 stat fields for {item_id}, got {len(rest)}: {rest}"
        flags = int(rest[0])
        caps = int(rest[1])
        value = int(rest[2])
        imodbits = int(rest[3])
        weight = float(rest[4])
        abundance = int(rest[5])
        head_armor = int(rest[6])
        body_armor = int(rest[7])
        leg_armor = int(rest[8])
        difficulty = int(rest[9])
        hit_points = int(rest[10])
        spd_rtng = int(rest[11])
        shoot_speed = int(rest[12])
        weapon_length = int(rest[13])
        max_ammo = int(rest[14])
        thrust_damage = int(rest[15])
        swing_damage = int(rest[16])

        i += 1
        while i < n and not lines[i].strip():
            i += 1
        trig_count = int(lines[i].strip()) if i < n else 0
        i += 1
        triggers = []
        for _ in range(trig_count):
            if i < n:
                triggers.append(lines[i].strip())
                i += 1

        items.append({
            "index": len(items),
            "id": item_id,
            "raw_id": item_id[4:],
            "name": name,
            "plural": plural,
            "meshes": meshes,
            "flags": flags,
            "caps": caps,
            "value": value,
            "imodbits": imodbits,
            "weight": weight,
            "abundance": abundance,
            "head_armor": head_armor,
            "body_armor": body_armor,
            "leg_armor": leg_armor,
            "difficulty": difficulty,
            "hit_points": hit_points,
            "spd_rtng": spd_rtng,
            "shoot_speed": shoot_speed,
            "weapon_length": weapon_length,
            "max_ammo": max_ammo,
            "thrust_damage": thrust_damage,
            "swing_damage": swing_damage,
            "triggers": triggers,
        })
    assert len(items) == expected, f"{filepath}: parsed {len(items)} != header {expected}"
    return items


def parse_troops_v1(filepath):
    """Parse troopsfile version 1 into list of structured dicts."""
    lines = read_lines(filepath)
    assert lines[0].strip().startswith("troopsfile version 1"), f"Unexpected header in {filepath}: {lines[0]}"
    expected = int(lines[1].strip())
    troops = []
    i = 2
    n = len(lines)
    while i < n:
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        if not s.startswith("trp_"):
            i += 1
            continue
        hdr = s.split()
        trp_id = hdr[0]
        name = hdr[1]
        plural = hdr[2]
        flags = int(hdr[3])
        scene = int(hdr[4])
        reserved = int(hdr[5])
        faction = int(hdr[6])
        upg1 = int(hdr[7])
        upg2 = int(hdr[8])

        inv_tokens = lines[i + 1].strip().split()
        inv_items = []
        for k in range(0, len(inv_tokens), 2):
            iid = int(inv_tokens[k])
            if iid >= 0:
                inv_items.append(iid)

        attr_tokens = [int(x) for x in lines[i + 2].strip().split()]
        wp_tokens = [int(x) for x in lines[i + 3].strip().split()]
        skl_tokens = [int(x) for x in lines[i + 4].strip().split()]
        face_tokens = [int(x) for x in lines[i + 5].strip().split()]

        troops.append({
            "index": len(troops),
            "id": trp_id,
            "raw_id": trp_id[4:],
            "name": name,
            "plural": plural,
            "flags": flags,
            "scene": scene,
            "reserved": reserved,
            "faction": faction,
            "upg1": upg1,
            "upg2": upg2,
            "inv": inv_items,
            "attrib": attr_tokens,   # [str, agi, int, cha, level]
            "wp": wp_tokens,         # 7 ints
            "skills": skl_tokens,    # 6 u32 words
            "faces": face_tokens,    # 8 u64 words (4 for face1, 4 for face2)
        })
        i += 6
    assert len(troops) == expected, f"{filepath}: parsed {len(troops)} != header {expected}"
    return troops


def parse_cda_swadia_props(cda_filepath, base_filepath):
    """Parse CDA's appended spr_Swadia_* / spr_swadia_* scene props (after spr_obstacle_fallen_tree_b, tolerating '00' typo)."""
    base_ids = set()
    for line in read_lines(base_filepath)[2:]:
        s = line.strip()
        if s.startswith("spr_"):
            base_ids.add(s.split()[0])
    props = []
    seen = set()
    for line in read_lines(cda_filepath)[2:]:
        s = line.strip()
        if not s.startswith("spr_"):
            continue
        parts = s.split()
        if parts[0] in base_ids or parts[0] in seen:
            continue
        seen.add(parts[0])
        prop_id = parts[0][4:]
        flags = int(parts[1])
        mesh = parts[3]
        body = parts[4]
        props.append((prop_id, flags, mesh, body))
    return props


# ---------------------------------------------------------------------------
# 2. Encoding helpers for Warband 1.174 Module System Python source
# ---------------------------------------------------------------------------

def sanitize_ident(s):
    s = re.sub(r"[^A-Za-z0-9_]", "_", s).lower()
    s = re.sub(r"_+", "_", s).strip("_")
    return s


def item_differs_from_1010(item, base):
    """Return True if item meaningfully differs from Native 1.010 slot."""
    keys = (
        "id", "name", "meshes", "flags", "caps", "value",
        "head_armor", "body_armor", "leg_armor", "difficulty",
        "hit_points", "spd_rtng", "shoot_speed", "weapon_length",
        "max_ammo", "thrust_damage", "swing_damage",
    )
    for k in keys:
        if item[k] != base[k]:
            return True
    return False


def format_item_py(new_raw_id, item, source_tag):
    """Format a parsed item dict into a valid module_items.py entry expression."""
    disp_name = item["name"].replace("_", " ")
    meshes_py = "[" + ", ".join(f"({m!r}, {mod})" for m, mod in item["meshes"]) + "]"

    # Reconstruct exact packed 128-bit stat word using header_items.py functions
    td_dmg = item["thrust_damage"] & 0xFF
    td_type = (item["thrust_damage"] >> 8) & 0x3
    sd_dmg = item["swing_damage"] & 0xFF
    sd_type = (item["swing_damage"] >> 8) & 0x3
    # Weight uses int(4.0 * x); preserve exact 0.25 step
    w_val = round(item["weight"] * 4) / 4.0

    stat_parts = [
        f"weight({w_val})",
        f"abundance({item['abundance']})",
        f"head_armor({item['head_armor']})",
        f"body_armor({item['body_armor']})",
        f"leg_armor({item['leg_armor']})",
        f"difficulty({item['difficulty']})",
        f"hit_points({item['hit_points']})",
        f"spd_rtng({item['spd_rtng']})",
        f"shoot_speed({item['shoot_speed']})",
        f"weapon_length({item['weapon_length']})",
        f"max_ammo({item['max_ammo']})",
        f"thrust_damage({td_dmg}, {td_type})",
        f"swing_damage({sd_dmg}, {sd_type})",
    ]
    stats_expr = " | ".join(stat_parts)

    # Triggers: never copy 1.010 numeric IDs!
    trig_expr = None
    if item["triggers"]:
        if source_tag == "cda" and item["id"] in CDA_STRIP_TRIGGER_IDS:
            trig_expr = None
        else:
            # Check for firearm attack trigger (-51.0)
            has_firearm = any(t.startswith("-51.") for t in item["triggers"])
            if has_firearm:
                trig_expr = FIREARM_TRIGGER_EXPR

    if source_tag == "rp":
        fac_expr = "[fac_kingdom_6, fac_kingdom_7, fac_kingdom_8, fac_kingdom_9, fac_kingdom_10]"
    elif source_tag in ("cda", "dd"):
        fac_expr = "[fac_kingdom_1, fac_kingdom_2, fac_kingdom_3, fac_kingdom_4, fac_kingdom_5]"
    else:
        fac_expr = None

    if fac_expr:
        trig_slot = trig_expr if trig_expr else "[]"
        return (
            f"[{new_raw_id!r}, {disp_name!r}, {meshes_py}, "
            f"{item['flags']}, {item['caps']}, {item['value']}, "
            f"{stats_expr}, {item['imodbits']}, {trig_slot}, {fac_expr}]"
        )
    if trig_expr:
        return (
            f"[{new_raw_id!r}, {disp_name!r}, {meshes_py}, "
            f"{item['flags']}, {item['caps']}, {item['value']}, "
            f"{stats_expr}, {item['imodbits']}, {trig_expr}]"
        )
    return (
        f"[{new_raw_id!r}, {disp_name!r}, {meshes_py}, "
        f"{item['flags']}, {item['caps']}, {item['value']}, "
        f"{stats_expr}, {item['imodbits']}]"
    )


def pack_troop_attrib(attr):
    s, a, i_, c, lvl = attr
    return (s & 0xFF) | ((a & 0xFF) << 8) | ((i_ & 0xFF) << 16) | ((c & 0xFF) << 24) | ((lvl & 0xFF) << 32)


def pack_troop_wp(wp):
    val = 0
    for idx, w in enumerate(wp[:7]):
        val |= (w & 0x3FF) << (10 * idx)
    return val


def pack_troop_skills(skills):
    val = 0
    for idx, w in enumerate(skills[:6]):
        val |= (w & 0xFFFFFFFF) << (32 * idx)
    return val


def pack_troop_faces(faces):
    # process_troops.py writes word_keys[3], word_keys[2], word_keys[1], word_keys[0]
    f1 = 0
    for k in range(4):
        f1 |= (faces[3 - k] & 0xFFFFFFFFFFFFFFFF) << (64 * k)
    f2 = 0
    if len(faces) >= 8:
        for k in range(4):
            f2 |= (faces[7 - k] & 0xFFFFFFFFFFFFFFFF) << (64 * k)
    return f1, f2


def load_native_1174_item_ids():
    """Read native 1.174 ID_items.py -> set of raw item names (without itm_ prefix)."""
    id_path = os.path.join(DST_MS, "ID_items.py")
    ids = set()
    with open(id_path, "r", encoding="latin-1") as f:
        for line in f:
            m = re.match(r"^itm_([A-Za-z0-9_]+)\s*=\s*(\d+)", line.strip())
            if m:
                ids.add(m.group(1))
    return ids


# ---------------------------------------------------------------------------
# 3. Main build pipeline
# ---------------------------------------------------------------------------

def prepare_clean_ms():
    """Copy native 1.174 Module System and port compiler scripts to Python 3."""
    if os.path.exists(DST_MS):
        shutil.rmtree(DST_MS)
    shutil.copytree(
        setup_ms_py3.SRC_MS,
        DST_MS,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    os.makedirs(EXPORT_DIR, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(DST_MS, "*.py"))):
        fname = os.path.basename(path)
        with open(path, "r", encoding="latin-1") as f:
            orig = f.read()
        ported = setup_ms_py3.port_py2_to_py3(orig, fname)
        if ported != orig:
            with open(path, "w", encoding="latin-1") as f:
                f.write(ported)
    with open(os.path.join(DST_MS, "module_info.py"), "w", encoding="utf-8") as f:
        f.write('# Point export_dir to the folder you will be keeping your module\n')
        f.write('export_dir = "../Merged_Mod_1174/"\n')
    sh_path = os.path.join(DST_MS, "build_module.sh")
    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        'cd "$(dirname "$0")"',
        'mkdir -p "../Merged_Mod_1174"',
        "",
    ]
    for sc in setup_ms_py3.BUILD_SCRIPTS:
        lines.append(f"python3 {sc}")
    lines.extend(["", 'echo "Script processing has ended cleanly."', ""])
    with open(sh_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    os.chmod(sh_path, 0o755)
    print(f"[1/7] Prepared clean Python 3 Module System in {DST_MS}/")


def build_items_extension(items_1010, items_cda, items_dd, items_rp, native_1174_items):
    """Build merged_ext_items.py and old_1010_idx -> itm_* symbol maps for CDA, DD, RP."""
    # Fallback mapping for 1.010 native items that were renamed/removed in Warband 1.174
    FALLBACK_1010_TO_1174 = {
        "sword_medieval_a": "sword_medieval_a",
        "sword_medieval_b": "sword_medieval_b",
        "sword_medieval_c": "sword_medieval_c",
        "sword_viking_1": "sword_viking_1",
        "sword_viking_2": "sword_viking_2",
        "sword_viking_3": "sword_viking_3",
        "nomad_sabre": "sword_khergit_1",
        "heavy_sabre": "sword_khergit_3",
        "sabre": "sword_khergit_2",
        "broad_sword": "sword_medieval_b",
        "arming_sword": "sword_medieval_c",
        "nordic_sword": "sword_viking_2",
        "falchion": "falchion",
        "great_axe": "great_axe",
        "two_handed_axe": "two_handed_axe",
        "khergit_guard_armor": "khergit_guard_armor",
        "khergit_elite_armor": "khergit_guard_armor",
        "black_armor": "plate_armor",
        "black_helmet": "great_helmet",
        "black_greaves": "plate_boots",
        "strange_armor": "strange_armor",
        "strange_boots": "strange_boots",
        "strange_helmet": "strange_helmet",
        "strange_sword": "strange_sword",
        "strange_great_sword": "strange_great_sword",
        "strange_short_sword": "strange_short_sword",
        "courtly_outfit": "courtly_outfit",
        "nobleman_outfit": "nobleman_outfit",
        "leather_boots": "leather_boots",
        "mail_boots": "mail_boots",
        "plate_boots": "plate_boots",
        "iron_greaves": "iron_greaves",
        "splinted_greaves": "splinted_greaves",
        "splinted_leather_greaves": "splinted_leather_greaves",
        "wooden_shield": "wooden_shield",
        "nordic_shield": "nordic_shield",
        "fur_covered_shield": "fur_covered_shield",
        "steel_shield": "steel_shield",
        "plate_covered_round_shield": "plate_covered_round_shield",
        "hide_covered_round_shield": "hide_covered_round_shield",
        "leather_covered_round_shield": "leather_covered_round_shield",
    }

    def map_base_1010_item(item_1010):
        raw = sanitize_ident(item_1010["raw_id"])
        if raw in native_1174_items:
            return f"itm_{raw}", None
        if raw in FALLBACK_1010_TO_1174 and FALLBACK_1010_TO_1174[raw] in native_1174_items:
            return f"itm_{FALLBACK_1010_TO_1174[raw]}", f"mapped:{raw}->{FALLBACK_1010_TO_1174[raw]}"
        # Type-based safe fallback
        itype = item_1010["flags"] & 0xFF
        type_fallback = {
            1: "itm_saddle_horse",
            2: "itm_sword_medieval_a",
            3: "itm_sword_two_handed_a",
            4: "itm_spear",
            5: "itm_arrows",
            6: "itm_bolts",
            7: "itm_wooden_shield",
            8: "itm_short_bow",
            9: "itm_light_crossbow",
            10: "itm_javelin",
            12: "itm_leather_cap",
            13: "itm_leather_jerkin",
            14: "itm_leather_boots",
            15: "itm_leather_gloves",
            16: "itm_flintlock_pistol",
            17: "itm_flintlock_pistol",
            18: "itm_cartridges",
        }
        fb = type_fallback.get(itype, "itm_linen_tunic")
        return fb, f"fallback:{raw}->{fb}"

    used_ids = set(native_1174_items)
    ext_entries = []
    counts = {"cda": 0, "dd": 0, "rp": 0}
    meshes_by_mod = {"cda": set(), "dd": set(), "rp": set()}
    fallback_logs = []
    idx_maps = {"cda": {}, "dd": {}, "rp": {}}

    def alloc_id(prefix, raw_id):
        base = sanitize_ident(f"{prefix}_{raw_id}")
        cand = base
        k = 2
        while cand in used_ids:
            cand = f"{base}_{k}"
            k += 1
        used_ids.add(cand)
        return cand

    # Dead/broken meshes present in original 1.003/1.011 mod txt files that do not exist in any BRF
    DEAD_ITEM_MESHES = {"hat_fur_a_skull.2"}
    SKIP_DEAD_ITEMS = {("rp", "turtle_shield")}  # references nonexistent a_turtle_shell_shield (flags=0, unused)

    def sanitize_item_meshes(it):
        cleaned = [(m, mod) for (m, mod) in it["meshes"] if m not in DEAD_ITEM_MESHES]
        if cleaned != it["meshes"]:
            it = dict(it)
            it["meshes"] = cleaned if cleaned else it["meshes"][:1]
        return it

    for tag, mod_items in (("cda", items_cda), ("dd", items_dd), ("rp", items_rp)):
        for idx, it in enumerate(mod_items):
            if (tag, it["raw_id"]) in SKIP_DEAD_ITEMS:
                idx_maps[tag][idx] = "itm_no_item"
                continue
            it = sanitize_item_meshes(it)
            if idx < len(items_1010):
                base = items_1010[idx]
                if item_differs_from_1010(it, base) and it["id"] != "itm_no_item":
                    new_id = alloc_id(tag, it["raw_id"])
                    ext_entries.append(format_item_py(new_id, it, tag))
                    idx_maps[tag][idx] = f"itm_{new_id}"
                    counts[tag] += 1
                    for m_name, _ in it["meshes"]:
                        meshes_by_mod[tag].add(m_name)
                else:
                    sym, note = map_base_1010_item(base)
                    idx_maps[tag][idx] = sym
                    if note:
                        fallback_logs.append(f"{tag}[{idx}]:{note}")
            else:
                new_id = alloc_id(tag, it["raw_id"])
                ext_entries.append(format_item_py(new_id, it, tag))
                idx_maps[tag][idx] = f"itm_{new_id}"
                counts[tag] += 1
                for m_name, _ in it["meshes"]:
                    meshes_by_mod[tag].add(m_name)

    ext_path = os.path.join(DST_MS, "merged_ext_items.py")
    with open(ext_path, "w", encoding="utf-8") as f:
        f.write("# Auto-generated by rebuild_merged_1174.py\n")
        f.write("from header_items import *\n")
        f.write("from header_triggers import *\n")
        f.write("from header_operations import *\n")
        f.write("from header_common import *\n")
        f.write("from ID_factions import *\n\n")
        f.write("merged_ext_items = [\n")
        for line in ext_entries:
            f.write("  " + line + ",\n")
        f.write("]\n")

    # Mount into module_items.py: insert merged_ext_items right before ["items_end", ...]
    mi_path = os.path.join(DST_MS, "module_items.py")
    with open(mi_path, "r", encoding="latin-1") as f:
        mi_txt = f.read()
    mi_txt = (
        mi_txt.rstrip()
        + '\n\nfrom merged_ext_items import merged_ext_items\n'
        + '_end_idx = next(i for i, it in enumerate(items) if it[0] == "items_end")\n'
        + 'items[_end_idx:_end_idx] = merged_ext_items\n'
    )
    with open(mi_path, "w", encoding="latin-1") as f:
        f.write(mi_txt)

    # Pre-generate ID_items.py so module_troops.py can import itm_cda_*/itm_dd_*/itm_rp_* on first build pass
    gen_code = (
        "import sys; sys.path.insert(0, '.'); "
        "from process_common import convert_to_identifier; "
        "from module_items import items; "
        "f = open('ID_items.py', 'w'); "
        "[f.write('itm_%s = %d\\n' % (convert_to_identifier(items[i][0]), i)) for i in range(len(items))]; "
        "f.close()"
    )
    res = subprocess.run([sys.executable, "-c", gen_code], cwd=DST_MS, capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit(f"Failed to pre-generate ID_items.py:\n{res.stdout}\n{res.stderr}")

    print(f"[2/7] Built merged_ext_items.py: CDA={counts['cda']}, DD={counts['dd']}, RP={counts['rp']} (total={sum(counts.values())})")
    return idx_maps, counts, meshes_by_mod, fallback_logs


def patch_factions():
    """Rename fac_kingdom_1..5 to CDA factions and fac_kingdom_6 to RP Dark Mech Dominion."""
    mf_path = os.path.join(DST_MS, "module_factions.py")
    with open(mf_path, "r", encoding="latin-1") as f:
        txt = f.read()
    replacements = [
        ('"Kingdom of Swadia"', '"The Calradia Guard"'),
        ('"Kingdom of Vaegirs"', '"Noble Deceivers"'),
        ('"Khergit Khanate"', '"The Rowdies"'),
        ('"Kingdom of Nords"', '"The Cleaver Clan"'),
        ('"Kingdom of Rhodoks"', '"The Unholy Circle"'),
        ('"Sarranid Sultanate"', '"The Dark Mech Dominion"'),
    ]
    for old, new in replacements:
        assert old in txt, f"Faction name {old} not found in module_factions.py"
        txt = txt.replace(old, new, 1)
    with open(mf_path, "w", encoding="latin-1") as f:
        f.write(txt)
    print("[3/7] Patched module_factions.py (K1..K5 -> CDA, K6 -> The Dark Mech Dominion)")


def map_inv(inv_indices, idx_map):
    out = []
    for i in inv_indices:
        sym = idx_map.get(i)
        if sym and sym != "itm_no_item":
            out.append(sym)
    return out


def format_troop_py(raw_id, trp, fac_expr, inv_syms, name_override=None, plural_override=None, flags_override=None):
    name = (name_override or trp["name"]).replace("_", " ")
    plural = (plural_override or trp["plural"]).replace("_", " ")
    flags = trp["flags"] if flags_override is None else flags_override
    attrib = pack_troop_attrib(trp["attrib"])
    wp = pack_troop_wp(trp["wp"])
    skl = pack_troop_skills(trp["skills"])
    f1, f2 = pack_troop_faces(trp["faces"])
    inv_str = "[" + ", ".join(inv_syms) + "]"
    return (
        f"[{raw_id!r}, {name!r}, {plural!r}, {flags}, 0, 0, {fac_expr}, "
        f"{inv_str}, {attrib}, {wp}, {skl}, {hex(f1)}, {hex(f2)}]"
    )


def build_troops_extension(troops_1010, troops_cda, troops_dd, troops_rp, idx_maps):
    """Build merged_ext_troops.py and mount cleanly into module_troops.py."""
    base_by_id = {t["raw_id"]: t for t in troops_1010}
    cda_by_id = {t["raw_id"]: t for t in troops_cda}
    dd_by_id = {t["raw_id"]: t for t in troops_dd}
    rp_by_id = {t["raw_id"]: t for t in troops_rp}

    # --- A. New Tavern Mercenaries (inserted before mercenaries_end) ---
    merc_defs = []
    # RP's 5 trailing mercenaries (indices 619..623)
    rp_tail = troops_rp[len(troops_1010):]
    rp_merc_id_map = {
        "gambler_hire": "rp_gambler_hire",
        "merc_bandit": "rp_merc_bandit",
        "merc_villain": "rp_merc_villain",
        "mercenary_cavalry": "rp_tarusaur_rider",  # resolve collision with native mercenary_cavalry!
        "mercenary_scorpion": "rp_mercenary_scorpion",
    }
    for t in rp_tail:
        new_id = rp_merc_id_map.get(t["raw_id"], f"rp_{t['raw_id']}")
        inv = map_inv(t["inv"], idx_maps["rp"])
        merc_defs.append(format_troop_py(new_id, t, "fac_commoners", inv))

    # RP Ceremonial Assassin Droid (from RP hired_blade) as elite tavern mercenary
    rp_hb = rp_by_id["hired_blade"]
    merc_defs.append(format_troop_py(
        "rp_assassin_droid",
        rp_hb,
        "fac_commoners",
        map_inv(rp_hb["inv"], idx_maps["rp"]),
        name_override="Ceremonial Assassin Droid",
        plural_override="Ceremonial Assassin Droids",
    ))

    TF_HERO_BIT = 0x10
    RP_ALIEN_SKIN = 2

    # RP 3 additional special tavern mercenaries (Arachnibrian Monk, Mercenary Assassin, Venusian Jellyfish)
    for new_id, src_id in (
        ("rp_arachnibrian_monk", "caravan_guard"),
        ("rp_mercenary_assassin", "mercenary_swordsman"),
        ("rp_venusian_jellyfish", "mercenary_crossbowman"),
    ):
        src_t = rp_by_id[src_id]
        merc_defs.append(format_troop_py(
            new_id,
            src_t,
            "fac_commoners",
            map_inv(src_t["inv"], idx_maps["rp"]),
        ))

    # RP 3 additional unique mercenaries (Camel Rider, Arachnibrian Monk Leader, Alien Mercenary Horseman; skin=2)
    for new_id, src_id, nm_ov, pl_ov in (
        ("rp_camel_rider", "camel_riders", "Camel Rider", "Camel Riders"),
        ("rp_arachnibrian_monk_leader", "caravan_master", "Arachnibrian Monk Leader", "Arachnibrian Monk Leaders"),
        ("rp_mercenary_horseman", "mercenary_horseman", "Alien Mercenary Horseman", "Alien Mercenary Horsemen"),
    ):
        src_t = rp_by_id[src_id]
        alien_merc_flags = ((src_t["flags"] & ~TF_HERO_BIT) & ~0xF) | RP_ALIEN_SKIN
        merc_defs.append(format_troop_py(
            new_id,
            src_t,
            "fac_commoners",
            map_inv(src_t["inv"], idx_maps["rp"]),
            name_override=nm_ov,
            plural_override=pl_ov,
            flags_override=alien_merc_flags,
        ))

    # DD's 2 custom mercenaries
    dd_flagellant = dd_by_id["caravan_guard"]
    merc_defs.append(format_troop_py(
        "dd_flagellant_fighter",
        dd_flagellant,
        "fac_commoners",
        map_inv(dd_flagellant["inv"], idx_maps["dd"]),
        name_override="Flagellant Fighter",
        plural_override="Flagellant Fighters",
    ))
    dd_wh = dd_by_id["mercenary_crossbowman"]
    merc_defs.append(format_troop_py(
        "dd_witch_hunter_crossbowman",
        dd_wh,
        "fac_commoners",
        map_inv(dd_wh["inv"], idx_maps["dd"]),
        name_override="Witch Hunter Crossbowman",
        plural_override="Witch Hunter Crossbowmen",
    ))

    # --- B. New Outlaw & Otherworld Invader Troops (inserted before town_walker_1 / soldiers_end) ---
    invader_defs = []
    dynamic_upgrade_lines = []

    def dd_itm(raw_name):
        return f"itm_dd_{sanitize_ident(raw_name)}"

    # DD Plague/Death 3-tier line
    invader_defs.append(format_troop_py(
        "dd_plague_zealot",
        dd_flagellant,
        "fac_outlaws",
        [dd_itm("plague_hood"), dd_itm("flagellant_outfit"), dd_itm("flagellant_body"), dd_itm("throwing_sickle"), "itm_sickle", "itm_club", "itm_wrapping_boots"],
        name_override="Plague Zealot",
        plural_override="Plague Zealots",
    ))
    invader_defs.append(format_troop_py(
        "dd_plague_doctor_cultist",
        dd_wh,
        "fac_outlaws",
        [dd_itm("plague_doctor"), dd_itm("doctor_outfit"), dd_itm("witch_crossbow"), dd_itm("silver_bolts"), dd_itm("throwing_skull"), "itm_leather_boots"],
        name_override="Plague Doctor Cultist",
        plural_override="Plague Doctor Cultists",
    ))
    invader_defs.append(format_troop_py(
        "dd_death_reaper",
        dd_by_id["swadian_knight"],
        "fac_outlaws",
        [dd_itm("black_death_hood"), dd_itm("bone_winged_helmet"), dd_itm("death_robe"), dd_itm("scythe1"), dd_itm("blood_hunter"), "itm_mail_boots"],
        name_override="Death Reaper",
        plural_override="Death Reapers",
    ))

    # RP Full K2..K5 Troop Trees (Funguian, Ancestral Khanate, Space Federation, Termite Colony) + 4 Commanders
    rp_idx_to_raw = {i: t["raw_id"] for i, t in enumerate(troops_rp)}
    rp_kingdom_trees = [
        ("k2", "vaegir_", "kingdom_2_lord", "Funguian Warlord"),
        ("k3", "khergit_", "kingdom_3_lord", "Ancestral Big Chief"),
        ("k4", "nord_", "kingdom_4_lord", "Space High Command"),
        ("k5", "rhodok_", "kingdom_5_lord", "Termite Overlord"),
    ]
    skip_substrings = ("_multiplayer", "_merchant", "_lady", "messenger", "deserter", "prison_guard", "castle_guard")

    for k_tag, src_pfx, lord_src_id, lord_fallback_name in rp_kingdom_trees:
        tree_map = {}
        tree_troops = []
        for t in troops_rp:
            rid = t["raw_id"]
            if rid.startswith(src_pfx) and not any(s in rid for s in skip_substrings):
                new_id = f"rp_{k_tag}_{rid}"
                tree_map[rid] = new_id
                tree_troops.append((new_id, t))
        for new_id, t in tree_troops:
            inv = map_inv(t["inv"], idx_maps["rp"])
            alien_flags = ((t["flags"] & ~TF_HERO_BIT) & ~0xF) | RP_ALIEN_SKIN
            invader_defs.append(format_troop_py(new_id, t, "fac_outlaws", inv, flags_override=alien_flags))
        # Reconstruct full branching upgrade / upgrade2 graph for this kingdom
        for new_id, t in tree_troops:
            u1_raw = rp_idx_to_raw.get(t["upg1"]) if t["upg1"] else None
            u2_raw = rp_idx_to_raw.get(t["upg2"]) if t["upg2"] else None
            u1 = tree_map.get(u1_raw) if u1_raw else None
            u2 = tree_map.get(u2_raw) if u2_raw else None
            if u1 and u2:
                dynamic_upgrade_lines.append(f'  upgrade2(troops, {new_id!r}, {u1!r}, {u2!r})')
            elif u1:
                dynamic_upgrade_lines.append(f'  upgrade(troops, {new_id!r}, {u1!r})')
            elif u2:
                dynamic_upgrade_lines.append(f'  upgrade(troops, {new_id!r}, {u2!r})')
        # Non-hero commander troop based on RP kingdom lord
        lord_t = rp_by_id[lord_src_id]
        lord_inv = map_inv(lord_t["inv"], idx_maps["rp"])
        lord_name = lord_t["name"].replace("_", " ")
        if lord_name in ("King Yaroglek", "King Graveth"):
            lord_name = lord_fallback_name
        lord_alien_flags = ((lord_t["flags"] & ~TF_HERO_BIT) & ~0xF) | RP_ALIEN_SKIN
        invader_defs.append(format_troop_py(
            f"rp_{k_tag}_lord",
            lord_t,
            "fac_outlaws",
            lord_inv,
            name_override=lord_name,
            plural_override=lord_name + "s",
            flags_override=lord_alien_flags,
        ))

    # RP Mutants / Bandits / Aquarian Raiders / True Werewolf Raiders
    rp_mutant_specs = [
        ("rp_rock_golem", "mountain_bandit", "fac_outlaws", None, None),
        ("rp_cactus_bandit", "forest_bandit", "fac_outlaws", None, None),
        ("rp_deadman_bandit", "steppe_bandit", "fac_outlaws", None, None),
        ("rp_saddled_bandit", "brigand", "fac_outlaws", None, None),
        ("rp_aquarian_raider", "sea_raider", "fac_outlaws", "Aquarian Raider", "Aquarian Raiders"),
    ]
    for new_id, src_id, fac_expr, nm_ov, pl_ov in rp_mutant_specs:
        src_t = rp_by_id[src_id]
        inv = map_inv(src_t["inv"], idx_maps["rp"])
        mutant_flags = ((src_t["flags"] & ~TF_HERO_BIT) & ~0xF) | RP_ALIEN_SKIN
        invader_defs.append(format_troop_py(
            new_id, src_t, fac_expr, inv, name_override=nm_ov, plural_override=pl_ov, flags_override=mutant_flags
        ))

    # True Werewolf Raider (distinct from K3 Ancestral Buffalo Rider, equipped with real RP werewolf helmets)
    ww_base = rp_by_id["khergit_lancer"]
    ww_flags = ((ww_base["flags"] & ~TF_HERO_BIT) & ~0xF) | RP_ALIEN_SKIN
    ww_inv = [
        "itm_rp_wermale",
        "itm_rp_werfemale",
        "itm_rp_reptileskin_jac",
        "itm_rp_bufskin_jak",
        "itm_rp_cowboy_boots",
        "itm_rp_enviro_gloves",
        "itm_rp_dagsord",
        "itm_rp_bastard_cimitar",
        "itm_battle_axe",
        "itm_throwing_axes",
        "itm_rp_ghost_horse",
    ]
    invader_defs.append(format_troop_py(
        "rp_werewolf_raider",
        ww_base,
        "fac_outlaws",
        ww_inv,
        name_override="Werewolf Raider",
        plural_override="Werewolf Raiders",
        flags_override=ww_flags,
    ))

    # --- C. In-place Overrides dictionary (applied by raw_id, preserving 1174 sentinels & factions) ---
    overrides = {}

    # C1. CDA K1..K5 soldiers + 5 kings + native bandits + CDA modified native NPCs/mercs
    cda_target_prefixes = ("swadian_", "vaegir_", "khergit_", "nord_", "rhodok_")
    cda_skip_suffixes = ("_multiplayer", "_multiplayer_ai", "_merchant", "_lady")
    cda_explicit = {
        "kingdom_1_lord", "kingdom_2_lord", "kingdom_3_lord", "kingdom_4_lord", "kingdom_5_lord",
        "looter", "mountain_bandit", "forest_bandit", "sea_raider", "steppe_bandit",
        "mercenary_swordsman", "mercenary_crossbowman", "mercenary_horseman", "mercenary_cavalry",
        "bandit", "brigand", "spy_walker_2",
    }
    for t in troops_cda:
        rid = t["raw_id"]
        if any(rid.endswith(sfx) for sfx in cda_skip_suffixes):
            continue
        if rid in cda_explicit or rid.startswith(cda_target_prefixes):
            inv = map_inv(t["inv"], idx_maps["cda"])
            f1, f2 = pack_troop_faces(t["faces"])
            overrides[rid] = {
                "name": t["name"].replace("_", " "),
                "plural": t["plural"].replace("_", " "),
                "flags": t["flags"],
                "inv": inv,
                "attrib": pack_troop_attrib(t["attrib"]),
                "wp": pack_troop_wp(t["wp"]),
                "skills": pack_troop_skills(t["skills"]),
                "f1": f1,
                "f2": f2,
                "keep_hero_flags": rid.startswith("kingdom_"),
            }

    # C2. K6 (The Dark Mech Dominion) <- RP K1 (swadian_*) mapped to sarranid_* slots + kingdom_6_lord + K6 lords
    k6_map = [
        ("sarranid_recruit", "swadian_recruit"),
        ("sarranid_footman", "swadian_militia"),
        ("sarranid_veteran_footman", "swadian_footman"),
        ("sarranid_infantry", "swadian_infantry"),
        ("sarranid_guard", "swadian_sergeant"),
        ("sarranid_skirmisher", "swadian_skirmisher"),
        ("sarranid_archer", "swadian_crossbowman"),
        ("sarranid_master_archer", "swadian_sharpshooter"),
        ("sarranid_horseman", "swadian_man_at_arms"),
        ("sarranid_mamluke", "swadian_knight"),
        ("sarranid_messenger", "swadian_messenger"),
        ("sarranid_deserter", "swadian_deserter"),
        ("sarranid_prison_guard", "swadian_prison_guard"),
        ("sarranid_castle_guard", "swadian_castle_guard"),
    ]
    for dst_id, rp_src_id in k6_map:
        src_t = rp_by_id[rp_src_id]
        inv = map_inv(src_t["inv"], idx_maps["rp"])
        f1, f2 = pack_troop_faces(src_t["faces"])
        overrides[dst_id] = {
            "name": src_t["name"].replace("_", " "),
            "plural": src_t["plural"].replace("_", " "),
            "flags": ((src_t["flags"] & ~0xF) | RP_ALIEN_SKIN),
            "inv": inv,
            "attrib": pack_troop_attrib(src_t["attrib"]),
            "wp": pack_troop_wp(src_t["wp"]),
            "skills": pack_troop_skills(src_t["skills"]),
            "f1": f1,
            "f2": f2,
            "keep_hero_flags": False,
        }

    # K6 King (kingdom_6_lord) <- RP kingdom_1_lord (Overlord Harlaus -> Overlord Hakim)
    rp_k1_king = rp_by_id["kingdom_1_lord"]
    overrides["kingdom_6_lord"] = {
        "name": "Dark Mech Overlord Hakim",
        "plural": "Overlord Hakim",
        "flags": None,
        "inv": map_inv(rp_k1_king["inv"], idx_maps["rp"]),
        "attrib": None,
        "wp": None,
        "skills": None,
        "f1": None,
        "f2": None,
        "keep_hero_flags": True,
    }
    # K6 Lords (knight_6_1..knight_6_20) <- RP knight_1_1..knight_1_20 Dark Mech equipment + 9 custom RP lord names
    renamed_k6_lords = []
    for n_lord in range(1, 21):
        rp_lord_id = f"knight_1_{n_lord}"
        if rp_lord_id in rp_by_id:
            rp_l = rp_by_id[rp_lord_id]
            base_l = base_by_id.get(rp_lord_id)
            lord_name = None
            lord_plural = None
            if base_l is not None and rp_l["name"] != base_l["name"]:
                lord_name = rp_l["name"].replace("_", " ")
                # Keep male lord flags intact for Warband marriage/dialogue script compatibility
                if lord_name == "Lady Mandrake":
                    lord_name = "Lord Mandrake"
                lord_plural = lord_name[5:] if lord_name.startswith("Lord ") else lord_name
                renamed_k6_lords.append((f"knight_6_{n_lord}", lord_name))
            overrides[f"knight_6_{n_lord}"] = {
                "name": lord_name,
                "plural": lord_plural,
                "flags": None,
                "inv": map_inv(rp_l["inv"], idx_maps["rp"]),
                "attrib": None,
                "wp": None,
                "skills": None,
                "f1": None,
                "f2": None,
                "keep_hero_flags": True,
            }

    # C2b. RP Modified Companions (npc1..npc16, strictly protecting DD Plague Doctor npc12 Jeremus)
    migrated_rp_companions = []
    for npc_i in range(1, 17):
        rid = f"npc{npc_i}"
        if rid == "npc12":
            continue
        rp_c = rp_by_id.get(rid)
        base_c = base_by_id.get(rid)
        if not rp_c or not base_c:
            continue
        rp_inv = map_inv(rp_c["inv"], idx_maps["rp"])
        name_changed = rp_c["name"] != base_c["name"]
        inv_changed = (rp_c["inv"] != base_c["inv"]) or any(sym.startswith("itm_rp_") for sym in rp_inv)
        if name_changed or inv_changed:
            overrides[rid] = {
                "name": rp_c["name"].replace("_", " ") if name_changed else None,
                "plural": rp_c["plural"].replace("_", " ") if name_changed else None,
                "flags": None,
                "inv": rp_inv,
                "attrib": None,
                "wp": None,
                "skills": None,
                "f1": None,
                "f2": None,
                "keep_hero_flags": True,
            }
            migrated_rp_companions.append((rid, rp_c["name"].replace("_", " "), rp_inv))

    # C3. DD Companion Jeremus (npc12), Tutorial Swordsman & Bonus Chests 1/2/3
    dd_jeremus = dd_by_id["npc12"]
    overrides["npc12"] = {
        "name": None,
        "plural": None,
        "flags": None,
        "inv": map_inv(dd_jeremus["inv"], idx_maps["dd"]),
        "attrib": None,
        "wp": None,
        "skills": None,
        "f1": None,
        "f2": None,
        "keep_hero_flags": True,
    }
    if "tutorial_swordsman" in dd_by_id:
        dd_tut = dd_by_id["tutorial_swordsman"]
        overrides["tutorial_swordsman"] = {
            "name": None,
            "plural": None,
            "flags": None,
            "inv": map_inv(dd_tut["inv"], idx_maps["dd"]),
            "attrib": None,
            "wp": None,
            "skills": None,
            "f1": None,
            "f2": None,
            "keep_hero_flags": False,
        }
    for chest_id in ("bonus_chest_1", "bonus_chest_2", "bonus_chest_3"):
        if chest_id in dd_by_id:
            ch = dd_by_id[chest_id]
            overrides[chest_id] = {
                "name": None,
                "plural": None,
                "flags": None,
                "inv": map_inv(ch["inv"], idx_maps["dd"]),
                "attrib": None,
                "wp": None,
                "skills": None,
                "f1": None,
                "f2": None,
                "keep_hero_flags": True,
            }

    # Write merged_ext_troops.py
    ext_path = os.path.join(DST_MS, "merged_ext_troops.py")
    with open(ext_path, "w", encoding="utf-8") as f:
        f.write("# Auto-generated by rebuild_merged_1174.py\n")
        f.write("from header_common import *\n")
        f.write("from header_troops import *\n")
        f.write("from ID_items import *\n")
        f.write("from ID_factions import *\n\n")

        f.write("MERCENARY_TROOPS = [\n")
        for line in merc_defs:
            f.write("  " + line + ",\n")
        f.write("]\n\n")

        f.write("INVADER_TROOPS = [\n")
        for line in invader_defs:
            f.write("  " + line + ",\n")
        f.write("]\n\n")

        f.write("TROOP_OVERRIDES = {\n")
        for rid, ov in sorted(overrides.items()):
            inv_str = "[" + ", ".join(ov["inv"]) + "]"
            f.write(
                f"  {rid!r}: {{"
                f"'name': {ov['name']!r}, 'plural': {ov['plural']!r}, "
                f"'flags': {ov['flags']!r}, 'inv': {inv_str}, "
                f"'attrib': {ov['attrib']!r}, 'wp': {ov['wp']!r}, 'skills': {ov['skills']!r}, "
                f"'f1': {hex(ov['f1']) if ov['f1'] is not None else 'None'}, "
                f"'f2': {hex(ov['f2']) if ov['f2'] is not None else 'None'}, "
                f"'keep_hero_flags': {ov['keep_hero_flags']!r}}},\n"
            )
        f.write("}\n\n")

        f.write('''def apply_troop_extensions(troops):
  # 1. Apply in-place overrides by troop id (preserving 1.174 faction/scene/sentinel order)
  for t in troops:
    ov = TROOP_OVERRIDES.get(t[0])
    if not ov:
      continue
    if ov['name'] is not None:
      t[1] = ov['name']
    if ov['plural'] is not None:
      t[2] = ov['plural']
    if ov['flags'] is not None and not ov['keep_hero_flags']:
      t[3] = ov['flags']
    if ov['inv']:
      t[7] = ov['inv']
    if ov['attrib'] is not None:
      t[8] = ov['attrib']
    if ov['wp'] is not None:
      t[9] = ov['wp']
    if ov['skills'] is not None:
      t[10] = ov['skills']
    if ov['f1'] is not None and len(t) > 11:
      t[11] = ov['f1']
    if ov['f2'] is not None and len(t) > 12:
      t[12] = ov['f2']

  # 2. Insert tavern mercenaries right before mercenaries_end
  merc_idx = next(i for i, t in enumerate(troops) if t[0] == "mercenaries_end")
  troops[merc_idx:merc_idx] = MERCENARY_TROOPS

  # 3. Insert outlaw/invader troops right before town_walker_1 (soldiers_end)
  sol_end_idx = next(i for i, t in enumerate(troops) if t[0] == "town_walker_1")
  troops[sol_end_idx:sol_end_idx] = INVADER_TROOPS


def apply_merged_upgrades(troops):
  # RP watchman -> rp_gambler_hire branch (replaces watchman's 2nd native branch)
  upgrade2(troops, "watchman", "caravan_guard", "rp_gambler_hire")
  # RP tavern mercenaries full upgrade chain
  upgrade(troops, "rp_gambler_hire", "rp_merc_bandit")
  upgrade2(troops, "rp_merc_bandit", "rp_merc_villain", "rp_mercenary_scorpion")
  upgrade2(troops, "rp_merc_villain", "rp_tarusaur_rider", "rp_assassin_droid")
  upgrade2(troops, "rp_arachnibrian_monk", "rp_arachnibrian_monk_leader", "rp_mercenary_assassin")
  upgrade2(troops, "rp_mercenary_assassin", "rp_assassin_droid", "rp_mercenary_scorpion")
  upgrade(troops, "rp_mercenary_horseman", "rp_tarusaur_rider")
  # DD mercenaries
  upgrade(troops, "dd_flagellant_fighter", "dd_witch_hunter_crossbowman")
  # DD plague/death invaders
  upgrade(troops, "dd_plague_zealot", "dd_plague_doctor_cultist")
  upgrade(troops, "dd_plague_doctor_cultist", "dd_death_reaper")
  # RP mutants
  upgrade(troops, "rp_cactus_bandit", "rp_deadman_bandit")
''')
        f.write("  # RP full K2..K5 branching kingdom upgrade trees\n")
        for uline in dynamic_upgrade_lines:
            f.write(uline + "\n")

    # Mount into module_troops.py
    mt_path = os.path.join(DST_MS, "module_troops.py")
    with open(mt_path, "r", encoding="latin-1") as f:
        mt_txt = f.read()
    anchor = "#Troop upgrade declarations"
    assert anchor in mt_txt, "Could not find upgrade anchor in module_troops.py"
    mt_txt = mt_txt.replace(
        anchor,
        "from merged_ext_troops import apply_troop_extensions, apply_merged_upgrades\n"
        "apply_troop_extensions(troops)\n\n" + anchor,
        1,
    )
    mt_txt = mt_txt.rstrip() + "\n\napply_merged_upgrades(troops)\n"
    with open(mt_path, "w", encoding="latin-1") as f:
        f.write(mt_txt)

    # Pre-generate ID_troops.py so module_party_templates.py can import trp_dd_*/trp_rp_* on first build pass
    gen_trp = (
        "import sys; sys.path.insert(0, '.'); "
        "from process_common import convert_to_identifier; "
        "from module_troops import troops; "
        "f = open('ID_troops.py', 'w'); "
        "[f.write('trp_%s = %d\\n' % (convert_to_identifier(troops[i][0]), i)) for i in range(len(troops))]; "
        "f.close()"
    )
    res = subprocess.run([sys.executable, "-c", gen_trp], cwd=DST_MS, capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit(f"Failed to pre-generate ID_troops.py:\n{res.stdout}\n{res.stderr}")

    print(
        f"[4/7] Built merged_ext_troops.py: {len(merc_defs)} new mercenaries, "
        f"{len(invader_defs)} new invader troops, {len(overrides)} troop overrides "
        f"(renamed {len(renamed_k6_lords)} K6 Dark Mech lords, migrated {len(migrated_rp_companions)} RP companions; DD npc12 Jeremus protected)"
    )
    for c_rid, c_name, c_inv in migrated_rp_companions:
        print(f"      RP companion {c_rid} ({c_name}): {c_inv}")


def patch_party_templates_and_spawners():
    """Patch module_party_templates.py (+6 full armies), module_triggers.py (immediate spawn) & module_simple_triggers.py (36h respawn + patrol AI)."""
    mpt_path = os.path.join(DST_MS, "module_party_templates.py")
    with open(mpt_path, "r", encoding="latin-1") as f:
        txt = f.read()

    # CDA bandit template renames
    txt = txt.replace('("forest_bandits","Forest Bandits",', '("forest_bandits","Thieves",', 1)
    txt = txt.replace('("sea_raiders","Sea Raiders",', '("sea_raiders","Pesky Drunks",', 1)

    # Max 6 troop stacks per Warband party_template! Each army carries full low/mid/high/ranged/cav + commander.
    new_templates = '''
  # Three-way merged full-strength roaming armies (DD + RP 4 otherworld kingdoms + mutants)
  ("dd_plague_horde", "Plague Horde", icon_axeman|carries_goods(4), 0, fac_outlaws, bandit_personality, [(trp_dd_plague_zealot, 10, 24), (trp_dd_plague_doctor_cultist, 4, 12), (trp_dd_flagellant_fighter, 4, 10), (trp_dd_witch_hunter_crossbowman, 3, 8), (trp_dd_death_reaper, 2, 6)]),
  ("rp_funguian_raiders", "Funguian Expedition", icon_axeman|carries_goods(4), 0, fac_outlaws, bandit_personality, [(trp_rp_k2_vaegir_recruit, 10, 22), (trp_rp_k2_vaegir_footman, 6, 14), (trp_rp_k2_vaegir_archer, 5, 12), (trp_rp_k2_vaegir_guard, 3, 8), (trp_rp_k2_vaegir_knight, 2, 6), (trp_rp_k2_lord, 1, 1)]),
  ("rp_ancestral_horde", "Ancestral Khanate Horde", icon_khergit|carries_goods(4), 0, fac_outlaws, bandit_personality, [(trp_rp_k3_khergit_tribesman, 8, 18), (trp_rp_k3_khergit_skirmisher, 6, 14), (trp_rp_k3_khergit_horseman, 5, 12), (trp_rp_k3_khergit_veteran_horse_archer, 4, 10), (trp_rp_k3_khergit_lancer, 3, 8), (trp_rp_k3_lord, 1, 1)]),
  ("rp_space_federation_patrol", "Space Federation Expedition", icon_gray_knight|carries_goods(4), 0, fac_outlaws, bandit_personality, [(trp_rp_k4_nord_recruit, 8, 18), (trp_rp_k4_nord_warrior, 6, 14), (trp_rp_k4_nord_veteran, 4, 10), (trp_rp_k4_nord_champion, 3, 8), (trp_rp_k4_nord_veteran_archer, 4, 10), (trp_rp_k4_lord, 1, 1)]),
  ("rp_termite_swarm", "Termite Colony Swarm", icon_axeman|carries_goods(4), 0, fac_outlaws, bandit_personality, [(trp_rp_k5_rhodok_tribesman, 10, 24), (trp_rp_k5_rhodok_spearman, 6, 14), (trp_rp_k5_rhodok_veteran_spearman, 4, 10), (trp_rp_k5_rhodok_sergeant, 3, 8), (trp_rp_k5_rhodok_sharpshooter, 4, 10), (trp_rp_k5_lord, 1, 1)]),
  ("rp_red_planet_mutants", "Red Planet Mutants", icon_khergit|carries_goods(4), 0, fac_outlaws, bandit_personality, [(trp_rp_rock_golem, 4, 10), (trp_rp_cactus_bandit, 6, 16), (trp_rp_deadman_bandit, 4, 12), (trp_rp_werewolf_raider, 3, 8), (trp_rp_saddled_bandit, 4, 10), (trp_rp_aquarian_raider, 4, 10)]),
]
'''
    idx = txt.rfind("]")
    assert idx != -1
    txt = txt[:idx] + new_templates
    with open(mpt_path, "w", encoding="latin-1") as f:
        f.write(txt)

    pt_list = [
        "pt_dd_plague_horde",
        "pt_rp_funguian_raiders",
        "pt_rp_ancestral_horde",
        "pt_rp_space_federation_patrol",
        "pt_rp_termite_swarm",
        "pt_rp_red_planet_mutants",
    ]

    def build_spawn_ops(cap):
        lines = ["     (set_spawn_radius, 18),"]
        for pt in pt_list:
            lines.extend([
                "     (try_begin),",
                f'       (store_num_parties_of_template, ":num_parties", "{pt}"),',
                f'       (lt, ":num_parties", {cap}),',
                '       (store_random_in_range, ":spawn_point", towns_begin, towns_end),',
                f'       (spawn_around_party, ":spawn_point", "{pt}"),',
                '       (assign, ":new_party", reg0),',
                '       (party_set_ai_behavior, ":new_party", ai_bhvr_patrol_location),',
                '       (party_set_ai_object, ":new_party", ":spawn_point"),',
                '       (party_set_ai_patrol_radius, ":new_party", 20),',
                "     (try_end),",
            ])
        return "\n".join(lines)

    # 1. Immediate startup spawner in module_triggers.py (fires once at 0.1h so all 6 armies are active immediately)
    mtr_path = os.path.join(DST_MS, "module_triggers.py")
    with open(mtr_path, "r", encoding="latin-1") as f:
        tr_txt = f.read()
    init_trigger = f'''
  # Three-way merged initial roaming armies spawner (fires once immediately on new game)
  (0.1, 0, ti_once, [],
   [
{build_spawn_ops(1)}
   ]),
]
'''
    idx = tr_txt.rfind("]")
    assert idx != -1
    tr_txt = tr_txt[:idx] + init_trigger
    with open(mtr_path, "w", encoding="latin-1") as f:
        f.write(tr_txt)

    # 2. Periodic 36-hour spawner in module_simple_triggers.py (max 2 parties per template + patrol AI)
    mst_path = os.path.join(DST_MS, "module_simple_triggers.py")
    with open(mst_path, "r", encoding="latin-1") as f:
        st_txt = f.read()
    spawn_trigger = f'''
  # Three-way merged special roaming armies spawner (max 2 parties per template, checked every 36 hours)
  (36,
   [
{build_spawn_ops(2)}
   ]),
]
'''
    idx = st_txt.rfind("]")
    assert idx != -1
    st_txt = st_txt[:idx] + spawn_trigger
    with open(mst_path, "w", encoding="latin-1") as f:
        f.write(st_txt)
    print("[5/8] Patched module_party_templates.py (+6 full armies), module_triggers.py (0.1h initial spawn) & module_simple_triggers.py (+36h patrol spawner)")


def patch_particle_systems():
    """Apply CDA enhanced dark blood spray parameters to game_blood and game_blood_2 in module_particle_systems.py."""
    mps_path = os.path.join(DST_MS, "module_particle_systems.py")
    with open(mps_path, "r", encoding="latin-1") as f:
        txt = f.read()

    old_block_re = re.compile(
        r'(?ms)^[ \t]+\("game_blood",\s*psf_billboard_3d.*?^[ \t]+\("game_blood_2",\s*psf_billboard_3d.*?^[ \t]+\),',
    )
    new_block = '''    ("game_blood", psf_billboard_3d | psf_randomize_size | psf_randomize_rotation, "prt_mesh_blood_3",
     500, 0.65, 3.5, 0.6, 0, 0,        # CDA enhanced dark blood spray
     (0.0, 0.7), (0.7, 0.7),           # alpha keys
     (0.1, 0.2), (1.0, 0.2),           # red keys
     (0.1, 0.2), (1.0, 0.2),           # green keys
     (0.1, 0.2), (1.0, 0.2),           # blue keys
     (0.0, 0.015), (0.5, 0.30),        # scale keys
     (0.0, 0.05, 0.0),                 # emit box size
     (0.0, 1.5, 0.4),                  # emit velocity
     0.9,                              # emit dir randomness
     120,                              # rotation speed
     0.0,                              # rotation damping
    ),
    ("game_blood_2", psf_billboard_3d | psf_randomize_size | psf_randomize_rotation, "prt_mesh_blood_3",
     2000, 0.60, 3.5, 0.5, 0, 0,       # CDA enhanced dark blood mist
     (0.0, 0.25), (0.7, 0.1),          # alpha keys
     (0.1, 0.2), (1.0, 0.2),           # red keys
     (0.1, 0.2), (1.0, 0.2),           # green keys
     (0.1, 0.2), (1.0, 0.2),           # blue keys
     (0.0, 0.15), (0.5, 0.45),         # scale keys
     (0.01, 0.2, 0.01),                # emit box size
     (1.4, 1.4, 0.2),                  # emit velocity
     0.3,                              # emit dir randomness
     150,                              # rotation speed
     0.0,                              # rotation damping
    ),'''
    m = old_block_re.search(txt)
    assert m, "Could not locate game_blood / game_blood_2 block in module_particle_systems.py"
    txt = txt[:m.start()] + new_block + txt[m.end():]
    with open(mps_path, "w", encoding="latin-1") as f:
        f.write(txt)
    print("[6/8] Patched module_particle_systems.py (CDA dark enhanced blood spray)")


def patch_skins():
    """Append 3rd skin 'rp_alien' (index 2) to Module_system_merged_1174/module_skins.py for K6 & RP troops."""
    ms_path = os.path.join(DST_MS, "module_skins.py")
    with open(ms_path, "r", encoding="latin-1") as f:
        txt = f.read()

    # Exact 14 hair meshes from Red_Planet_1.65_Mod/Resource/hair.brf (renamed rp_hair_* in rp_sarranid_mars.brf)
    rp_hair_meshes = [
        "rp_hair_man_hair_m",
        "rp_hair_man_hair_n",
        "rp_hair_man_hair_o",
        "rp_hair_man_hair_p",
        "rp_hair_man_hair_q",
        "rp_hair_man_hair_r",
        "rp_hair_man_hair_s",
        "rp_hair_woman_hair_n",
        "rp_hair_woman_hair_o",
        "rp_hair_woman_hair_p",
        "rp_hair_woman_hair_q",
        "rp_hair_woman_hair_r",
        "rp_hair_woman_hair_s",
        "rp_hair_woman_hair_t",
    ]

    # Dynamically collect RP male face textures (manface_*.dds) -> rp_manface_* materials
    rp_tex_dir = os.path.join(DIR_RP, "Textures")
    rp_manface_mats = sorted(
        f"rp_{os.path.splitext(fn)[0].lower()}"
        for fn in os.listdir(rp_tex_dir)
        if fn.lower().startswith("manface_") and fn.lower().endswith(".dds")
    )
    assert rp_manface_mats, f"No manface_*.dds found in {rp_tex_dir}"

    face_entries = ",\n     ".join(
        f'("{mat}", 0xffd0e0e0, ["hair_blonde"], [0xffffffff, 0xffb04717, 0xff502a19, 0xff19100c])'
        for mat in rp_manface_mats
    )
    hair_list_py = "[" + ", ".join(repr(h) for h in rp_hair_meshes) + "]"

    rp_alien_skin = f'''
  (
    "rp_alien", 0,
    "man_body", "man_calf_l", "m_handL",
    "male_head", man_face_keys,
    {hair_list_py}, #rp_alien_hair_meshes
    ["beard_e","beard_d","beard_k","beard_l","beard_i","beard_j","beard_z","beard_m","beard_n","beard_y","beard_p","beard_o", "beard_v", "beard_f", "beard_b", "beard_c","beard_t","beard_u","beard_r","beard_s","beard_a","beard_h","beard_g"], #beard meshes
    ["hair_blonde", "hair_red", "hair_brunette", "hair_black", "hair_white"], #hair textures
    ["beard_blonde","beard_red","beard_brunette","beard_black","beard_white"], #beard_materials
    [{face_entries},
     ], #rp_alien_face_textures
    [(voice_die,"snd_man_die"),(voice_hit,"snd_man_hit"),(voice_grunt,"snd_man_grunt"),(voice_grunt_long,"snd_man_grunt_long"),(voice_yell,"snd_man_yell"),(voice_stun,"snd_man_stun"),(voice_victory,"snd_man_victory")], #voice sounds
    "skel_human", 1.0,
    psys_game_blood,psys_game_blood_2,
    [[1.7, comp_greater_than, (1.0,face_width), (1.0,temple_width)],
     [0.3, comp_less_than, (1.0,face_width), (1.0,temple_width)],
     [1.7, comp_greater_than, (1.0,face_width), (1.0,face_depth)],
     [0.3, comp_less_than, (1.0,eyebrow_height), (1.0,eyebrow_position)],
     [1.7, comp_greater_than, (1.0,eyebrow_height), (1.0,eyebrow_position)],
     [-0.7, comp_less_than, (1.0,nose_size), (-1.0,nose_shape)],
     [0.7, comp_greater_than, (1.0,nose_size), (-1.0,nose_shape)],
     [2.7, comp_greater_than, (1.0,chin_size), (1.0,mouth_nose_distance), (1.0,nose_height), (-1.0,face_width)],
     ]
  ),
]
'''
    # Expand 'woman' skin (index 1) face_textures with +7 unique female faces (1 DD + 6 RP)
    extra_woman_faces = [
        ("dd_womanface_african_aged", "0xff808080", "[0xff120808, 0xff007080c]"),
        ("rp_womanface_2_aged", "0xffdfdfdf", "[0xffa5481f, 0xff502a19, 0xff19100c, 0xff0c0d19]"),
        ("rp_womanface_3_aged", "0xffdfdfdf", "[0xffa5481f, 0xff502a19, 0xff19100c, 0xff0c0d19]"),
        ("rp_womanface_a", "0xffe8dfe5", "[0xff502a19, 0xff19100c, 0xff0c0d19]"),
        ("rp_womanface_african", "0xff808080", "[0xff120808, 0xff007080c]"),
        ("rp_womanface_african_old", "0xff808080", "[0xff120808, 0xff007080c]"),
        ("rp_womanface_b", "0xffdfdfdf", "[0xffa5481f, 0xff502a19, 0xff19100c, 0xff0c0d19]"),
    ]
    woman_anchor = "],#woman_face_textures"
    assert woman_anchor in txt, "Could not locate woman_face_textures anchor in module_skins.py"
    extra_woman_py = "\n".join(
        f'     ("{mat}",{col},["hair_blonde"],{hcols}),'
        for mat, col, hcols in extra_woman_faces
    )
    txt = txt.replace(woman_anchor, extra_woman_py + "\n     " + woman_anchor, 1)

    idx = txt.rfind("]")
    assert idx != -1, "Could not locate closing ']' in module_skins.py"
    txt = txt[:idx] + rp_alien_skin
    with open(ms_path, "w", encoding="latin-1") as f:
        f.write(txt)
    print(
        f"[6c/7] Patched module_skins.py (+{len(extra_woman_faces)} DD/RP woman faces; "
        f"+rp_alien skin idx=2: {len(rp_hair_meshes)} rp_hair_* meshes, {len(rp_manface_mats)} rp_manface_* materials)"
    )


def patch_scenes():
    """Update town_6_center (Praven) and town_7_center (Uxkhal) terrain codes in module_scenes.py to match CDA's modified .sco files."""
    ms_path = os.path.join(DST_MS, "module_scenes.py")
    with open(ms_path, "r", encoding="latin-1") as f:
        txt = f.read()

    terrain_updates = {
        "town_6_center": "0x3000148000025896000074e600006c260000125a",
        "town_7_center": "0x30050d0d0002d4b300000e2f000027d200005f66",
    }
    for scn_id, new_code in terrain_updates.items():
        pat = re.compile(rf'(\("{re.escape(scn_id)}",[^\n]*?")(0x[0-9a-fA-F]+)(")')
        m = pat.search(txt)
        assert m, f"Could not find terrain code for {scn_id} in module_scenes.py"
        txt = txt[:m.start(2)] + new_code + txt[m.end(2):]

    with open(ms_path, "w", encoding="latin-1") as f:
        f.write(txt)
    print("[6b/7] Patched module_scenes.py (CDA town_6_center & town_7_center terrain codes)")


def build_scene_props_extension():
    """Parse CDA's appended spr_Swadia_* props and append to module_scene_props.py."""
    cda_props = parse_cda_swadia_props(
        os.path.join(DIR_CDA, "scene_props.txt"),
        os.path.join(DIR_1010, "scene_props.txt"),
    )
    # Filter out any prop already present in Warband 1.174 ID_scene_props.py
    existing_1174 = set()
    with open(os.path.join(DST_MS, "ID_scene_props.py"), "r", encoding="latin-1") as f:
        for line in f:
            m = re.match(r"^spr_(\S+)\s*=", line.strip())
            if m:
                existing_1174.add(m.group(1))
    cda_props = [p for p in cda_props if p[0] not in existing_1174]
    assert len(cda_props) >= 45, f"Expected >= 45 CDA props, got {len(cda_props)}"

    ext_path = os.path.join(DST_MS, "merged_ext_props.py")
    with open(ext_path, "w", encoding="utf-8") as f:
        f.write("# Auto-generated by rebuild_merged_1174.py\n")
        f.write("merged_ext_props = [\n")
        for pid, flags, mesh, body in cda_props:
            f.write(f"  ({pid!r}, {flags}, {mesh!r}, {body!r}, []),\n")
        f.write("]\n")

    msp_path = os.path.join(DST_MS, "module_scene_props.py")
    with open(msp_path, "r", encoding="latin-1") as f:
        txt = f.read()
    txt = txt.rstrip() + "\n\nfrom merged_ext_props import merged_ext_props\nscene_props.extend(merged_ext_props)\n"
    with open(msp_path, "w", encoding="latin-1") as f:
        f.write(txt)

    print(f"[6/7] Built merged_ext_props.py (+{len(cda_props)} CDA spr_Swadia_* props)")
    return cda_props


def compile_and_verify(item_counts, meshes_by_mod, fallback_logs, cda_props):
    """Run build_module.sh, verify all invariants, and emit merged_1174_manifest.json."""
    sh_path = os.path.join(DST_MS, "build_module.sh")
    print("[7/7] Running full build: bash Module_system_merged_1174/build_module.sh ...")
    res = subprocess.run(["bash", sh_path], capture_output=True, text=True)
    if res.stdout:
        print(res.stdout)
    if res.stderr:
        print("STDERR:", res.stderr)
    if res.returncode != 0:
        raise SystemExit(f"Build failed with exit code {res.returncode}")

    combined = (res.stdout or "") + "\n" + (res.stderr or "")
    for pat in ("ERROR:", "Error:", "Traceback", "NameError", "AttributeError", "TypeError", "SyntaxError"):
        if pat in combined:
            raise SystemExit(f"Build output contained forbidden error pattern: {pat}")

    # Verify version headers
    expected_headers = {
        "item_kinds1.txt": "itemsfile version 3",
        "troops.txt": "troopsfile version 2",
        "conversation.txt": "dialogsfile version 2",
        "sounds.txt": "soundsfile version 3",
        "factions.txt": "factionsfile version 1",
        "party_templates.txt": "partytemplatesfile version 1",
        "scene_props.txt": "scene_propsfile version 1",
    }
    for fn, hdr in expected_headers.items():
        first = read_lines(os.path.join(EXPORT_DIR, fn))[0].strip()
        assert first == hdr, f"{fn}: got {first!r}, expected {hdr!r}"

    # Helper to find duplicate symbols in an ID_*.py file
    def find_dups(id_pairs):
        counts_map = {}
        for s, _ in id_pairs:
            counts_map[s] = counts_map.get(s, 0) + 1
        return sorted([s for s, c in counts_map.items() if c > 1])

    # Verify ID_items.py: zero duplicates for added itm_cda_/itm_dd_/itm_rp_, log pre-existing native 1.174 dups
    item_ids = []
    items_end_idx = None
    with open(os.path.join(DST_MS, "ID_items.py"), "r", encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^(itm_\S+)\s*=\s*(\d+)", line.strip())
            if m:
                sym, idx = m.group(1), int(m.group(2))
                item_ids.append((sym, idx))
                if sym == "itm_items_end":
                    items_end_idx = idx
    all_item_dups = find_dups(item_ids)
    new_item_dups = [s for s in all_item_dups if s.startswith(("itm_cda_", "itm_dd_", "itm_rp_"))]
    assert not new_item_dups, f"Duplicate added item IDs found: {new_item_dups}"
    native_item_dups = [s for s in all_item_dups if not s.startswith(("itm_cda_", "itm_dd_", "itm_rp_"))]
    assert items_end_idx is not None
    for sym, idx in item_ids:
        if sym.startswith(("itm_cda_", "itm_dd_", "itm_rp_")):
            assert idx < items_end_idx, f"{sym} ({idx}) is NOT before itm_items_end ({items_end_idx})!"

    # Verify ID_troops.py: zero duplicates for added troops, log pre-existing native 1.174 dups
    troop_ids = []
    merc_end_idx = None
    with open(os.path.join(DST_MS, "ID_troops.py"), "r", encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^(trp_\S+)\s*=\s*(\d+)", line.strip())
            if m:
                sym, idx = m.group(1), int(m.group(2))
                troop_ids.append((sym, idx))
                if sym == "trp_mercenaries_end":
                    merc_end_idx = idx
    all_troop_dups = find_dups(troop_ids)
    new_troop_dups = [s for s in all_troop_dups if s.startswith(("trp_cda_", "trp_dd_", "trp_rp_"))]
    assert not new_troop_dups, f"Duplicate added troop IDs found: {new_troop_dups}"
    native_troop_dups = [s for s in all_troop_dups if not s.startswith(("trp_cda_", "trp_dd_", "trp_rp_"))]
    assert merc_end_idx is not None
    expected_mercs = [
        "trp_rp_gambler_hire", "trp_rp_merc_bandit", "trp_rp_merc_villain",
        "trp_rp_tarusaur_rider", "trp_rp_mercenary_scorpion", "trp_rp_assassin_droid",
        "trp_rp_arachnibrian_monk", "trp_rp_mercenary_assassin", "trp_rp_venusian_jellyfish",
        "trp_rp_camel_rider", "trp_rp_arachnibrian_monk_leader", "trp_rp_mercenary_horseman",
        "trp_dd_flagellant_fighter", "trp_dd_witch_hunter_crossbowman",
    ]
    trp_idx_map = dict(troop_ids)
    for m_sym in expected_mercs:
        assert m_sym in trp_idx_map, f"Missing mercenary {m_sym}"
        assert trp_idx_map[m_sym] < merc_end_idx, f"{m_sym} ({trp_idx_map[m_sym]}) >= trp_mercenaries_end ({merc_end_idx})"

    # Verify ID_party_templates.py & ID_scene_props.py: zero duplicates for added symbols
    pt_ids = []
    with open(os.path.join(DST_MS, "ID_party_templates.py"), "r", encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^(pt_\S+)\s*=\s*(\d+)", line.strip())
            if m:
                pt_ids.append((m.group(1), int(m.group(2))))
    all_pt_dups = find_dups(pt_ids)
    new_pt_dups = [s for s in all_pt_dups if s.startswith(("pt_dd_", "pt_rp_"))]
    assert not new_pt_dups, f"Duplicate added party_template IDs found: {new_pt_dups}"

    spr_ids = []
    with open(os.path.join(DST_MS, "ID_scene_props.py"), "r", encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^(spr_\S+)\s*=\s*(\d+)", line.strip())
            if m:
                spr_ids.append((m.group(1), int(m.group(2))))
    all_spr_dups = find_dups(spr_ids)
    added_spr_syms = {f"spr_{p[0]}" for p in cda_props}
    new_spr_dups = [s for s in all_spr_dups if s in added_spr_syms]
    assert not new_spr_dups, f"Duplicate added scene_prop IDs found: {new_spr_dups}"
    native_spr_dups = [s for s in all_spr_dups if s not in added_spr_syms]

    # Verify item_kinds1.txt numeric integrity & trigger spot-check
    itm_lines = read_lines(os.path.join(EXPORT_DIR, "item_kinds1.txt"))
    total_items = int(itm_lines[1].strip())
    trigger_spot_check = {}
    for k, line in enumerate(itm_lines):
        s = line.strip()
        if s.startswith(("itm_cda_mime_gloves ", "itm_cda_ghost_hands ")):
            # v3 format: item line, faction count line, optional faction list line, trigger count line
            sym = s.split()[0]
            fcnt = int(itm_lines[k + 1].strip())
            toff = 2 if fcnt == 0 else 3
            tcnt = itm_lines[k + toff].strip()
            assert tcnt == "0", f"Expected 0 triggers for {sym}, got {tcnt}"
            trigger_spot_check[sym] = f"factions={fcnt}, triggers={tcnt} (stripped OK)"
        elif s.startswith(("itm_cda_cult_crossbow ", "itm_dd_witch_crossbow ", "itm_rp_laser_pistol_a ", "itm_rp_flint_shock_pistol ")):
            sym = s.split()[0]
            fcnt = int(itm_lines[k + 1].strip())
            toff = 2 if fcnt == 0 else 3
            tcnt = itm_lines[k + toff].strip()
            tline = itm_lines[k + toff + 1].strip() if k + toff + 1 < len(itm_lines) else ""
            assert tcnt == "1" and tline.startswith("-51.000000"), f"Unexpected firearm trigger for {sym}: {tcnt} / {tline}"
            trigger_spot_check[sym] = f"factions={fcnt}, triggers={tcnt} ({tline[:42]}...)"

    # Verify skins.txt has 3 skins including rp_alien, rp_manface_, rp_hair_
    skins_lines = read_lines(os.path.join(EXPORT_DIR, "skins.txt"))
    assert skins_lines[0].strip().startswith("skins_file version"), f"Unexpected skins.txt header: {skins_lines[0]}"
    skins_count = int(skins_lines[1].strip())
    skins_full = "\n".join(skins_lines)
    assert skins_count == 3, f"Expected 3 skins in skins.txt, got {skins_count}"
    assert "rp_alien" in skins_full and "rp_manface_" in skins_full and "rp_hair_" in skins_full, "skins.txt missing rp_alien/rp_manface_/rp_hair_"

    # Write manifest for Phase 2 asset assembly
    manifest = {
        "counts": {
            "total_items": total_items,
            "items_end_index": items_end_idx,
            "added_items": item_counts,
            "total_troops": len(troop_ids),
            "mercenaries_end_index": merc_end_idx,
            "added_mercenaries": expected_mercs,
            "added_scene_props": len(cda_props),
            "added_party_templates": [
                "pt_dd_plague_horde",
                "pt_rp_red_planet_mutants",
            ],
        },
        "native_1174_preexisting_duplicates": {
            "items": native_item_dups,
            "troops": native_troop_dups,
            "party_templates": [s for s in all_pt_dups if s not in new_pt_dups],
            "scene_props": native_spr_dups,
        },
        "trigger_spot_check": trigger_spot_check,
        "factions": {
            "fac_kingdom_1": "The Calradia Guard",
            "fac_kingdom_2": "Noble Deceivers",
            "fac_kingdom_3": "The Rowdies",
            "fac_kingdom_4": "The Cleaver Clan",
            "fac_kingdom_5": "The Unholy Circle",
            "fac_kingdom_6": "The Dark Mech Dominion",
            "fac_kingdom_7": "Kingdom of The Funguian",
            "fac_kingdom_8": "The Ancestral Khanate",
            "fac_kingdom_9": "The Space Federation",
            "fac_kingdom_10": "The Termite Colony",
        },
        "item_meshes_by_mod": {k: sorted(v) for k, v in meshes_by_mod.items()},
        "all_imported_item_meshes": sorted(set().union(*meshes_by_mod.values())),
        "scene_prop_meshes": sorted({m for _, _, m, _ in cda_props if m != "0"}),
        "scene_prop_bodies": sorted({b for _, _, _, b in cda_props if b != "0"}),
        "fallback_mapping_count": len(fallback_logs),
        "fallback_mappings_sample": fallback_logs[:30],
    }
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print("\n=== Phase 1B Verification Summary ===")
    print(f"  Items total: {total_items} (items_end={items_end_idx}; added CDA={item_counts['cda']}, DD={item_counts['dd']}, RP={item_counts['rp']}; added dups=0)")
    print(f"  Native 1.174 pre-existing duplicate IDs: items={native_item_dups}, troops={native_troop_dups}, scene_props={native_spr_dups}")
    print(f"  Troops total: {len(troop_ids)} (mercenaries_end={merc_end_idx}; added dups=0)")
    print(f"  Party templates total: {len(pt_ids)} (+{len(manifest['counts']['added_party_templates'])} roaming templates; added dups=0)")
    print(f"  Scene props total: {len(spr_ids)} (+{len(cda_props)} CDA props; added dups=0)")
    print(f"  Trigger spot-check: {trigger_spot_check}")
    print(f"  Manifest meshes/bodies: item_meshes={len(manifest['all_imported_item_meshes'])} (CDA={len(manifest['item_meshes_by_mod']['cda'])}, DD={len(manifest['item_meshes_by_mod']['dd'])}, RP={len(manifest['item_meshes_by_mod']['rp'])}), scene_prop_meshes={len(manifest['scene_prop_meshes'])}, scene_prop_bodies={len(manifest['scene_prop_bodies'])}")
    print(f"  Fallback 1.010->1.174 item mappings: {len(fallback_logs)} (sample={fallback_logs[:10]})")
    print(f"  Manifest written: {MANIFEST_PATH}")
    print("ALL PHASE 1B CHECKS PASSED.")


def main():
    prepare_clean_ms()
    native_1174_items = load_native_1174_item_ids()
    items_1010 = parse_items_v2(os.path.join(DIR_1010, "item_kinds1.txt"))
    items_cda = parse_items_v2(os.path.join(DIR_CDA, "item_kinds1.txt"))
    items_dd = parse_items_v2(os.path.join(DIR_DD, "item_kinds1.txt"))
    items_rp = parse_items_v2(os.path.join(DIR_RP, "item_kinds1.txt"))

    troops_1010 = parse_troops_v1(os.path.join(DIR_1010, "troops.txt"))
    troops_cda = parse_troops_v1(os.path.join(DIR_CDA, "troops.txt"))
    troops_dd = parse_troops_v1(os.path.join(DIR_DD, "troops.txt"))
    troops_rp = parse_troops_v1(os.path.join(DIR_RP, "troops.txt"))

    patch_factions()
    expand_10_kingdoms.patch_factions_10(DST_MS)
    _gen_fac = (
        "import sys; sys.path.insert(0, '.'); "
        "from process_common import convert_to_identifier; "
        "from module_factions import factions; "
        "f = open('ID_factions.py', 'w'); "
        "[f.write('fac_%s = %d\\n' % (convert_to_identifier(factions[i][0]), i)) for i in range(len(factions))]; "
        "f.close()"
    )
    _res_fac = subprocess.run([sys.executable, "-c", _gen_fac], cwd=DST_MS, capture_output=True, text=True)
    if _res_fac.returncode != 0:
        raise SystemExit(f"Failed to pre-generate ID_factions.py:\n{_res_fac.stdout}\n{_res_fac.stderr}")

    idx_maps, item_counts, meshes_by_mod, fallback_logs = build_items_extension(
        items_1010, items_cda, items_dd, items_rp, native_1174_items
    )
    build_troops_extension(troops_1010, troops_cda, troops_dd, troops_rp, idx_maps)
    patch_party_templates_and_spawners()
    patch_particle_systems()
    patch_skins()
    patch_scenes()
    cda_props = build_scene_props_extension()
    expand_10_kingdoms.apply_10_kingdoms(DST_MS, troops_1010, troops_rp, idx_maps["rp"])
    compile_and_verify(item_counts, meshes_by_mod, fallback_logs, cda_props)


if __name__ == "__main__":
    main()
