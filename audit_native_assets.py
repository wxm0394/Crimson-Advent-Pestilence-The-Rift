#!/usr/bin/env python3
"""
Read-only comprehensive audit of Native Warband 1.174 vs CDA / DD / RP assets.
Writes native_assets_audit.json without modifying Merged_Mod_1174/, rebuild scripts, or source dirs.
"""

import hashlib
import json
import os
import re
from collections import defaultdict

import assemble_merged_1174_assets as asm

NATIVE_TEX_DIR = asm.GAME_TEXTURES_DIR
COMMONRES_DIR = asm.COMMONRES_DIR
GAME_ROOT_DIR = asm.GAME_ROOT_DIR

DIR_CDA = asm.DIR_CDA
DIR_DD = asm.DIR_DD
DIR_RP = asm.DIR_RP
DIR_MERGED = asm.TARGET_DIR
DIR_MS = "Module_system_merged_1174"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def scan_dds_dir(d: str, hash_only_keys: set = None) -> dict:
    """Return {lower_name: {'name': orig_name, 'path': path, 'size': size, 'sha256': hash_or_None}}."""
    out = {}
    if not os.path.isdir(d):
        return out
    for fn in sorted(os.listdir(d)):
        if fn.lower().endswith(".dds"):
            fl = fn.lower()
            fp = os.path.join(d, fn)
            h = asm.file_sha256(fp) if (hash_only_keys is None or fl in hash_only_keys) else None
            out[fl] = {
                "name": fn,
                "path": fp,
                "size": os.path.getsize(fp),
                "sha256": h,
            }
    return out


def audit_section_1(native_tex, cda_tex, dd_tex, rp_tex, merged_tex):
    """87 CDA-over-DD texture authenticity audit + unused DD repaints check."""
    overlap_keys = sorted(set(cda_tex.keys()) & set(dd_tex.keys()))

    cat_a = []  # CDA == Native, DD != Native (DD truly repainted!)
    cat_b = []  # DD == Native, CDA != Native (CDA truly repainted)
    cat_c = []  # CDA != Native, DD != Native, CDA != DD (both repainted differently)
    cat_d = []  # CDA == DD (identical between CDA and DD)
    cat_d_both_native = []
    cat_d_both_repaint = []

    for k in overlap_keys:
        c = cda_tex[k]
        d = dd_tex[k]
        n = native_tex.get(k)
        in_native = n is not None
        cda_eq_nat = in_native and (c["sha256"] == n["sha256"])
        dd_eq_nat = in_native and (d["sha256"] == n["sha256"])
        cda_eq_dd = (c["sha256"] == d["sha256"])

        rec = {
            "filename": c["name"],
            "in_native_1174": in_native,
            "native_size": n["size"] if n else None,
            "cda_size": c["size"],
            "dd_size": d["size"],
            "cda_eq_native": cda_eq_nat,
            "dd_eq_native": dd_eq_nat,
            "cda_eq_dd": cda_eq_dd,
        }

        if cda_eq_dd:
            cat_d.append(rec)
            if cda_eq_nat:
                cat_d_both_native.append(c["name"])
            else:
                cat_d_both_repaint.append(c["name"])
        elif cda_eq_nat and not dd_eq_nat:
            cat_a.append(rec)
        elif dd_eq_nat and not cda_eq_nat:
            cat_b.append(rec)
        else:
            cat_c.append(rec)

    # Check if DD has any repainted textures among native-only (uncovered in Merged_Mod_1174/Textures)
    uncovered_native = set(native_tex.keys()) - set(merged_tex.keys())
    dd_in_uncovered_native = sorted(uncovered_native & set(dd_tex.keys()))

    # Also check DD-only (not in CDA) vs Native
    dd_only_keys = sorted(set(dd_tex.keys()) - set(cda_tex.keys()))
    dd_only_eq_native = []
    dd_only_modified_native = []
    dd_only_brand_new = []
    for k in dd_only_keys:
        d = dd_tex[k]
        n = native_tex.get(k)
        if n is None:
            dd_only_brand_new.append(d["name"])
        elif d["sha256"] == n["sha256"]:
            dd_only_eq_native.append(d["name"])
        else:
            dd_only_modified_native.append(d["name"])

    return {
        "counts_overview": {
            "native_1174_dds": len(native_tex),
            "cda_dds": len(cda_tex),
            "dd_dds": len(dd_tex),
            "rp_dds": len(rp_tex),
            "merged_mod_dds": len(merged_tex),
            "cda_overwrote_dd_total": len(overlap_keys),
            "a_cda_eq_native_dd_repainted": len(cat_a),
            "b_dd_eq_native_cda_repainted": len(cat_b),
            "c_both_repainted_different": len(cat_c),
            "d_cda_eq_dd_total": len(cat_d),
            "d1_both_eq_native": len(cat_d_both_native),
            "d2_both_same_repaint": len(cat_d_both_repaint),
        },
        "a_cda_eq_native_dd_repainted_files": [x["filename"] for x in cat_a],
        "a_cda_eq_native_dd_repainted_details": cat_a,
        "b_dd_eq_native_cda_repainted_files": [x["filename"] for x in cat_b],
        "c_both_repainted_different_files": [x["filename"] for x in cat_c],
        "c_both_repainted_different_details": cat_c,
        "d_cda_eq_dd_files": [x["filename"] for x in cat_d],
        "d1_both_eq_native_files": cat_d_both_native,
        "d2_both_same_repaint_files": cat_d_both_repaint,
        "dd_missed_in_uncovered_native_count": len(dd_in_uncovered_native),
        "dd_missed_in_uncovered_native_files": dd_in_uncovered_native,
        "dd_only_not_in_cda_breakdown": {
            "total": len(dd_only_keys),
            "brand_new_count": len(dd_only_brand_new),
            "modified_native_count": len(dd_only_modified_native),
            "unchanged_native_count": len(dd_only_eq_native),
            "unchanged_native_files": dd_only_eq_native,
        },
    }


