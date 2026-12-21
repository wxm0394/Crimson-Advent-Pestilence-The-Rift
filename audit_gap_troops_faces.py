#!/usr/bin/env python3
"""
Read-only deep audit answering 4 user playtest feedback questions.
Writes gap_troops_faces_audit.json without modifying Merged_Mod_1174/,
build scripts, or any original source directory.
"""

import hashlib
import json
import os
import re
from collections import defaultdict

import assemble_merged_1174_assets as asm
import rebuild_merged_1174 as reb

DIR_NATIVE_1010 = asm.DIR_NATIVE_1010
DIR_NATIVE_1174 = asm.DIR_NATIVE_1174
DIR_CDA = asm.DIR_CDA
DIR_DD = asm.DIR_DD
DIR_RP = asm.DIR_RP
DIR_MERGED = asm.TARGET_DIR
GAME_TEXTURES_DIR = asm.GAME_TEXTURES_DIR


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_items_v3(filepath: str) -> list:
    lines = reb.read_lines(filepath)
    assert lines[0].strip().startswith("itemsfile version 3"), f"Unexpected header: {lines[0]}"
    expected = int(lines[1].strip())
    items = []
    for line in lines[2:]:
        s = line.strip()
        if s.startswith("itm_"):
            parts = s.split()
            items.append({
                "index": len(items),
                "id": parts[0],
                "name": parts[1].replace("_", " "),
            })
    assert len(items) == expected, f"{filepath}: parsed {len(items)} != {expected}"
    return items


def parse_troops_v2(filepath: str) -> list:
    lines = reb.read_lines(filepath)
    assert lines[0].strip().startswith("troopsfile version 2"), f"Unexpected header: {lines[0]}"
    expected = int(lines[1].strip())
    troops = []
    i = 2
    n = len(lines)
    while i < n:
        s = lines[i].strip()
        if not s or not s.startswith("trp_"):
            i += 1
            continue
        hdr = s.split()
        # v2: id name plural image flags scene reserved faction upg1 upg2
        trp_id = hdr[0]
        name = hdr[1]
        plural = hdr[2]
        flags = int(hdr[4])
        scene = int(hdr[5])
        reserved = int(hdr[6])
        faction = int(hdr[7])
        upg1 = int(hdr[8])
        upg2 = int(hdr[9])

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
            "skin_id": flags & 0xF,
            "scene": scene,
            "reserved": reserved,
            "faction": faction,
            "upg1": upg1,
            "upg2": upg2,
            "inv": inv_items,
            "attrib": attr_tokens,
            "wp": wp_tokens,
            "skills": skl_tokens,
            "faces": face_tokens,
        })
        i += 6
    assert len(troops) == expected, f"{filepath}: parsed {len(troops)} != {expected}"
    return troops


def scan_matching_textures(tex_dir: str, patterns: tuple) -> dict:
    out = {}
    if not os.path.isdir(tex_dir):
        return out
    for fn in sorted(os.listdir(tex_dir)):
        fl = fn.lower()
        if not fl.endswith(".dds"):
            continue
        if any(p in fl for p in patterns):
            fp = os.path.join(tex_dir, fn)
            out[fl] = {
                "filename": fn,
                "size": os.path.getsize(fp),
                "sha256": sha256_file(fp),
            }
    return out


def audit_part1(merged_troops, merged_items, rp_troops, rp_items):
    # 1A. K6 Sarranid troop tree in Merged_Mod_1174 vs RP swadian_*
    trp_by_idx = {t["index"]: t["id"] for t in merged_troops}
    itm_by_idx = {it["index"]: f"{it['id']} ({it['name']})" for it in merged_items}
    rp_itm_by_idx = {it["index"]: f"{it['id']} ({it['name'].replace('_', ' ')})" for it in rp_items}

    k6_sarranid_ids = [
        "trp_sarranid_recruit",
        "trp_sarranid_footman",
        "trp_sarranid_veteran_footman",
        "trp_sarranid_infantry",
        "trp_sarranid_guard",
        "trp_sarranid_skirmisher",
        "trp_sarranid_archer",
        "trp_sarranid_master_archer",
        "trp_sarranid_horseman",
        "trp_sarranid_mamluke",
        "trp_sarranid_messenger",
        "trp_sarranid_deserter",
        "trp_sarranid_prison_guard",
        "trp_sarranid_castle_guard",
        "trp_kingdom_6_lord",
    ]
    merged_by_id = {t["id"]: t for t in merged_troops}

    k6_merged_report = []
    for tid in k6_sarranid_ids:
        t = merged_by_id.get(tid)
        if not t:
            k6_merged_report.append({"id": tid, "missing": True})
            continue
        k6_merged_report.append({
            "id": t["id"],
            "name": t["name"].replace("_", " "),
            "flags": t["flags"],
            "flags_hex": hex(t["flags"]),
            "skin_id": t["skin_id"],
            "upg1": trp_by_idx.get(t["upg1"], str(t["upg1"])) if t["upg1"] else None,
            "upg2": trp_by_idx.get(t["upg2"], str(t["upg2"])) if t["upg2"] else None,
            "first_6_items": [itm_by_idx.get(x, str(x)) for x in t["inv"][:6]],
            "rp_items": [itm_by_idx.get(x, str(x)) for x in t["inv"] if itm_by_idx.get(x, "").startswith("itm_rp_")],
            "total_items": len(t["inv"]),
        })

    # Also check all other sarranid_* / kingdom_6_* / knight_6_* troops in Merged_Mod_1174
    other_k6_troops = []
    for t in merged_troops:
        if (
            t["id"].startswith("trp_sarranid_")
            or t["id"].startswith("trp_knight_6_")
            or t["id"].startswith("trp_kingdom_6_")
        ) and t["id"] not in k6_sarranid_ids:
            other_k6_troops.append({
                "id": t["id"],
                "name": t["name"].replace("_", " "),
                "skin_id": t["skin_id"],
                "first_4_items": [itm_by_idx.get(x, str(x)) for x in t["inv"][:4]],
            })

    rp_swadian_report = []
    for t in rp_troops:
        if t["id"].startswith("trp_swadian_") or t["id"] == "trp_kingdom_1_lord":
            rp_swadian_report.append({
                "id": t["id"],
                "name": t["name"].replace("_", " "),
                "skin_id": t["flags"] & 0xF,
                "first_6_items": [rp_itm_by_idx.get(x, str(x)) for x in t["inv"][:6]],
            })

    # 1B. Face textures across CDA, DD, RP, Native, Merged
    face_pats = ("manface", "womanface", "face", "head", "undead")
    cda_faces = scan_matching_textures(os.path.join(DIR_CDA, "Textures"), face_pats)
    dd_faces = scan_matching_textures(os.path.join(DIR_DD, "Textures"), face_pats)
    rp_faces = scan_matching_textures(os.path.join(DIR_RP, "Textures"), face_pats)
    native_faces = scan_matching_textures(GAME_TEXTURES_DIR, face_pats)
    merged_faces = scan_matching_textures(os.path.join(DIR_MERGED, "Textures"), face_pats)

    # Specifically compare true face textures (manface_*, womanface_*, undeadface_*)
    all_skin_face_keys = sorted(
        k for k in (set(cda_faces) | set(dd_faces) | set(rp_faces))
        if k.startswith(("manface_", "womanface_", "undeadface_"))
    )
    face_comparison = []
    cda_dd_diff = []
    cda_rp_diff = []
    dd_unique_vs_cda = []
    rp_unique_vs_cda = []
    for k in all_skin_face_keys:
        c = cda_faces.get(k)
        d = dd_faces.get(k)
        r = rp_faces.get(k)
        n = native_faces.get(k)
        rec = {
            "filename": k,
            "cda_sha": c["sha256"][:16] if c else None,
            "dd_sha": d["sha256"][:16] if d else None,
            "rp_sha": r["sha256"][:16] if r else None,
            "native_sha": n["sha256"][:16] if n else None,
            "dd_eq_cda": (c is not None and d is not None and c["sha256"] == d["sha256"]),
            "rp_eq_cda": (c is not None and r is not None and c["sha256"] == r["sha256"]),
            "rp_eq_dd": (d is not None and r is not None and d["sha256"] == r["sha256"]),
            "rp_eq_native": (n is not None and r is not None and n["sha256"] == r["sha256"]),
        }
        face_comparison.append(rec)
        if d is not None and (c is None or c["sha256"] != d["sha256"]):
            cda_dd_diff.append(rec)
            dd_unique_vs_cda.append(k)
        if r is not None and (c is None or c["sha256"] != r["sha256"]):
            cda_rp_diff.append(rec)
            rp_unique_vs_cda.append(k)

    # Also check rp_manface_*.dds in Merged_Mod_1174/Textures vs CDA/DD/Native
    rp_alien_bound_check = []
    for k in sorted(merged_faces):
        if k.startswith("rp_manface_"):
            orig_k = k[3:]  # strip "rp_"
            m = merged_faces[k]
            c = cda_faces.get(orig_k)
            d = dd_faces.get(orig_k)
            r = rp_faces.get(orig_k)
            n = native_faces.get(orig_k)
            rp_alien_bound_check.append({
                "merged_rp_file": k,
                "orig_file": orig_k,
                "merged_rp_sha": m["sha256"][:16],
                "rp_src_sha": r["sha256"][:16] if r else None,
                "cda_sha": c["sha256"][:16] if c else None,
                "dd_sha": d["sha256"][:16] if d else None,
                "native_sha": n["sha256"][:16] if n else None,
                "matches_rp_src": (r is not None and m["sha256"] == r["sha256"]),
                "identical_to_cda": (c is not None and m["sha256"] == c["sha256"]),
                "identical_to_dd": (d is not None and m["sha256"] == d["sha256"]),
                "identical_to_native": (n is not None and m["sha256"] == n["sha256"]),
            })

    # Scan all BRFs in CDA, DD, RP for any 3D head/face meshes
    brf_head_meshes = {}
    for mod_tag, mod_dir in (("cda", DIR_CDA), ("dd", DIR_DD), ("rp", DIR_RP)):
        res_dir = os.path.join(mod_dir, "Resource")
        hits = []
        if os.path.isdir(res_dir):
            for fn in sorted(os.listdir(res_dir)):
                if not fn.lower().endswith(".brf"):
                    continue
                fp = os.path.join(res_dir, fn)
                try:
                    with open(fp, "rb") as f:
                        p = asm.parse_brf(f.read(), fp)
                except Exception as e:
                    hits.append({"brf": fn, "parse_error": str(e)})
                    continue
                for sec in p["sections"]:
                    if sec["tag"] == "mesh" and sec["entries"]:
                        for e in sec["entries"]:
                            nl = e["name"].lower()
                            if any(w in nl for w in ("head", "face", "skull", "undead", "alien")):
                                hits.append({"brf": fn, "mesh": e["name"], "mat": e["mat"]})
        brf_head_meshes[mod_tag] = hits

    # 1C. Skybox textures & Merged_Mod_1174/Data/skyboxes.txt
    sky_pats = ("skybox",)
    cda_sky = scan_matching_textures(os.path.join(DIR_CDA, "Textures"), sky_pats)
    dd_sky = scan_matching_textures(os.path.join(DIR_DD, "Textures"), sky_pats)
    rp_sky = scan_matching_textures(os.path.join(DIR_RP, "Textures"), sky_pats)
    nat_sky = scan_matching_textures(GAME_TEXTURES_DIR, sky_pats)
    mrg_sky = scan_matching_textures(os.path.join(DIR_MERGED, "Textures"), sky_pats)

    sky_compare = []
    for k in sorted(set(cda_sky) | set(dd_sky) | set(rp_sky)):
        c, d, r, n = cda_sky.get(k), dd_sky.get(k), rp_sky.get(k), nat_sky.get(k)
        sky_compare.append({
            "filename": k,
            "cda": {"size": c["size"], "sha": c["sha256"][:16]} if c else None,
            "dd": {"size": d["size"], "sha": d["sha256"][:16]} if d else None,
            "rp": {"size": r["size"], "sha": r["sha256"][:16]} if r else None,
            "native": {"size": n["size"], "sha": n["sha256"][:16]} if n else None,
            "rp_eq_cda": (c is not None and r is not None and c["sha256"] == r["sha256"]),
            "rp_eq_dd": (d is not None and r is not None and d["sha256"] == r["sha256"]),
            "cda_eq_dd": (c is not None and d is not None and c["sha256"] == d["sha256"]),
        })

    skyboxes_txt_path = os.path.join(DIR_MERGED, "Data", "skyboxes.txt")
    with open(skyboxes_txt_path, "r", encoding="utf-8", errors="replace") as f:
        skyboxes_txt_lines = f.read().splitlines()

    # Decode skybox flags in Warband:
    # sf_day=0, sf_dawn=1, sf_night=2 (bits 0..1)
    # sf_clouds_0=0, sf_clouds_1=0x10 (16), sf_clouds_2=0x20 (32), sf_clouds_3=0x30 (48)
    # sf_no_shadows=0x10000000 (268435456), sf_HDR=0x20000000 (536870912)
    sky_flag_breakdown = []
    scnt = int(skyboxes_txt_lines[0].strip())
    for i in range(scnt):
        l1 = skyboxes_txt_lines[1 + 2 * i].split()
        flags = int(l1[1])
        tod_bits = flags & 0x3
        tod = {0: "day", 1: "dawn/sunset", 2: "night", 3: "3"}.get(tod_bits, str(tod_bits))
        clouds = (flags >> 4) & 0xF
        is_hdr = bool(flags & 0x20000000)
        no_shadows = bool(flags & 0x10000000)
        sky_flag_breakdown.append({
            "index": i,
            "mesh": l1[0],
            "flags": flags,
            "flags_hex": hex(flags),
            "time_of_day": tod,
            "cloud_level": clouds,
            "is_hdr": is_hdr,
            "no_shadows": no_shadows,
            "pfx": l1[5],
        })

    return {
        "k6_sarranid_merged_troops": k6_merged_report,
        "other_k6_sarranid_troops_count": len(other_k6_troops),
        "other_k6_sarranid_troops_sample": other_k6_troops[:25],
        "rp_swadian_source_troops": rp_swadian_report,
        "all_face_head_textures_inventory": {
            "cda": sorted(cda_faces.keys()),
            "dd": sorted(dd_faces.keys()),
            "rp": sorted(rp_faces.keys()),
            "merged_rp_manface": sorted(k for k in merged_faces if k.startswith("rp_manface_")),
        },
        "skin_face_textures_sha256_comparison": face_comparison,
        "dd_faces_differing_from_cda": cda_dd_diff,
        "rp_faces_differing_from_cda": cda_rp_diff,
        "rp_alien_skin2_bound_faces_check": rp_alien_bound_check,
        "brf_3d_head_face_meshes": brf_head_meshes,
        "skybox_textures_sha256_comparison": sky_compare,
        "merged_rp_skybox_textures": {
            k: mrg_sky[k] for k in sorted(mrg_sky) if k.startswith("rp_skybox")
        },
        "skyboxes_txt_full": skyboxes_txt_lines,
        "skyboxes_flag_breakdown": sky_flag_breakdown,
    }