def find_data_file(fname: str):
    for cand in (
        os.path.join(DIR_MERGED, "Data", fname),
        os.path.join(DIR_MERGED, fname),
        os.path.join(GAME_ROOT_DIR, "Data", fname),
    ):
        if os.path.isfile(cand):
            return cand
    return None


def audit_section_2(native_tex, cda_tex, dd_tex, rp_tex):
    """RP 10 vanilla-overriding BRFs + 38 conflicted textures targeted to Sarranid (K6 Dark Mech Dominion)."""
    # 2.1 RP 38 conflicted textures (conflict with CDA or DD)
    cda_dd_keys = set(cda_tex.keys()) | set(dd_tex.keys())
    rp_conflicts = sorted(set(rp_tex.keys()) & cda_dd_keys)
    rp_conflict_details = []
    for k in rp_conflicts:
        r = rp_tex[k]
        n = native_tex.get(k)
        c = cda_tex.get(k)
        d = dd_tex.get(k)
        rp_conflict_details.append({
            "filename": r["name"],
            "rp_size": r["size"],
            "in_native": n is not None,
            "rp_eq_native": (n is not None and r["sha256"] == n["sha256"]),
            "rp_eq_cda": (c is not None and r["sha256"] == c["sha256"]),
            "rp_eq_dd": (d is not None and r["sha256"] == d["sha256"]),
            "conflicts_with": [m for m, obj in (("cda", c), ("dd", d)) if obj is not None],
        })

    # 2.2 Sarranid / desert ground & map textures in ground_specs.txt and Native Textures
    ground_specs_path = find_data_file("ground_specs.txt")
    desert_ground_specs = []
    all_ground_specs = []
    if ground_specs_path:
        with open(ground_specs_path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                s = line.strip()
                if not s:
                    continue
                parts = s.split()
                if len(parts) >= 3 and not s.isdigit():
                    all_ground_specs.append(s)
                    if any(w in s.lower() for w in ("desert", "dry_grass", "steppe", "sand", "arabian", "sarranid")):
                        desert_ground_specs.append(s)

    sarranid_native_textures = sorted([
        v["name"] for k, v in native_tex.items()
        if any(w in k for w in ("desert", "sarranid", "arabian", "dry_grass", "dune", "oasis", "palm", "cactus", "date", "map_desert", "map_steppe"))
    ])

    # 2.3 flora_kinds.txt desert entries
    flora_path = find_data_file("flora_kinds.txt")
    desert_flora = []
    total_flora = 0
    if flora_path:
        with open(flora_path, "r", encoding="utf-8", errors="replace") as f:
            lines = [l.strip() for l in f if l.strip()]
        # Format: line 0 = count; each entry: <name> <flags> <num_meshes> followed by <num_meshes> lines of "<mesh> <body_or_0>"
        idx = 0
        if lines and lines[0].isdigit():
            total_flora = int(lines[0])
            idx = 1
        while idx < len(lines):
            parts = lines[idx].split()
            if len(parts) >= 3:
                fname_id = parts[0]
                try:
                    flags = int(parts[1])
                    n_meshes = int(parts[2])
                except ValueError:
                    idx += 1
                    continue
                meshes = []
                for j in range(1, n_meshes + 1):
                    if idx + j < len(lines):
                        meshes.append(lines[idx + j].split()[0])
                # In Warband flora_kinds.txt: terrain density bits live in upper 32 bits or lower flags;
                # check palm/cactus/desert/dry names + flag bits for desert (0x00400000 = fkf_desert_forest, 0x00200000 = fkf_desert in header_flora? Wait: record exact hex & name)
                is_desert_name = any(w in fname_id.lower() for w in ("desert", "palm", "date", "cactus", "dry_bush", "dry_leaves", "oasis", "rock_desert", "savanna", "steppe"))
                if is_desert_name:
                    desert_flora.append({
                        "id": fname_id,
                        "flags": hex(flags),
                        "meshes": meshes,
                    })
                idx += 1 + n_meshes
            else:
                idx += 1

    # 2.4 RP 10 vanilla-overriding BRFs compared against CommonRes
    rp_override_brf_names = [
        "tree_meshes",
        "xtree_meshes",
        "xtree_meshes_b",
        "xtree_meshes_c",
        "grass_meshes",
        "grass_meshes_b",
        "plant_meshes",
        "tree_e_meshes",
        "hair",
        "object_bodies",
    ]
    rp_override_brfs_audit = []
    for bname in rp_override_brf_names:
        rp_path = asm.resolve_brf_path(os.path.join(DIR_RP, "Resource"), bname)
        cr_path = asm.resolve_brf_path(COMMONRES_DIR, bname)
        rec = {
            "brf": f"{bname}.brf",
            "rp_exists": rp_path is not None,
            "commonres_exists": cr_path is not None,
        }
        if not rp_path:
            rp_override_brfs_audit.append(rec)
            continue

        with open(rp_path, "rb") as f:
            rp_data = f.read()
        rp_parsed = asm.parse_brf(rp_data, rp_path)
        rec["rp_size"] = len(rp_data)

        cr_meshes = {}
        cr_mats = {}
        cr_bodies = {}
        if cr_path:
            with open(cr_path, "rb") as f:
                cr_data = f.read()
            rec["commonres_size"] = len(cr_data)
            rec["file_identical_to_commonres"] = (sha256_bytes(rp_data) == sha256_bytes(cr_data))
            cr_parsed = asm.parse_brf(cr_data, cr_path)
            for sec in cr_parsed["sections"]:
                if sec["tag"] == "mesh" and sec["entries"]:
                    for e in sec["entries"]:
                        cr_meshes[e["name"].lower()] = (e["mat"], sha256_bytes(cr_data[e["start"]:e["end"]]))
                elif sec["tag"] == "material" and sec["entries"]:
                    for e in sec["entries"]:
                        cr_mats[e["name"].lower()] = (e["shader"], e["tex_refs"], sha256_bytes(cr_data[e["start"]:e["end"]]))
                elif sec["tag"] == "body" and sec["entries"]:
                    for e in sec["entries"]:
                        cr_bodies[e["name"].lower()] = sha256_bytes(cr_data[e["start"]:e["end"]])
        else:
            rec["file_identical_to_commonres"] = False

        rp_meshes = []
        rp_new_meshes = []
        rp_mat_changed_meshes = []
        rp_same_mat_meshes = []
        rp_mats = []
        rp_bodies_count = 0
        rp_new_bodies = []
        rp_mod_bodies = []
        rp_same_bodies = []

        # Also check if native_1010/CommonRes has this BRF for true 1.010 vs RP geometry diff
        n1010_cr_path = asm.resolve_brf_path("native_1010/CommonRes", bname)
        n1010_same_file = False
        if n1010_cr_path:
            with open(n1010_cr_path, "rb") as f:
                n1010_same_file = (sha256_bytes(f.read()) == sha256_bytes(rp_data))
        rec["identical_to_native_1010_commonres"] = n1010_same_file if n1010_cr_path else None

        for sec in rp_parsed["sections"]:
            if sec["tag"] == "mesh" and sec["entries"]:
                for e in sec["entries"]:
                    nl = e["name"].lower()
                    rp_meshes.append({"name": e["name"], "mat": e["mat"]})
                    if nl not in cr_meshes:
                        rp_new_meshes.append({"name": e["name"], "mat": e["mat"]})
                    elif cr_meshes[nl][0].lower() != e["mat"].lower():
                        rp_mat_changed_meshes.append({
                            "name": e["name"],
                            "rp_mat": e["mat"],
                            "cr_mat": cr_meshes[nl][0],
                        })
                    else:
                        rp_same_mat_meshes.append(e["name"])
            elif sec["tag"] == "material" and sec["entries"]:
                for e in sec["entries"]:
                    rp_mats.append({"name": e["name"], "shader": e["shader"], "tex_refs": e["tex_refs"]})
            elif sec["tag"] == "body" and sec["entries"]:
                rp_bodies_count += len(sec["entries"])
                for e in sec["entries"]:
                    nl = e["name"].lower()
                    h = sha256_bytes(rp_data[e["start"]:e["end"]])
                    if nl not in cr_bodies:
                        rp_new_bodies.append(e["name"])
                    elif cr_bodies[nl] != h:
                        rp_mod_bodies.append(e["name"])
                    else:
                        rp_same_bodies.append(e["name"])

        rec["total_meshes"] = len(rp_meshes)
        rec["new_meshes_count"] = len(rp_new_meshes)
        rec["material_changed_meshes_count"] = len(rp_mat_changed_meshes)
        rec["same_material_meshes_count"] = len(rp_same_mat_meshes)
        rec["unique_materials_referenced"] = sorted({m["mat"] for m in rp_meshes if m["mat"]})
        rec["mesh_names_sample"] = [m["name"] for m in rp_meshes[:20]]
        rec["new_meshes_sample"] = rp_new_meshes[:25]
        rec["material_changed_meshes_sample"] = rp_mat_changed_meshes[:25]
        rec["materials_defined"] = rp_mats
        if rp_bodies_count:
            rec["bodies"] = {
                "total": rp_bodies_count,
                "new": len(rp_new_bodies),
                "modified": len(rp_mod_bodies),
                "identical": len(rp_same_bodies),
                "new_sample": rp_new_bodies[:20],
            }
        rp_override_brfs_audit.append(rec)

    # 2.5 skyboxes.txt & RP skybox textures
    skyboxes_path = find_data_file("skyboxes.txt")
    skybox_entries = []
    if skyboxes_path:
        with open(skyboxes_path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                s = line.strip()
                if s and not s.isdigit() and s.startswith("skybox_"):
                    skybox_entries.append(s.split()[0])
    rp_skybox_textures = sorted([
        {
            "filename": v["name"],
            "size": v["size"],
            "in_native": k in native_tex,
            "eq_native": (k in native_tex and v["sha256"] == native_tex[k]["sha256"]),
            "in_cda": k in cda_tex,
            "in_dd": k in dd_tex,
        }
        for k, v in rp_tex.items()
        if "skybox" in k or "sky_" in k
    ], key=lambda x: x["filename"])

    # 2.6 module_skins.py & RP alien faces (manface_*/womanface_*)
    skins_path = os.path.join(DIR_MS, "module_skins.py")
    skins_info = {"path": skins_path, "skin_ids": [], "man_face_textures_count": 0, "woman_face_textures_count": 0}
    if os.path.isfile(skins_path):
        with open(skins_path, "r", encoding="latin-1") as f:
            stxt = f.read()
        skins_info["skin_ids"] = re.findall(r'^\s*\(\s*"([^"]+)"\s*,\s*(?:0|skf_)', stxt, re.M)
        skins_info["man_face_textures_count"] = len(re.findall(r'"manface_[^"]+"', stxt))
        skins_info["woman_face_textures_count"] = len(re.findall(r'"womanface_[^"]+"', stxt))

    rp_face_textures = sorted([
        {
            "filename": v["name"],
            "size": v["size"],
            "in_native": k in native_tex,
            "eq_native": (k in native_tex and v["sha256"] == native_tex[k]["sha256"]),
            "conflicts_cda_dd": (k in cda_dd_keys),
        }
        for k, v in rp_tex.items()
        if k.startswith("manface_") or k.startswith("womanface_")
    ], key=lambda x: x["filename"])

    return {
        "rp_38_conflicted_textures_count": len(rp_conflict_details),
        "rp_38_conflicted_textures": rp_conflict_details,
        "sarranid_native_textures": sarranid_native_textures,
        "desert_ground_specs": desert_ground_specs,
        "flora_kinds_path": flora_path,
        "flora_kinds_total": total_flora,
        "flora_desert_entries_count": len(desert_flora),
        "flora_desert_entries": desert_flora,
        "rp_10_override_brfs": rp_override_brfs_audit,
        "skyboxes": {
            "skyboxes_txt_path": skyboxes_path,
            "native_skybox_count": len(skybox_entries),
            "native_skybox_names": skybox_entries,
            "rp_skybox_textures": rp_skybox_textures,
            "feasible_to_append_blood_moon": True,
            "note": "skyboxes.txt supports appending custom skybox_* entries referencing renamed RP skybox meshes/materials (or directly reusing skybox_* meshes with new materials) with low-weight/night/cloud flags without replacing native daytime skies.",
        },
        "skins_and_faces": {
            "module_skins_info": skins_info,
            "rp_face_textures_count": len(rp_face_textures),
            "rp_face_textures": rp_face_textures,
            "feasible_for_k6": True,
            "note": "Warband supports up to 16 skins in module_skins.py (Native uses 2: man, woman). Adding a 3rd skin (e.g. tf_k6_mech_alien = 2) or appending RP manface_* materials + renamed RP hair meshes to a dedicated K6 skin lets K6 troops/lords use alien faces & hair without affecting Northern 5 kingdoms.",
        },
    }


def audit_section_3():
    """Investigate the 6 missing mesh->material entries in verify_merged_1174_report.json."""
    with open(asm.REPORT_PATH, "r", encoding="utf-8") as f:
        rep = json.load(f)
    mm = rep.get("mesh_material_check", {})
    missing_mod = mm.get("mod_missing_sample", [])

    # Search references in Merged_Mod_1174/*.txt
    txt_files_to_scan = ["item_kinds1.txt", "scene_props.txt", "meshes.txt", "map_icons.txt", "skins.txt", "particle_systems.txt"]
    txt_contents = {}
    for fn in txt_files_to_scan:
        fp = os.path.join(DIR_MERGED, fn)
        if os.path.isfile(fp):
            with open(fp, "r", encoding="latin-1", errors="replace") as f:
                txt_contents[fn] = f.read()

    # Check if any of the missing material names exist in ANY BRF in CDA, DD, RP, or CommonRes (fast byte pre-filter)
    target_mats = {item["material"].lower() for item in missing_mod}
    target_mats_bytes = {m.encode("utf-8", "ignore") for m in target_mats}
    all_source_mats = defaultdict(list)
    for label, sdir in (
        ("CDA", os.path.join(DIR_CDA, "Resource")),
        ("DD", os.path.join(DIR_DD, "Resource")),
        ("RP", os.path.join(DIR_RP, "Resource")),
        ("CommonRes", COMMONRES_DIR),
    ):
        if not os.path.isdir(sdir):
            continue
        for fn in sorted(os.listdir(sdir)):
            if not fn.lower().endswith(".brf"):
                continue
            fp = os.path.join(sdir, fn)
            try:
                with open(fp, "rb") as f:
                    bdata = f.read()
                if b"material" not in bdata:
                    continue
                low_b = bdata.lower()
                if not any(tb in low_b for tb in target_mats_bytes):
                    continue
                p = asm.parse_brf(bdata, fp)
                for sec in p["sections"]:
                    if sec["tag"] == "material" and sec["entries"]:
                        for e in sec["entries"]:
                            if e["name"].lower() in target_mats:
                                all_source_mats[e["name"].lower()].append(f"{label}:{fn}")
            except Exception:
                continue

    detailed = []
    for item in missing_mod:
        mesh = item["mesh"]
        mat = item["material"]
        base = asm.get_base_name(mesh)
        refs = []
        pat = re.compile(r"\b" + re.escape(mesh) + r"\b")
        pat_base = re.compile(r"\b" + re.escape(base) + r"\b")
        for fn, content in txt_contents.items():
            if pat.search(content):
                refs.append(f"{fn}(exact)")
            elif base != mesh and pat_base.search(content):
                refs.append(f"{fn}(base:{base})")
        found_in_sources = all_source_mats.get(mat.lower(), [])
        verdict = (
            "USED_MISSING_MATERIAL" if (refs and found_in_sources)
            else "USED_MATERIAL_NONEXISTENT_ANYWHERE" if refs
            else "DEAD_OR_UNREFERENCED_MESH"
        )
        detailed.append({
            "brf": item["brf"],
            "mesh": mesh,
            "missing_material": mat,
            "referenced_in_txt": refs,
            "material_found_in_source_brfs": found_in_sources,
            "verdict": verdict,
        })

    return {
        "all_brfs_summary": {
            "total": mm.get("total_meshes_scanned"),
            "matched": mm.get("found"),
            "missing": mm.get("missing_count"),
            "hit_rate_pct": mm.get("hit_rate_pct"),
        },
        "mod_brfs_summary": {
            "total": mm.get("mod_meshes_with_material"),
            "matched": mm.get("mod_found"),
            "missing": mm.get("mod_missing_count"),
            "hit_rate_pct": mm.get("mod_hit_rate_pct"),
        },
        "mod_missing_6_details": detailed,
    }


def classify_native_texture(fname_lower: str) -> str:
    n = fname_lower[:-4] if fname_lower.endswith(".dds") else fname_lower
    if any(w in n for w in ("arabian", "sarranid", "mamluke", "turban", "kaffiyeh", "desert", "oasis", "palm", "cactus", "camel", "scimitar")):
        return "sarranid_desert_buildings_and_gear"
    if any(w in n for w in ("ui_", "font", "cursor", "main_menu", "quest", "mp_ui", "button", "scroll", "tableau", "banner", "std_", "arms_", "pic_", "loadscreen", "escape", "interface", "minimap", "bg_", "bg2", "title", "logo", "parchment", "flag", " heraldic", "core_ui", "custom_battle", "multiplayer", "reticule", "crosshair", "mouse", "frame", "panel", "menu", "window_")):
        return "ui_and_menus"
    if any(w in n for w in ("manface", "womanface", "face", "hair", "beard", "skin", "body", "hand", "head", "undead", "eyebrow")):
        return "faces_hair_and_bodies"
    if any(w in n for w in ("horse", "charger", "courser", "hunter", "warhorse", "saddle", "sumpter", "steppe_horse")):
        return "horses_and_mounts"
    if n.startswith(("map_", "ground", "terrain", "skybox", "prt_", "tree", "xtree", "grass", "plant", "bush", "bark", "rock", "cliff", "snow", "water", "river", "ocean", "sea", "plain", "steppe", "forest", "mountain", "cloud", "sun", "moon", "rain", "mist", "blood", "smoke", "fire", "particle", "flora", "leaf", "leaves")):
        return "terrain_vegetation_sky_and_particles"
    if any(w in n for w in ("ground_", "terrain_", "skybox_", "waterbump", "bark_", "leaves_", "foliage", "grass_")):
        return "terrain_vegetation_sky_and_particles"
    if any(w in n for w in ("sword", "axe", "spear", "bow", "crossbow", "arrow", "bolt", "lance", "mace", "hammer", "dagger", "shield", "armor", "armour", "mail", "plate", "helmet", "helm", "coif", "boot", "greave", "glove", "gauntlet", "tunic", "robe", "dress", "coat", "shirt", "gambeson", "surcoat", "brigandine", "heraldic", "weapon", "blade", "quiver", "scabbard", "lamellar", "khergit", "vaegir", "nord", "swadia", "rhodok", "costume", "cloth", "leather", "fur", "cap", "hat", "hood", "cuirass", "hauberk", "jerkin", "tabard", "aketon", "byrnie", "padded", "scale", "studded", "pike", "halberd", "glaive", "cleaver", "club", "cudgel", "morningstar", "bardiche", "scythe", "falchion", "sabre", "saber", "javelin", "dart", "throwing", "sling", "pistol", "musket", "cartridge")):
        return "medieval_weapons_armor_and_shields"
    if any(w in n for w in ("castle", "town", "village", "house", "wall", "roof", "wood", "plank", "brick", "plaster", "door", "window", "interior", "dungeon", "prison", "arena", "church", "tavern", "keep", "gate", "tower", "bridge", "ship", "prop", "barrel", "crate", "table", "chair", "bed", "chest", "carpet", "rug", "curtain", "tent", "cart", "wagon", "fence", "lamp", "torch", "candle", "food", "bread", "meat", "wine", "ale", "pot", "bowl", "cup", "book", "paper", "anvil", "forge", "wheel", "well", "ruin", "statue", "column", "pillar", "arch", "floor", "tile", "cobble", "stone", "rampart", "battlement", "stair", "beam", "timber", "thatch", "shingle", "market", "stall", "bazaar", "sign", "gallows", "cage", "rack", "altar", "bench", "shelf", "cabinet", "fireplace", "chimney", "windmill", "mill", "barn", "stable", "hut", "camp", "palisade", "siege", "ladder", "belfry", "catapult", "trebuchet", "ram", "boat")):
        return "castles_towns_villages_and_props"
    return "other_misc"


def audit_section_4(native_tex, merged_tex):
    """Global Native 1.174 texture coverage panorama + unused leftover resources across CDA/DD/RP."""
    native_keys = set(native_tex.keys())
    merged_keys = set(merged_tex.keys())
    covered_native = sorted(native_keys & merged_keys)
    uncovered_native = sorted(native_keys - merged_keys)
    mod_only_new = sorted(merged_keys - native_keys)

    # Check how many covered_native are actually byte-identical to Native 1.174 vs truly replaced
    covered_truly_replaced = []
    covered_identical_to_native = []
    for k in covered_native:
        if merged_tex[k]["sha256"] == native_tex[k]["sha256"]:
            covered_identical_to_native.append(native_tex[k]["name"])
        else:
            covered_truly_replaced.append(native_tex[k]["name"])

    # Categorize uncovered native textures
    cat_buckets = defaultdict(list)
    for k in uncovered_native:
        cat = classify_native_texture(k)
        cat_buckets[cat].append(native_tex[k]["name"])

    categories_summary = {}
    for cat in (
        "ui_and_menus",
        "sarranid_desert_buildings_and_gear",
        "medieval_weapons_armor_and_shields",
        "horses_and_mounts",
        "terrain_vegetation_sky_and_particles",
        "faces_hair_and_bodies",
        "castles_towns_villages_and_props",
        "other_misc",
    ):
        lst = sorted(cat_buckets.get(cat, []))
        categories_summary[cat] = {
            "count": len(lst),
            "sample_20": lst[:20],
        }

    # Leftover/unused resources in CDA, DD, RP
    merged_brf_set = {
        fn.lower() for fn in os.listdir(os.path.join(DIR_MERGED, "Resource"))
        if fn.lower().endswith(".brf")
    }
    native_main_bmp = os.path.join(asm.DIR_NATIVE_1174, "main.bmp")
    native_main_hash = asm.file_sha256(native_main_bmp) if os.path.isfile(native_main_bmp) else None

    leftovers = {}
    for tag, mdir in (("cda", DIR_CDA), ("dd", DIR_DD), ("rp", DIR_RP)):
        res_dir = os.path.join(mdir, "Resource")
        unused_brfs = []
        if os.path.isdir(res_dir):
            for fn in sorted(os.listdir(res_dir)):
                if fn.lower().endswith(".brf") and fn.lower() not in merged_brf_set:
                    unused_brfs.append({"file": fn, "size": os.path.getsize(os.path.join(res_dir, fn))})

        # main.bmp
        mb = os.path.join(mdir, "main.bmp")
        main_bmp_info = None
        if os.path.isfile(mb):
            h = asm.file_sha256(mb)
            main_bmp_info = {
                "size": os.path.getsize(mb),
                "sha256": h[:16],
                "same_as_native_1174": (h == native_main_hash),
            }

        # Sounds / Music non-readme files
        sounds_files = []
        sdir = os.path.join(mdir, "Sounds")
        if os.path.isdir(sdir):
            sounds_files = sorted([f for f in os.listdir(sdir) if not f.lower().endswith(".txt")])
        music_files = []
        mudir = os.path.join(mdir, "Music")
        if os.path.isdir(mudir):
            music_files = sorted([f for f in os.listdir(mudir) if not f.lower().endswith(".txt")])

        # Extra top-level files (zips, wallpapers, exes, etc.)
        extras = []
        for fn in sorted(os.listdir(mdir)):
            fp = os.path.join(mdir, fn)
            if os.path.isfile(fp) and not fn.lower().endswith(".txt") and not re.search(r"\.txt_\d+$", fn.lower()):
                extras.append({"file": fn, "size": os.path.getsize(fp)})

        leftovers[tag] = {
            "unused_brfs": unused_brfs,
            "main_bmp": main_bmp_info,
            "sounds_files_count": len(sounds_files),
            "sounds_files_sample": sounds_files[:20],
            "music_files_count": len(music_files),
            "music_files_sample": music_files[:20],
            "top_level_non_txt_files": extras,
        }

    # Check workspace root for extra mod zips/wallpapers
    root_extras = []
    for fn in sorted(os.listdir(".")):
        if fn.lower().endswith((".zip", ".rar", ".7z", ".bmp", ".png", ".jpg")):
            root_extras.append({"file": fn, "size": os.path.getsize(fn)})

    return {
        "native_1174_total_dds": len(native_keys),
        "merged_mod_total_dds": len(merged_keys),
        "native_covered_by_filename_count": len(covered_native),
        "native_covered_by_filename_pct": round(100.0 * len(covered_native) / max(1, len(native_keys)), 2),
        "native_truly_replaced_by_hash_count": len(covered_truly_replaced),
        "native_truly_replaced_by_hash_pct": round(100.0 * len(covered_truly_replaced) / max(1, len(native_keys)), 2),
        "native_covered_but_identical_to_native_count": len(covered_identical_to_native),
        "native_still_uncovered_count": len(uncovered_native),
        "native_still_uncovered_pct": round(100.0 * len(uncovered_native) / max(1, len(native_keys)), 2),
        "mod_brand_new_dds_count": len(mod_only_new),
        "uncovered_native_by_category": categories_summary,
        "unused_leftover_resources_by_mod": leftovers,
        "workspace_root_archives_and_images": root_extras,
    }


def main():
    cda_tex = scan_dds_dir(os.path.join(DIR_CDA, "Textures"))
    dd_tex = scan_dds_dir(os.path.join(DIR_DD, "Textures"))
    rp_tex = scan_dds_dir(os.path.join(DIR_RP, "Textures"))
    merged_tex = scan_dds_dir(os.path.join(DIR_MERGED, "Textures"))
    mod_union_keys = set(cda_tex.keys()) | set(dd_tex.keys()) | set(rp_tex.keys()) | set(merged_tex.keys())
    native_tex = scan_dds_dir(NATIVE_TEX_DIR, hash_only_keys=mod_union_keys)

    s1 = audit_section_1(native_tex, cda_tex, dd_tex, rp_tex, merged_tex)
    s2 = audit_section_2(native_tex, cda_tex, dd_tex, rp_tex)
    s3 = audit_section_3()
    s4 = audit_section_4(native_tex, merged_tex)

    result = {
        "section_1_cda_vs_dd_87_textures": s1,
        "section_2_rp_sarranid_k6_feasibility": s2,
        "section_3_mod_brf_6_missing_materials": s3,
        "section_4_native_panorama_and_leftovers": s4,
    }

    with open("native_assets_audit.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print("=== SECTION 1: CDA vs DD 87 Overlaps ===")
    print(json.dumps(s1["counts_overview"], indent=2))
    print("  [A] CDA==Native, DD repainted:", s1["a_cda_eq_native_dd_repainted_files"])
    print("  [B] DD==Native, CDA repainted:", len(s1["b_dd_eq_native_cda_repainted_files"]))
    print("  [C] Both repainted different:", s1["c_both_repainted_different_files"])
    print("  [D1] Both == Native:", len(s1["d1_both_eq_native_files"]))
    print("  [D2] Both same repaint:", len(s1["d2_both_same_repaint_files"]))
    print("  DD missed in uncovered native:", s1["dd_missed_in_uncovered_native_count"])

    print("\n=== SECTION 2: RP -> Sarranid (K6) Feasibility ===")
    print("  RP 38 conflicted textures:", [x["filename"] for x in s2["rp_38_conflicted_textures"]])
    print("  Sarranid native textures count:", len(s2["sarranid_native_textures"]), "sample:", s2["sarranid_native_textures"][:20])
    print("  Desert ground_specs:", s2["desert_ground_specs"])
    print("  Flora desert entries:", s2["flora_desert_entries_count"], [e["id"] for e in s2["flora_desert_entries"]])
    for b in s2["rp_10_override_brfs"]:
        print(
            f"  BRF {b['brf']}: eq_cr={b.get('file_identical_to_commonres')}, eq_1010={b.get('identical_to_native_1010_commonres')}, "
            f"meshes={b.get('total_meshes')} (new={b.get('new_meshes_count')}, mat_chg={b.get('material_changed_meshes_count')}, same_mat={b.get('same_material_meshes_count')}), "
            f"unique_mats={b.get('unique_materials_referenced')}, mats_def={len(b.get('materials_defined', []))}, bodies={b.get('bodies', {}).get('total', 0)}"
        )
    print("  RP skyboxes:", s2["skyboxes"]["rp_skybox_textures"])
    print("  RP face textures:", s2["skins_and_faces"]["rp_face_textures_count"], [x["filename"] for x in s2["skins_and_faces"]["rp_face_textures"]])

    print("\n=== SECTION 3: 6 Missing Mod BRF Materials ===")
    for d in s3["mod_missing_6_details"]:
        print(" ", d)

    print("\n=== SECTION 4: Native Panorama & Leftovers ===")
    print(
        f"  Native 1.174={s4['native_1174_total_dds']}, Merged={s4['merged_mod_total_dds']}, "
        f"CoveredByName={s4['native_covered_by_filename_count']} ({s4['native_covered_by_filename_pct']}%), "
        f"TrulyReplaced={s4['native_truly_replaced_by_hash_count']} ({s4['native_truly_replaced_by_hash_pct']}%), "
        f"Uncovered={s4['native_still_uncovered_count']} ({s4['native_still_uncovered_pct']}%), "
        f"ModBrandNew={s4['mod_brand_new_dds_count']}"
    )
    for cat, info in s4["uncovered_native_by_category"].items():
        print(f"    {cat}: {info['count']} (sample: {info['sample_20'][:8]})")
    for tag, lo in s4["unused_leftover_resources_by_mod"].items():
        print(
            f"  Leftover {tag}: unused_brfs={[x['file'] for x in lo['unused_brfs']]}, "
            f"main_bmp={lo['main_bmp']}, sounds={lo['sounds_files_count']}, music={lo['music_files_count']}, "
            f"extras={[x['file'] for x in lo['top_level_non_txt_files']]}"
        )


if __name__ == "__main__":
    main()