def audit_part2(troops_1010, troops_cda, troops_dd, troops_rp, items_1010, items_cda, items_dd, items_rp, merged_troops):
    base_by_id = {t["raw_id"]: t for t in troops_1010}
    merged_ids = {t["raw_id"] for t in merged_troops}

    def troop_changed(t, b, itm_mod, itm_base):
        if b is None:
            return ["added_new_troop"]
        diffs = []
        if t["name"] != b["name"] or t["plural"] != b["plural"]:
            diffs.append("name")
        if t["flags"] != b["flags"]:
            diffs.append("flags")
        if t["attrib"] != b["attrib"]:
            diffs.append("attrib")
        if t["skills"] != b["skills"]:
            diffs.append("skills")
        # Ignore random compile-time wp() jitter; compare inventory by item IDs and whether item itself was modded
        mod_inv_ids = [itm_mod[x]["id"] if x < len(itm_mod) else str(x) for x in t["inv"]]
        base_inv_ids = [itm_base[x]["id"] if x < len(itm_base) else str(x) for x in b["inv"]]
        if mod_inv_ids != base_inv_ids:
            diffs.append("inv")
        elif t["inv"] != b["inv"]:
            diffs.append("inv_idx")
        return diffs

    # Determine which troops from each mod were imported by rebuild_merged_1174.py
    cda_target_prefixes = ("swadian_", "vaegir_", "khergit_", "nord_", "rhodok_")
    cda_skip_suffixes = ("_multiplayer", "_multiplayer_ai", "_merchant", "_lady")
    cda_explicit = {
        "kingdom_1_lord", "kingdom_2_lord", "kingdom_3_lord", "kingdom_4_lord", "kingdom_5_lord",
        "looter", "mountain_bandit", "forest_bandit", "sea_raider", "steppe_bandit",
        "mercenary_swordsman", "mercenary_crossbowman", "mercenary_horseman", "mercenary_cavalry",
        "bandit", "brigand", "spy_walker_2",
    }
    dd_imported_raw = {
        "caravan_guard", "mercenary_crossbowman", "swadian_knight",
        "npc12", "tutorial_swordsman", "bonus_chest_1", "bonus_chest_2", "bonus_chest_3",
    }
    rp_k6_src = {
        "swadian_recruit", "swadian_militia", "swadian_footman", "swadian_infantry", "swadian_sergeant",
        "swadian_skirmisher", "swadian_crossbowman", "swadian_sharpshooter", "swadian_man_at_arms",
        "swadian_knight", "swadian_messenger", "swadian_deserter", "swadian_prison_guard", "swadian_castle_guard",
        "kingdom_1_lord",
    } | {f"knight_1_{i}" for i in range(1, 21)}
    rp_extra_imported = {
        "gambler_hire", "merc_bandit", "merc_villain", "mercenary_cavalry", "mercenary_scorpion",
        "hired_blade", "caravan_guard", "mercenary_swordsman", "mercenary_crossbowman",
        "kingdom_2_lord", "kingdom_3_lord", "kingdom_4_lord", "kingdom_5_lord",
        "mountain_bandit", "forest_bandit", "steppe_bandit", "khergit_lancer", "brigand",
    }
    rp_skip_sub = ("_multiplayer", "_merchant", "_lady", "messenger", "deserter", "prison_guard", "castle_guard")

    def is_imported(mod_tag, rid):
        if mod_tag == "cda":
            if any(rid.endswith(s) for s in cda_skip_suffixes):
                return False
            return (rid in cda_explicit) or rid.startswith(cda_target_prefixes)
        if mod_tag == "dd":
            return rid in dd_imported_raw
        if mod_tag == "rp":
            if rid in rp_k6_src or rid in rp_extra_imported:
                return True
            if rid.startswith(("vaegir_", "khergit_", "nord_", "rhodok_")) and not any(s in rid for s in rp_skip_sub):
                return True
            return False
        return False

    noncombat_patterns = (
        "knight_", "kingdom_", "_lady", "lady_", "npc", "merchant", "tavernkeeper",
        "mayor", "village_elder", "arena_master", "ransom_broker", "tavern_traveler",
        "tavern_bookseller", "tavern_minstrel", "town_walker", "village_walker",
        "spy_walker", "tournament_", "tutorial_", "quick_battle", "bonus_chest",
        "temp_troop", "player", "multiplayer", "messenger", "prison_guard", "castle_guard",
        "pretender", "kingdom_hero", "kidnapped_girl", "belligerent_drunk", "hired_assassin",
        "nervous_man", "ramun_", "trainer", "constable_", "steward_",
    )

    def classify_noncombat(rid):
        return any(p in rid for p in noncombat_patterns)

    results = {}
    for mod_tag, mod_troops, mod_items in (
        ("cda", troops_cda, items_cda),
        ("dd", troops_dd, items_dd),
        ("rp", troops_rp, items_rp),
    ):
        itm_map = {it["index"]: it["name"].replace("_", " ") for it in mod_items}
        changed_all = []
        imported = []
        omitted_noncombat = []
        omitted_combat = []
        for t in mod_troops:
            rid = t["raw_id"]
            b = base_by_id.get(rid)
            diffs = troop_changed(t, b, mod_items, items_1010)
            if not diffs:
                continue
            rec = {
                "raw_id": rid,
                "mod_name": t["name"].replace("_", " "),
                "base_name": b["name"].replace("_", " ") if b else None,
                "diffs": diffs,
                "first_5_items": [itm_map.get(x, str(x)) for x in t["inv"][:5]],
            }
            changed_all.append(rec)
            if is_imported(mod_tag, rid):
                imported.append(rec)
            elif classify_noncombat(rid):
                omitted_noncombat.append(rec)
            else:
                omitted_combat.append(rec)
        results[mod_tag] = {
            "total_changed_vs_1010": len(changed_all),
            "imported_count": len(imported),
            "omitted_noncombat_count": len(omitted_noncombat),
            "omitted_combat_count": len(omitted_combat),
            "omitted_combat_troops": omitted_combat,
            "omitted_noncombat_sample": omitted_noncombat[:30],
        }
    return results


def audit_part3():
    # Scene props diff vs native_1010
    base_spr = {}
    for line in reb.read_lines(os.path.join(DIR_NATIVE_1010, "scene_props.txt"))[2:]:
        s = line.strip()
        if s.startswith("spr_"):
            p = s.split()
            base_spr[p[0]] = s

    # SceneObj diff vs native_1010
    n1010_sco = {}
    n1010_sco_dir = os.path.join(DIR_NATIVE_1010, "SceneObj")
    for fn in os.listdir(n1010_sco_dir):
        if fn.lower().endswith(".sco"):
            fp = os.path.join(n1010_sco_dir, fn)
            n1010_sco[fn.lower()] = (os.path.getsize(fp), sha256_file(fp))

    out = {}
    for mod_tag, mod_dir in (("cda", DIR_CDA), ("dd", DIR_DD), ("rp", DIR_RP)):
        # Building BRFs
        res_dir = os.path.join(mod_dir, "Resource")
        brfs = sorted(fn for fn in os.listdir(res_dir) if fn.lower().endswith(".brf")) if os.path.isdir(res_dir) else []
        building_brfs = [
            fn for fn in brfs
            if any(w in fn.lower() for w in ("house", "town", "village", "castle", "wall", "gate", "church", "interior", "building", "arena", "dungeon", "prison", "keep"))
        ]
        # scene_props
        spr_path = os.path.join(mod_dir, "scene_props.txt")
        added_spr = []
        mod_spr = []
        if os.path.isfile(spr_path):
            for line in reb.read_lines(spr_path)[2:]:
                s = line.strip()
                if s.startswith("spr_"):
                    sid = s.split()[0]
                    if sid not in base_spr:
                        added_spr.append(sid)
                    elif base_spr[sid] != s:
                        mod_spr.append(sid)
        # SceneObj
        sco_dir = os.path.join(mod_dir, "SceneObj")
        added_sco = []
        mod_sco = []
        if os.path.isdir(sco_dir):
            for fn in sorted(os.listdir(sco_dir)):
                if not fn.lower().endswith(".sco"):
                    continue
                fp = os.path.join(sco_dir, fn)
                ref = n1010_sco.get(fn.lower())
                if ref is None:
                    added_sco.append(fn)
                elif os.path.getsize(fp) != ref[0] or sha256_file(fp) != ref[1]:
                    mod_sco.append(fn)
        out[mod_tag] = {
            "all_brfs_count": len(brfs),
            "building_brfs_count": len(building_brfs),
            "building_brfs": building_brfs,
            "scene_props_added_count": len(added_spr),
            "scene_props_modified_count": len(mod_spr),
            "scene_props_added_sample": added_spr[:15],
            "scene_props_modified_sample": mod_spr[:15],
            "sco_added_count": len(added_sco),
            "sco_modified_count": len(mod_sco),
            "sco_modified_files": mod_sco,
        }
    return out


def main():
    items_1010 = reb.parse_items_v2(os.path.join(DIR_NATIVE_1010, "item_kinds1.txt"))
    items_cda = reb.parse_items_v2(os.path.join(DIR_CDA, "item_kinds1.txt"))
    items_dd = reb.parse_items_v2(os.path.join(DIR_DD, "item_kinds1.txt"))
    items_rp = reb.parse_items_v2(os.path.join(DIR_RP, "item_kinds1.txt"))
    merged_items = parse_items_v3(os.path.join(DIR_MERGED, "item_kinds1.txt"))

    troops_1010 = reb.parse_troops_v1(os.path.join(DIR_NATIVE_1010, "troops.txt"))
    troops_cda = reb.parse_troops_v1(os.path.join(DIR_CDA, "troops.txt"))
    troops_dd = reb.parse_troops_v1(os.path.join(DIR_DD, "troops.txt"))
    troops_rp = reb.parse_troops_v1(os.path.join(DIR_RP, "troops.txt"))
    merged_troops = parse_troops_v2(os.path.join(DIR_MERGED, "troops.txt"))

    p1 = audit_part1(merged_troops, merged_items, troops_rp, items_rp)
    p2 = audit_part2(troops_1010, troops_cda, troops_dd, troops_rp, items_1010, items_cda, items_dd, items_rp, merged_troops)
    p3 = audit_part3()

    # Part 4 feasibility summary
    dd_diff = p1["dd_faces_differing_from_cda"]
    rp_diff = p1["rp_faces_differing_from_cda"]
    dd_man_diff = [x["filename"] for x in dd_diff if x["filename"].startswith("manface_")]
    dd_woman_diff = [x["filename"] for x in dd_diff if x["filename"].startswith("womanface_")]
    rp_man_diff = [x["filename"] for x in rp_diff if x["filename"].startswith("manface_")]
    rp_woman_diff = [x["filename"] for x in rp_diff if x["filename"].startswith("womanface_")]

    p4 = {
        "dd_faces_differing_from_cda_count": len(dd_diff),
        "dd_manface_differing_from_cda": dd_man_diff,
        "dd_womanface_differing_from_cda": dd_woman_diff,
        "rp_faces_differing_from_cda_count": len(rp_diff),
        "rp_manface_differing_from_cda": rp_man_diff,
        "rp_womanface_differing_from_cda": rp_woman_diff,
        "brf_3d_head_meshes_counts": {k: len(v) for k, v in p1["brf_3d_head_face_meshes"].items()},
        "feasibility_note": (
            f"DD differs from CDA on {len(dd_diff)} face texture(s) ({dd_man_diff + dd_woman_diff}). "
            f"RP differs from CDA on {len(rp_diff)} face texture(s): {len(rp_man_diff)} manface + {len(rp_woman_diff)} womanface. "
            f"Expanding module_skins.py face_textures could add {len(dd_man_diff)} DD + {len(rp_man_diff)} RP unique male faces "
            f"and {len(dd_woman_diff)} DD + {len(rp_woman_diff)} RP unique female faces."
        ),
    }

    report = {
        "part1_rp_troops_faces_skyboxes": p1,
        "part2_troops_omission_audit": p2,
        "part3_scenes_buildings_props_audit": p3,
        "part4_face_expansion_feasibility": p4,
    }
    with open("gap_troops_faces_audit.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print("=== SUMMARY ===")
    print("K6 Merged Sarranid troops (sample):", [(x["id"], x["name"], f"skin={x['skin_id']}") for x in p1["k6_sarranid_merged_troops"][:6]])
    print("DD faces differing from CDA:", [x["filename"] for x in dd_diff])
    print("RP faces differing from CDA:", [x["filename"] for x in rp_diff])
    print("RP alien skin2 bound faces identical_to_cda:", sum(1 for x in p1["rp_alien_skin2_bound_faces_check"] if x["identical_to_cda"]), "/", len(p1["rp_alien_skin2_bound_faces_check"]))
    print("Skybox RP vs CDA identical:", [(x["filename"], "rp==cda:", x["rp_eq_cda"], "cda==dd:", x["cda_eq_dd"]) for x in p1["skybox_textures_sha256_comparison"]])
    print("Part 2 summary:", {
        k: {
            "total_changed": v["total_changed_vs_1010"],
            "imported": v["imported_count"],
            "omitted_noncombat": v["omitted_noncombat_count"],
            "omitted_combat": v["omitted_combat_count"],
            "omitted_combat_names": [(x["raw_id"], x["mod_name"]) for x in v["omitted_combat_troops"][:25]],
        }
        for k, v in p2.items()
    })
    print("Skybox HDR breakdown:", {
        "native_hdr_count": sum(1 for x in p1["skyboxes_flag_breakdown"] if not x["mesh"].startswith("rp_") and x["is_hdr"]),
        "native_nonhdr_count": sum(1 for x in p1["skyboxes_flag_breakdown"] if not x["mesh"].startswith("rp_") and not x["is_hdr"]),
        "rp_hdr_count": sum(1 for x in p1["skyboxes_flag_breakdown"] if x["mesh"].startswith("rp_") and x["is_hdr"]),
        "rp_nonhdr_count": sum(1 for x in p1["skyboxes_flag_breakdown"] if x["mesh"].startswith("rp_") and not x["is_hdr"]),
    })
    print("K6 rp_items counts:", [(x["id"], x["name"], len(x["rp_items"]), x["rp_items"][:3]) for x in p1["k6_sarranid_merged_troops"][:10]])
    print("Part 3 scenes/buildings/props:", {k: {kk: vv for kk, vv in v.items() if kk.endswith("_count")} for k, v in p3.items()})
    print("Part 4:", p4["feasibility_note"])


if __name__ == "__main__":
    main()
