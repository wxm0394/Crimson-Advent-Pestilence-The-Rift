#!/usr/bin/env python3
"""
Modular 10-Kingdom Expansion for Module_system_merged_1174/:
- Preserves CDA K1..K5 untouched.
- Splits Sarranid territory into 5 Red Planet kingdoms (K6..K10):
    K6: The Dark Mech Dominion (Shariz + Caraf + Weyyah)
    K7: Kingdom of The Funguian (Durquba + Jameyyed + Teramma)
    K8: The Ancestral Khanate (Ahmerrad + Durrin + Bardaq)
    K9: The Space Federation (Bariyye + Sharwa)
    K10: The Termite Colony (Mars Citadel [p_town_23] + Samarra)
- Adds p_town_23 (Mars Citadel) with all 8 scenes and all 9 town NPCs.
- Promotes RP K2..K5 troop trees to fac_kingdom_7..10 with real tf_hero kings
  and 5x4 lords/ladies (0-overflow initialize_aristocracy).
- Keeps roaming outlaw armies strictly to DD Plague Horde & RP Red Planet Mutants.
"""

import os
import re
import subprocess
import sys

TF_HERO_BIT = 0x10
RP_ALIEN_SKIN = 2


def _read(path):
    with open(path, "r", encoding="latin-1") as f:
        return f.read()


def _write(path, text):
    with open(path, "w", encoding="latin-1") as f:
        f.write(text)


def _replace_once(text, old, new, label):
    assert old in text, f"[expand_10_kingdoms] Anchor not found ({label}): {old[:120]!r}"
    return text.replace(old, new, 1)


def _map_inv(inv_indices, rp_idx_map):
    out = []
    for i in inv_indices:
        sym = rp_idx_map.get(i)
        if sym and sym != "itm_no_item":
            out.append(sym)
    return out


def _pack_attrib(attr):
    s, a, i_, c, lvl = attr
    return (s & 0xFF) | ((a & 0xFF) << 8) | ((i_ & 0xFF) << 16) | ((c & 0xFF) << 24) | ((lvl & 0xFF) << 32)


def _pack_wp(wp):
    val = 0
    for idx, w in enumerate(wp[:7]):
        val |= (w & 0x3FF) << (10 * idx)
    return val


def _pack_skills(skills):
    val = 0
    for idx, w in enumerate(skills[:6]):
        val |= (w & 0xFFFFFFFF) << (32 * idx)
    return val


def _pack_faces(faces):
    f1 = 0
    for k in range(4):
        f1 |= (faces[3 - k] & 0xFFFFFFFFFFFFFFFF) << (64 * k)
    f2 = 0
    if len(faces) >= 8:
        for k in range(4):
            f2 |= (faces[7 - k] & 0xFFFFFFFFFFFFFFFF) << (64 * k)
    return f1, f2


def _format_troop_py(raw_id, trp, fac_expr, inv_syms, name_override=None, plural_override=None, flags_override=None):
    name = (name_override or trp["name"]).replace("_", " ")
    plural = (plural_override or trp["plural"]).replace("_", " ")
    flags = trp["flags"] if flags_override is None else flags_override
    attrib = _pack_attrib(trp["attrib"])
    wp = _pack_wp(trp["wp"])
    skl = _pack_skills(trp["skills"])
    f1, f2 = _pack_faces(trp["faces"])
    inv_str = "[" + ", ".join(inv_syms) + "]"
    return (
        f"[{raw_id!r}, {name!r}, {plural!r}, {flags}, 0, 0, {fac_expr}, "
        f"{inv_str}, {attrib}, {wp}, {skl}, {hex(f1)}, {hex(f2)}]"
    )


# ---------------------------------------------------------------------------
# 1. module_constants.py
# ---------------------------------------------------------------------------

def patch_constants(ms_dir):
    path = os.path.join(ms_dir, "module_constants.py")
    txt = _read(path)
    old_block = (
        "slot_faction_truce_days_with_factions_begin \t\t\t= 120\n"
        "slot_faction_provocation_days_with_factions_begin \t\t= 130\n"
        "slot_faction_war_damage_inflicted_on_factions_begin \t= 140\n"
        "slot_faction_sum_advice_about_factions_begin \t\t\t= 150"
    )
    new_block = (
        "slot_faction_truce_days_with_factions_begin \t\t\t= 120\n"
        "slot_faction_provocation_days_with_factions_begin \t\t= 140\n"
        "slot_faction_war_damage_inflicted_on_factions_begin \t= 160\n"
        "slot_faction_sum_advice_about_factions_begin \t\t\t= 180"
    )
    if "slot_faction_sum_advice_about_factions_begin \t\t\t= 180" not in txt:
        txt = _replace_once(txt, old_block, new_block, "constants diplomacy slots")
        _write(path, txt)


# ---------------------------------------------------------------------------
# 2. module_factions.py
# ---------------------------------------------------------------------------

def patch_factions_10(ms_dir):
    path = os.path.join(ms_dir, "module_factions.py")
    txt = _read(path)
    if '"culture_7"' not in txt:
        c6_anchor = '  ("culture_6",  "{!}culture_6", 0, 0.9, [], []),'
        c_add = (
            c6_anchor + "\n"
            '  ("culture_7",  "{!}culture_7", 0, 0.9, [], []),\n'
            '  ("culture_8",  "{!}culture_8", 0, 0.9, [], []),\n'
            '  ("culture_9",  "{!}culture_9", 0, 0.9, [], []),\n'
            '  ("culture_10", "{!}culture_10", 0, 0.9, [], []),'
        )
        txt = _replace_once(txt, c6_anchor, c_add, "factions culture_7..10")

    if '"kingdom_7"' not in txt:
        k6_anchor = (
            '  ("kingdom_6",  "The Dark Mech Dominion",  0, 0.9, '
            '[("outlaws",-0.05),("peasant_rebels", -0.1),("deserters", -0.02),'
            '("mountain_bandits", -0.05),("forest_bandits", -0.05)], [], 0xDDDD33),'
        )
        rels = (
            '[("outlaws",-0.05),("peasant_rebels", -0.1),("deserters", -0.02),'
            '("mountain_bandits", -0.05),("forest_bandits", -0.05)]'
        )
        k_add = (
            k6_anchor + "\n"
            f'  ("kingdom_7",  "Kingdom of The Funguian", 0, 0.9, {rels}, [], 0x55BB77),\n'
            f'  ("kingdom_8",  "The Ancestral Khanate",   0, 0.9, {rels}, [], 0xDD7722),\n'
            f'  ("kingdom_9",  "The Space Federation",    0, 0.9, {rels}, [], 0x44AAEE),\n'
            f'  ("kingdom_10", "The Termite Colony",      0, 0.9, {rels}, [], 0xCC3344),'
        )
        txt = _replace_once(txt, k6_anchor, k_add, "factions kingdom_7..10")
        _write(path, txt)


# ---------------------------------------------------------------------------
# 3. module_strings.py & module_meshes.py
# ---------------------------------------------------------------------------

def patch_strings_and_meshes(ms_dir):
    # module_strings.py
    sp = os.path.join(ms_dir, "module_strings.py")
    stxt = _read(sp)
    if '"kingdom_7_adjective"' not in stxt:
        adj_anchor = '  ("kingdom_6_adjective",                     "Sarranid"),'
        adj_add = (
            adj_anchor + "\n"
            '  ("kingdom_7_adjective",                     "Funguian"),\n'
            '  ("kingdom_8_adjective",                     "Ancestral"),\n'
            '  ("kingdom_9_adjective",                     "Space Federation"),\n'
            '  ("kingdom_10_adjective",                    "Termite"),'
        )
        stxt = _replace_once(stxt, adj_anchor, adj_add, "strings kingdom_7..10_adjective")

    if '"funguians"' not in stxt:
        sar_anchor = '  ("sarranids", "Sarranids"),'
        sar_add = (
            sar_anchor + "\n"
            '  ("funguians", "Funguians"),\n'
            '  ("ancestrals", "Ancestrals"),\n'
            '  ("space_federation", "Space Federation"),\n'
            '  ("termites", "Termites"),'
        )
        stxt = _replace_once(stxt, sar_anchor, sar_add, "strings caravan raid faction names")

    if '"faction_title_male_7"' not in stxt:
        tm_anchor = '  ("faction_title_male_6", "Emir {s0}"),'
        tm_add = (
            tm_anchor + "\n"
            '  ("faction_title_male_7", "Lord {s0}"),\n'
            '  ("faction_title_male_8", "Chief {s0}"),\n'
            '  ("faction_title_male_9", "Captain {s0}"),\n'
            '  ("faction_title_male_10", "Overlord {s0}"),'
        )
        stxt = _replace_once(stxt, tm_anchor, tm_add, "strings faction_title_male_7..10")

    if '"faction_title_female_7"' not in stxt:
        tf_anchor = '  ("faction_title_female_6", "Sayeda {s0}"),'
        tf_add = (
            tf_anchor + "\n"
            '  ("faction_title_female_7", "Lady {s0}"),\n'
            '  ("faction_title_female_8", "Chieftess {s0}"),\n'
            '  ("faction_title_female_9", "Commander {s0}"),\n'
            '  ("faction_title_female_10", "Matriarch {s0}"),'
        )
        stxt = _replace_once(stxt, tf_anchor, tf_add, "strings faction_title_female_7..10")
    _write(sp, stxt)

    # module_meshes.py
    mp = os.path.join(ms_dir, "module_meshes.py")
    mtxt = _read(mp)
    if '"pic_arms_kingdom_7"' not in mtxt:
        arms_anchor = '  ("pic_sarranid_arms", 0, "pic_sarranid_arms", 0, 0, 0, 0, 0, 0, 1, 1, 1),'
        arms_add = (
            arms_anchor + "\n"
            '  ("pic_arms_kingdom_7", 0, "pic_arms_vaegir", 0, 0, 0, 0, 0, 0, 1, 1, 1),\n'
            '  ("pic_arms_kingdom_8", 0, "pic_arms_khergit", 0, 0, 0, 0, 0, 0, 1, 1, 1),\n'
            '  ("pic_arms_kingdom_9", 0, "pic_arms_nord", 0, 0, 0, 0, 0, 0, 1, 1, 1),\n'
            '  ("pic_arms_kingdom_10", 0, "pic_arms_rhodok", 0, 0, 0, 0, 0, 0, 1, 1, 1),'
        )
        mtxt = _replace_once(mtxt, arms_anchor, arms_add, "meshes pic_arms_kingdom_7..10")
        _write(mp, mtxt)


# ---------------------------------------------------------------------------
# 4. module_parties.py & module_scenes.py (p_town_23 Mars Citadel)
# ---------------------------------------------------------------------------

def patch_parties_and_scenes(ms_dir):
    # module_parties.py
    pp = os.path.join(ms_dir, "module_parties.py")
    ptxt = _read(pp)
    if '"town_23"' not in ptxt:
        t22_anchor = '  ("town_22","Bariyye", icon_town_desert|pf_town, no_menu, pt_none, fac_neutral,0,ai_bhvr_hold,0,(165, -106.7),[], 225),'
        t23_add = (
            t22_anchor + "\n"
            '  ("town_23","Mars Citadel", icon_town_desert|pf_town, no_menu, pt_none, fac_neutral,0,ai_bhvr_hold,0,(108.0, -84.0),[], 225),'
        )
        ptxt = _replace_once(ptxt, t22_anchor, t23_add, "parties town_23")
        _write(pp, ptxt)

    # module_scenes.py (8 scenes cloned from town_20_*)
    sp = os.path.join(ms_dir, "module_scenes.py")
    stxt = _read(sp)
    scene_insertions = [
        (
            '  ("town_22_center",sf_generate,"none", "none",(0,0),(100,100),-100,"0x000000025a03253200042d08000079d6000004fd00006910",\n'
            '    [],[],"outer_terrain_desert"),',
            '  ("town_23_center",sf_generate,"none", "none",(0,0),(100,100),-100,"0x00000a0650001e9a00a505418000581f000028c800000143",\n'
            '    [],[],"outer_terrain_desert"),',
            "town_23_center",
        ),
        (
            '  ("town_22_castle",sf_indoors, "arabian_interior_keep_a", "bo_arabian_interior_keep_a", (-100,-100),(100,100),-100,"0x00000007300005000002308c00004a840000624700004fda",\n'
            '    ["exit"],["town_22_seneschal"]),',
            '  ("town_23_castle",sf_indoors, "arabian_interior_keep_b", "bo_arabian_interior_keep_b", (-100,-100),(100,100),-100,"0",\n'
            '    ["exit"],["town_23_seneschal"]),',
            "town_23_castle",
        ),
        (
            '  ("town_22_tavern",sf_indoors, "interior_town_house_steppe_c", "bo_interior_town_house_steppe_c", (-100,-100),(100,100),-100,"0",\n'
            '    ["exit"],[]),',
            '  ("town_23_tavern",sf_indoors, "interior_town_house_steppe_c", "bo_interior_town_house_steppe_c", (-100,-100),(100,100),-100,"0",\n'
            '    ["exit"],[]),',
            "town_23_tavern",
        ),
        (
            '  ("town_22_store",sf_indoors, "interior_town_house_steppe_d", "bo_interior_town_house_steppe_d", (-100,-100),(100,100),-100,"0",\n'
            '    ["exit"],[]),',
            '  ("town_23_store",sf_indoors, "interior_town_house_steppe_d", "bo_interior_town_house_steppe_d", (-100,-100),(100,100),-100,"0",\n'
            '    ["exit"],[]),',
            "town_23_store",
        ),
        (
            '  ("town_22_arena",sf_generate,"none", "none", (0,0),(100,100),-100,"0x00000002200005000005f57b00005885000046bd00006d9c",\n'
            '    [],[],"outer_terrain_desert"),',
            '  ("town_23_arena",sf_generate,"none", "none", (0,0),(100,100),-100,"0x00000002200005000005f57b00005885000046bd00006d9c",\n'
            '    [],[],"outer_terrain_desert"),',
            "town_23_arena",
        ),
        (
            '  ("town_22_prison",sf_indoors,"interior_prison_o", "bo_interior_prison_o", (-100,-100),(100,100),-100,"0",\n'
            '    ["exit"],[]),',
            '  ("town_23_prison",sf_indoors,"interior_prison_o", "bo_interior_prison_o", (-100,-100),(100,100),-100,"0",\n'
            '    ["exit"],[]),',
            "town_23_prison",
        ),
        (
            '  ("town_22_walls",sf_generate,"none", "none", (0,0),(100,100),-100,"0x000000025a00723200046d1b00003e020000147600004387",\n'
            '    [],[],"outer_terrain_desert"),',
            '  ("town_23_walls",sf_generate,"none", "none", (0,0),(100,100),-100,"0x00000a0650001e9a00a505418000581f000028c800000143",\n'
            '    [],[],"outer_terrain_desert"),',
            "town_23_walls",
        ),
        (
            '  ("town_22_alley",sf_generate,"none", "none", (0,0),(100,100),-100,"0x000000025a00723200046d1b00003e0200001476000052ae",\n'
            '    [],[],"outer_terrain_desert"),',
            '  ("town_23_alley",sf_generate,"none", "none", (0,0),(100,100),-100,"0x00000a0650001e9a00a505418000581f000028c800000143",\n'
            '    [],[],"outer_terrain_desert"),',
            "town_23_alley",
        ),
    ]
    for anchor, addition, sym in scene_insertions:
        if f'"{sym}"' not in stxt:
            stxt = _replace_once(stxt, anchor, anchor + "\n" + addition, f"scenes {sym}")
    _write(sp, stxt)


# ---------------------------------------------------------------------------
# 5. module_troops.py & merged_ext_troops.py
# ---------------------------------------------------------------------------

def patch_troops_10(ms_dir, troops_1010, troops_rp, rp_idx_map):
    rp_by_id = {t["raw_id"]: t for t in troops_rp}
    base_by_id = {t["raw_id"]: t for t in troops_1010}

    # --- A. Patch module_troops.py: 4 new kings, 5x4 lord/lady factions, 9 town_23_* NPCs ---
    mt_path = os.path.join(ms_dir, "module_troops.py")
    mt_txt = _read(mt_path)

    # 1. Insert 4 real tf_hero kings right after kingdom_6_lord
    if '"kingdom_7_lord"' not in mt_txt:
        king_specs = [
            ("kingdom_7_lord", "Funguian Warlord Yaroglek", "Warlord Yaroglek", "fac_kingdom_7", "kingdom_2_lord", "vaegir_face_old_2"),
            ("kingdom_8_lord", "Ancestral Big Chief", "Big Chief", "fac_kingdom_8", "kingdom_3_lord", "khergit_face_old_2"),
            ("kingdom_9_lord", "Space High Command", "High Command", "fac_kingdom_9", "kingdom_4_lord", "nord_face_older_2"),
            ("kingdom_10_lord", "Termite Overlord Graveth", "Overlord Graveth", "fac_kingdom_10", "kingdom_5_lord", "rhodok_face_old_2"),
        ]
        king_lines = []
        for kid, name, plural, fac, rp_src, face2 in king_specs:
            src_t = rp_by_id[rp_src]
            inv_str = "[" + ", ".join(_map_inv(src_t["inv"], rp_idx_map)) + "]"
            f1, _ = _pack_faces(src_t["faces"])
            king_lines.append(
                f'  ["{kid}", "{name}", "{plural}", tf_hero, 0, reserved, {fac}, '
                f'{inv_str}, knight_attrib_5, wp(250), knight_skills_5|knows_leadership_8|knows_trainer_6, '
                f'{hex(f1)}, {face2}],'
            )
        m_k6 = re.search(r'(?m)^  \["kingdom_6_lord",[^\n]+$', mt_txt)
        assert m_k6, "Could not find kingdom_6_lord in module_troops.py"
        # Also boost kingdom_6_lord leadership
        k6_line = m_k6.group(0).replace("knight_skills_5|knows_trainer_5", "knight_skills_5|knows_leadership_8|knows_trainer_6")
        mt_txt = mt_txt[:m_k6.start()] + k6_line + "\n" + "\n".join(king_lines) + mt_txt[m_k6.end():]

    # 2. Split knight_6_1..6_20 & kingdom_6_lady_1..20 into fac_kingdom_6..10 (4 each) + boost lord leadership
    for idx in range(1, 21):
        sub_k = 6 + (idx - 1) // 4
        target_fac = f"fac_kingdom_{sub_k}"
        # Lord line
        pat_l = re.compile(rf'(?m)^(  \["knight_6_{idx}",[^\n]*?)(fac_kingdom_\d+)([^\n]*)$')
        m_l = pat_l.search(mt_txt)
        assert m_l, f"Could not find knight_6_{idx} in module_troops.py"
        tail = m_l.group(3)
        if "knows_leadership_" not in tail:
            tail = re.sub(r'(knight_skills_\d+)', r'\1|knows_leadership_6', tail, count=1)
        mt_txt = mt_txt[:m_l.start()] + m_l.group(1) + target_fac + tail + mt_txt[m_l.end():]

        # Lady line
        pat_f = re.compile(rf'(?m)^(  \["kingdom_6_lady_{idx}",[^\n]*?)(fac_kingdom_\d+)([^\n]*)$')
        m_f = pat_f.search(mt_txt)
        assert m_f, f"Could not find kingdom_6_lady_{idx} in module_troops.py"
        mt_txt = mt_txt[:m_f.start()] + m_f.group(1) + target_fac + m_f.group(3) + mt_txt[m_f.end():]

    # 3. Insert all 9 town_23_* NPCs right after town_22_*
    town_npc_suffixes = [
        ("seneschal", None, None),
        ("arena_master", "scn_town_22_arena|entry(52)", "scn_town_23_arena|entry(52)"),
        ("armorer", None, None),
        ("weaponsmith", None, None),
        ("tavernkeeper", "scn_town_22_tavern|entry(9)", "scn_town_23_tavern|entry(9)"),
        ("merchant", "scn_town_22_store|entry(9)", "scn_town_23_store|entry(9)"),
        ("horse_merchant", None, None),
        ("mayor", None, None),
        ("master_craftsman", None, None),
    ]
    for sfx, old_scn, new_scn in town_npc_suffixes:
        t23_id = f"town_23_{sfx}"
        if f'"{t23_id}"' in mt_txt:
            continue
        pat_n = re.compile(rf'(?m)^  \["town_22_{sfx}",[^\n]+$')
        m_n = pat_n.search(mt_txt)
        assert m_n, f"Could not find town_22_{sfx} in module_troops.py"
        cloned = m_n.group(0).replace(f'"town_22_{sfx}"', f'"{t23_id}"', 1)
        cloned = cloned.replace("Town 22", "Town 23")
        if old_scn and new_scn:
            assert old_scn in cloned, f"Expected {old_scn} in town_22_{sfx}"
            cloned = cloned.replace(old_scn, new_scn, 1)
        mt_txt = mt_txt[:m_n.end()] + "\n" + cloned + mt_txt[m_n.end():]

    # 4. Insert 10 alien citizen/villager walkers (rp_k6_walker_m/f .. rp_k10_walker_m/f)
    # Placed right after sarranid_townswoman (inside walkers_begin..walkers_end, safely after soldiers_end=town_walker_1)
    if '"rp_k6_walker_m"' not in mt_txt:
        walker_anchor = (
            ' ["sarranid_townswoman","Townswoman","Townswomen",tf_female|tf_guarantee_boots|tf_guarantee_armor,0,0,fac_commoners,\n'
            '   [itm_sarranid_common_dress, itm_sarranid_common_dress_b,itm_woolen_hose,itm_sarranid_boots_a, itm_sarranid_felt_head_cloth, itm_sarranid_felt_head_cloth_b],\n'
            '   def_attrib|level(2),wp(40),knows_common,woman_face_1,woman_face_2],'
        )
        alien_walkers = [
            (
                "rp_k6_walker_m", "Dark Mech Citizen", "Dark Mech Citizens",
                f"{RP_ALIEN_SKIN}|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet", "fac_kingdom_6",
                "[itm_rp_mech_hood, itm_rp_gas_mask, itm_rp_drk_mech_mouth, itm_rp_space_leather_male, itm_rp_space_male_outfit_blak, itm_rp_brwn_gwn, itm_rp_chain_boots, itm_rp_shadboots]",
                "def_attrib|level(4),wp(60),knows_common,swadian_face_younger_1, swadian_face_middle_2",
            ),
            (
                "rp_k6_walker_f", "Dark Mech Citizen", "Dark Mech Citizens",
                "tf_female|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet", "fac_kingdom_6",
                "[itm_rp_drkmchfem_a, itm_rp_mech_hood, itm_rp_space_leather_fem, itm_rp_space_fem_blak, itm_rp_westrn_dress_a, itm_rp_chain_boots, itm_rp_shadboots]",
                "def_attrib|level(2),wp(40),knows_common,woman_face_1,woman_face_2",
            ),
            (
                "rp_k7_walker_m", "Funguian Citizen", "Funguian Citizens",
                f"{RP_ALIEN_SKIN}|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet", "fac_kingdom_7",
                "[itm_rp_mushroom_one, itm_rp_mushroom_red, itm_rp_mushroom_green, itm_rp_mushroom_two, itm_rp_brwn_gwn, itm_rp_poncho_a, itm_rp_merc_padded, itm_rp_red_fungu_boots]",
                "def_attrib|level(4),wp(60),knows_common,vaegir_face_younger_1, vaegir_face_middle_2",
            ),
            (
                "rp_k7_walker_f", "Funguian Citizen", "Funguian Citizens",
                "tf_female|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet", "fac_kingdom_7",
                "[itm_rp_mushroom_red_three, itm_rp_mushroom_green_three, itm_rp_mushroom_three, itm_rp_vnsfly_body, itm_rp_westrn_dress_b, itm_rp_brwn_gwn, itm_rp_red_fungu_boots]",
                "def_attrib|level(2),wp(40),knows_common,woman_face_1,woman_face_2",
            ),
            (
                "rp_k8_walker_m", "Ancestral Citizen", "Ancestral Citizens",
                f"{RP_ALIEN_SKIN}|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet", "fac_kingdom_8",
                "[itm_rp_ancest_hd_a, itm_rp_ancest_hd_b, itm_rp_ancest_hd_c, itm_rp_mohawk, itm_rp_ancest_war_fit, itm_rp_ancest_fleg, itm_rp_bufskin_jak, itm_rp_cowboy_boots]",
                "def_attrib|level(4),wp(60),knows_common,khergit_face_younger_1, khergit_face_middle_2",
            ),
            (
                "rp_k8_walker_f", "Ancestral Citizen", "Ancestral Citizens",
                "tf_female|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet", "fac_kingdom_8",
                "[itm_rp_ancest_hd_b, itm_rp_ancest_hd_c, itm_rp_hem_hair_alien_one, itm_rp_westrn_dress_a, itm_rp_tribal_mart_outfit, itm_rp_cowboy_boots]",
                "def_attrib|level(2),wp(40),knows_common,woman_face_1,woman_face_2",
            ),
            (
                "rp_k9_walker_m", "Federation Citizen", "Federation Citizens",
                f"{RP_ALIEN_SKIN}|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet", "fac_kingdom_9",
                "[itm_rp_space_helm, itm_rp_military_cap_a, itm_rp_captain_hat_one, itm_rp_space_male_outfit_grey, itm_rp_space_male_outfit_tan, itm_rp_space_male_one, itm_rp_white_envosuit, itm_rp_enviro_boots]",
                "def_attrib|level(4),wp(60),knows_common,nord_face_younger_1, nord_face_middle_2",
            ),
            (
                "rp_k9_walker_f", "Federation Citizen", "Federation Citizens",
                "tf_female|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet", "fac_kingdom_9",
                "[itm_rp_hem_hair_alien_two, itm_rp_hem_hair_two, itm_rp_military_cap_a, itm_rp_space_fem_whit, itm_rp_space_fem_grey, itm_rp_space_fem_jak_white, itm_rp_enviro_boots]",
                "def_attrib|level(2),wp(40),knows_common,woman_face_1,woman_face_2",
            ),
            (
                "rp_k10_walker_m", "Termite Citizen", "Termite Citizens",
                f"{RP_ALIEN_SKIN}|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet", "fac_kingdom_10",
                "[itm_rp_termite_a, itm_rp_termite_b, itm_rp_termite_arm, itm_rp_sw_arm_vest, itm_rp_tribal_mart_outfit, itm_rp_termite_feet]",
                "def_attrib|level(4),wp(60),knows_common,rhodok_face_younger_1, rhodok_face_middle_2",
            ),
            (
                "rp_k10_walker_f", "Termite Citizen", "Termite Citizens",
                "tf_female|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet", "fac_kingdom_10",
                "[itm_rp_termite_a, itm_rp_termite_b, itm_rp_termite_arm, itm_rp_tribal_mart_outfit, itm_rp_westrn_dress_b, itm_rp_termite_feet]",
                "def_attrib|level(2),wp(40),knows_common,woman_face_1,woman_face_2",
            ),
        ]
        walker_lines = [walker_anchor]
        for wid, wname, wpl, wflg, wfac, winv, wtail in alien_walkers:
            walker_lines.append(
                f' ["{wid}","{wname}","{wpl}",{wflg},0,0,{wfac},\n'
                f'   {winv},\n'
                f'   {wtail}],'
            )
        mt_txt = _replace_once(mt_txt, walker_anchor, "\n".join(walker_lines), "troops rp_k6..k10 walkers")

    # 5. Re-equip K6..K10 20 ladies (kingdom_6_lady_1..20) with faction-matched RP/DD attire (keep skin=1 & tf_female!)
    lady_inv_map = {
        # K6 Dark Mech Dominion
        1:  "[itm_dd_dark_rose_dress, itm_rp_drkmchfem_a, itm_rp_shadboots]",
        2:  "[itm_rp_drkmch_fem_arm, itm_rp_venus_head, itm_rp_chain_boots]",
        3:  "[itm_rp_space_leather_fem, itm_rp_black_beehive, itm_rp_shadboots]",
        4:  "[itm_dd_dark_rose_dress, itm_rp_katusen, itm_rp_chain_boots]",
        # K7 Kingdom of The Funguian
        5:  "[itm_rp_vnsfly_body, itm_rp_mushroom_red_three, itm_rp_red_fungu_boots]",
        6:  "[itm_rp_westrn_dress_c, itm_rp_mushroom_green_three, itm_rp_red_fungu_boots]",
        7:  "[itm_rp_vnsfly_body, itm_rp_mushroom_three, itm_rp_red_fungu_boots]",
        8:  "[itm_rp_westrn_dress_b, itm_rp_mushroom_red, itm_rp_red_fungu_boots]",
        # K8 The Ancestral Khanate
        9:  "[itm_rp_westrn_dress_a, itm_rp_ancest_hd_b, itm_rp_cowboy_boots]",
        10: "[itm_rp_westrn_dress_c, itm_rp_hem_hair_alien_one, itm_rp_cowboy_boots]",
        11: "[itm_rp_tribal_mart_outfit, itm_rp_ancest_hd_c, itm_rp_cowboy_boots]",
        12: "[itm_rp_westrn_dress_a, itm_rp_yuki, itm_rp_cowboy_boots]",
        # K9 The Space Federation
        13: "[itm_rp_space_fem_whit, itm_rp_hem_hair_alien_two, itm_rp_enviro_boots]",
        14: "[itm_rp_space_fem_oran, itm_rp_hem_hair_two, itm_rp_enviro_boots]",
        15: "[itm_rp_space_fem_jak_white, itm_rp_hem_hair_alien_three, itm_rp_enviro_boots]",
        16: "[itm_rp_space_fem_blak, itm_rp_captain_hat_two, itm_rp_enviro_boots]",
        # K10 The Termite Colony
        17: "[itm_rp_termite_arm, itm_rp_termite_a, itm_rp_termite_feet]",
        18: "[itm_rp_tribal_mart_outfit, itm_rp_termite_b, itm_rp_termite_feet]",
        19: "[itm_rp_westrn_dress_b, itm_rp_termite_a, itm_rp_termite_feet]",
        20: "[itm_rp_termite_arm, itm_rp_venus_head, itm_rp_termite_feet]",
    }
    for idx, new_inv in lady_inv_map.items():
        pat_lady = re.compile(rf'(?m)^(  \["kingdom_6_lady_{idx}",[^\n]*?fac_kingdom_\d+,\s*)\[[^\]]*\]([^\n]*)$')
        m_lady = pat_lady.search(mt_txt)
        assert m_lady, f"Could not patch inventory for kingdom_6_lady_{idx}"
        mt_txt = mt_txt[:m_lady.start()] + m_lady.group(1) + new_inv + m_lady.group(2) + mt_txt[m_lady.end():]

    # 6. Re-equip 45 static town NPCs across K6..K10 capitals (town_19..23 x 9 roles)
    # Male NPCs get RP_ALIEN_SKIN (skin=2); female NPCs keep tf_female (skin=1, with +6 RP alien female faces).
    town_rp_gear = {
        19: {  # K6 Dark Mech Dominion
            "m_noble": "[itm_rp_dark_mech_noble, itm_rp_drk_mech_mouth, itm_rp_chain_boots]",
            "m_trade": "[itm_rp_space_leather_male, itm_rp_gas_mask, itm_rp_shadboots]",
            "m_craft": "[itm_rp_space_male_outfit_blak, itm_rp_mech_hood, itm_rp_chain_boots]",
            "f_trade": "[itm_rp_space_leather_fem, itm_rp_drkmchfem_a, itm_rp_shadboots]",
        },
        20: {  # K7 Kingdom of The Funguian
            "m_noble": "[itm_rp_brwn_gwn, itm_rp_mushroom_two_head_red, itm_rp_red_fungu_boots]",
            "m_trade": "[itm_rp_merc_padded, itm_rp_mushroom_one, itm_rp_red_fungu_boots]",
            "m_craft": "[itm_rp_poncho_a, itm_rp_mushroom_green, itm_rp_red_fungu_boots]",
            "f_trade": "[itm_rp_vnsfly_body, itm_rp_mushroom_red_three, itm_rp_red_fungu_boots]",
        },
        21: {  # K8 The Ancestral Khanate
            "m_noble": "[itm_rp_chief_armor, itm_rp_ancest_chief_hd, itm_rp_cowboy_boots]",
            "m_trade": "[itm_rp_bufskin_jak, itm_rp_ancest_hd_a, itm_rp_cowboy_boots]",
            "m_craft": "[itm_rp_ancest_war_fit, itm_rp_ancest_hd_b, itm_rp_cowboy_boots]",
            "f_trade": "[itm_rp_westrn_dress_a, itm_rp_ancest_hd_c, itm_rp_cowboy_boots]",
        },
        22: {  # K9 The Space Federation
            "m_noble": "[itm_rp_white_envosuit, itm_rp_trop_comhelm, itm_rp_enviro_boots]",
            "m_trade": "[itm_rp_space_male_outfit_grey, itm_rp_space_helm, itm_rp_enviro_boots]",
            "m_craft": "[itm_rp_space_male_outfit_tan, itm_rp_space_helm, itm_rp_enviro_boots]",
            "f_trade": "[itm_rp_space_fem_whit, itm_rp_hem_hair_alien_two, itm_rp_enviro_boots]",
        },
        23: {  # K10 The Termite Colony
            "m_noble": "[itm_rp_termite_arm_hvy, itm_rp_termite_c, itm_rp_termite_feet]",
            "m_trade": "[itm_rp_termite_arm, itm_rp_termite_b, itm_rp_termite_feet]",
            "m_craft": "[itm_rp_tribal_mart_outfit, itm_rp_termite_a, itm_rp_termite_feet]",
            "f_trade": "[itm_rp_termite_arm, itm_rp_termite_a, itm_rp_termite_feet]",
        },
    }
    role_gear_key = {
        "mayor": "m_noble",
        "seneschal": "m_noble",
        "arena_master": "m_noble",
        "armorer": "m_trade",
        "weaponsmith": "m_trade",
        "merchant": "m_trade",
        "horse_merchant": "m_trade",
        "tavernkeeper": "m_craft",
        "master_craftsman": "m_craft",
    }
    for t_num in range(19, 24):
        for sfx, _, _ in town_npc_suffixes:
            tid = f"town_{t_num}_{sfx}"
            pat_tnpc = re.compile(
                rf'(?m)^(  \["{tid}",\s*"[^"]*",\s*"[^"]*",\s*)([^,]+)(,[^\n]*?fac_(?:commoners|neutral),\s*)\[[^\]]*\]([^\n]*)$'
            )
            m_tnpc = pat_tnpc.search(mt_txt)
            assert m_tnpc, f"Could not patch town NPC {tid} in module_troops.py"
            flags_str = m_tnpc.group(2)
            is_female = "tf_female" in flags_str
            if not is_female and f"|{RP_ALIEN_SKIN}" not in flags_str:
                flags_str = f"{flags_str.rstrip()}|{RP_ALIEN_SKIN}"
            gkey = "f_trade" if is_female else role_gear_key[sfx]
            new_inv = town_rp_gear[t_num][gkey]
            mt_txt = (
                mt_txt[:m_tnpc.start()]
                + m_tnpc.group(1) + flags_str + m_tnpc.group(3) + new_inv + m_tnpc.group(4)
                + mt_txt[m_tnpc.end():]
            )

    _write(mt_path, mt_txt)

    # --- B. Update merged_ext_troops.py ---
    # 1) Switch rp_k2..k5 troop factions from fac_outlaws -> fac_kingdom_7..10
    # 2) Remove non-hero fake commanders rp_k2_lord..rp_k5_lord
    # 3) Add 16 auxiliary troops (messenger/deserter/prison_guard/castle_guard) for K7..K10
    # 4) Update TROOP_OVERRIDES for knight_6_5..20 to RP K2..K5 lord equipment & K8/K9 custom names
    ext_path = os.path.join(ms_dir, "merged_ext_troops.py")
    ext_txt = _read(ext_path)

    # Switch factions & strip fake commanders in INVADER_TROOPS
    k_fac_map = {
        "rp_k2_": "fac_kingdom_7",
        "rp_k3_": "fac_kingdom_8",
        "rp_k4_": "fac_kingdom_9",
        "rp_k5_": "fac_kingdom_10",
    }
    new_lines = []
    for line in ext_txt.splitlines():
        stripped = line.strip()
        if any(stripped.startswith(f"['rp_k{k}_lord',") for k in (2, 3, 4, 5)):
            continue
        for pfx, fac in k_fac_map.items():
            if stripped.startswith(f"['{pfx}"):
                line = line.replace(", fac_outlaws, ", f", {fac}, ", 1)
                break
        new_lines.append(line)
    ext_txt = "\n".join(new_lines) + "\n"

    # Append 16 auxiliary troops (messenger, deserter, prison_guard, castle_guard for K7..K10)
    if "'rp_k2_vaegir_messenger'" not in ext_txt:
        aux_specs = [
            ("k2", "vaegir_", "fac_kingdom_7"),
            ("k3", "khergit_", "fac_kingdom_8"),
            ("k4", "nord_", "fac_kingdom_9"),
            ("k5", "rhodok_", "fac_kingdom_10"),
        ]
        aux_lines = []
        for k_tag, src_pfx, kingdom_fac in aux_specs:
            for role in ("messenger", "deserter", "prison_guard", "castle_guard"):
                src_id = f"{src_pfx}{role}"
                new_id = f"rp_{k_tag}_{src_id}"
                src_t = rp_by_id[src_id]
                inv = _map_inv(src_t["inv"], rp_idx_map)
                fac_expr = "fac_deserters" if role == "deserter" else kingdom_fac
                alien_flags = ((src_t["flags"] & ~TF_HERO_BIT) & ~0xF) | RP_ALIEN_SKIN
                aux_lines.append("  " + _format_troop_py(new_id, src_t, fac_expr, inv, flags_override=alien_flags) + ",")
        # Insert right before the closing "]" of INVADER_TROOPS
        m_inv_end = re.search(r'(?m)^\]\n\nTROOP_OVERRIDES = \{', ext_txt)
        assert m_inv_end, "Could not locate end of INVADER_TROOPS in merged_ext_troops.py"
        ext_txt = ext_txt[:m_inv_end.start()] + "\n".join(aux_lines) + "\n" + ext_txt[m_inv_end.start():]

    # Update TROOP_OVERRIDES for knight_6_5..20 -> RP K2..K5 lords (4 per kingdom)
    lord_remap = [
        # K7 Funguian (knight_6_5..8 <- RP knight_2_1..4, keep unique names with Lord title)
        (5, "knight_2_1", "Lord Mundhalir", "Mundhalir"),
        (6, "knight_2_2", "Lord Ghanawa", "Ghanawa"),
        (7, "knight_2_3", "Lord Nuam", "Nuam"),
        (8, "knight_2_4", "Lord Dhiyul", "Dhiyul"),
        # K8 Ancestral Khanate (knight_6_9..12 <- RP knight_3_1..4, use RP K3 names)
        (9, "knight_3_1", None, None),
        (10, "knight_3_2", None, None),
        (11, "knight_3_3", None, None),
        (12, "knight_3_4", None, None),
        # K9 Space Federation (knight_6_13..16 <- RP knight_4_1..4, use RP K4 names)
        (13, "knight_4_1", None, None),
        (14, "knight_4_2", None, None),
        (15, "knight_4_3", None, None),
        (16, "knight_4_4", None, None),
        # K10 Termite Colony (knight_6_17..20 <- RP knight_5_1..4, keep unique names with Overlord title)
        (17, "knight_5_1", "Overlord Raddoun", "Raddoun"),
        (18, "knight_5_2", "Overlord Tilimsan", "Tilimsan"),
        (19, "knight_5_3", "Overlord Dhashwal", "Dhashwal"),
        (20, "knight_5_4", "Overlord Biliya", "Biliya"),
    ]
    for k6_num, rp_lord_id, force_name, force_plural in lord_remap:
        rp_l = rp_by_id[rp_lord_id]
        base_l = base_by_id.get(rp_lord_id)
        if force_name is not None:
            nm, pl = force_name, force_plural
        elif base_l is not None and rp_l["name"] != base_l["name"]:
            nm = rp_l["name"].replace("_", " ")
            pl = nm.split(" ", 1)[1] if " " in nm else nm
        else:
            nm, pl = None, None
        inv_str = "[" + ", ".join(_map_inv(rp_l["inv"], rp_idx_map)) + "]"
        new_entry = (
            f"  'knight_6_{k6_num}': {{"
            f"'name': {nm!r}, 'plural': {pl!r}, 'flags': None, 'inv': {inv_str}, "
            f"'attrib': None, 'wp': None, 'skills': None, 'f1': None, 'f2': None, 'keep_hero_flags': True}},"
        )
        pat_ov = re.compile(rf"(?m)^  'knight_6_{k6_num}': \{{[^\n]+\}},$")
        m_ov = pat_ov.search(ext_txt)
        assert m_ov, f"Could not find 'knight_6_{k6_num}' in TROOP_OVERRIDES"
        ext_txt = ext_txt[:m_ov.start()] + new_entry + ext_txt[m_ov.end():]

    _write(ext_path, ext_txt)


# ---------------------------------------------------------------------------
# 6. module_party_templates.py, module_triggers.py, module_simple_triggers.py
# ---------------------------------------------------------------------------

def patch_templates_and_triggers(ms_dir):
    # A. module_party_templates.py: +12 kingdom_7..10 reinforcements, remove 4 promoted outlaw armies
    mpt_path = os.path.join(ms_dir, "module_party_templates.py")
    txt = _read(mpt_path)
    if '"kingdom_7_reinforcements_a"' not in txt:
        k6c_anchor = '  ("kingdom_6_reinforcements_c", "{!}kingdom_6_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_sarranid_horseman,3,5)]),'
        reinf_add = (
            k6c_anchor + "\n\n"
            '  ("kingdom_7_reinforcements_a", "{!}kingdom_7_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k2_vaegir_recruit,5,10),(trp_rp_k2_vaegir_footman,2,4)]),\n'
            '  ("kingdom_7_reinforcements_b", "{!}kingdom_7_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k2_vaegir_veteran,2,4),(trp_rp_k2_vaegir_skirmisher,2,4),(trp_rp_k2_vaegir_archer,1,3)]),\n'
            '  ("kingdom_7_reinforcements_c", "{!}kingdom_7_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k2_vaegir_horseman,2,3),(trp_rp_k2_vaegir_guard,1,2),(trp_rp_k2_vaegir_knight,1,2)]),\n\n'
            '  ("kingdom_8_reinforcements_a", "{!}kingdom_8_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k3_khergit_tribesman,4,7),(trp_rp_k3_khergit_skirmisher,4,8)]),\n'
            '  ("kingdom_8_reinforcements_b", "{!}kingdom_8_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k3_khergit_horseman,2,4),(trp_rp_k3_khergit_horse_archer,2,4),(trp_rp_k3_khergit_skirmisher,1,2)]),\n'
            '  ("kingdom_8_reinforcements_c", "{!}kingdom_8_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k3_khergit_lancer,2,4),(trp_rp_k3_khergit_veteran_horse_archer,2,3)]),\n\n'
            '  ("kingdom_9_reinforcements_a", "{!}kingdom_9_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k4_nord_recruit,4,8),(trp_rp_k4_nord_footman,3,6)]),\n'
            '  ("kingdom_9_reinforcements_b", "{!}kingdom_9_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k4_nord_trained_footman,2,4),(trp_rp_k4_nord_huntsman,2,4),(trp_rp_k4_nord_archer,2,3)]),\n'
            '  ("kingdom_9_reinforcements_c", "{!}kingdom_9_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k4_nord_warrior,2,4),(trp_rp_k4_nord_veteran,1,3),(trp_rp_k4_nord_veteran_archer,1,2)]),\n\n'
            '  ("kingdom_10_reinforcements_a", "{!}kingdom_10_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k5_rhodok_tribesman,5,10),(trp_rp_k5_rhodok_spearman,2,4)]),\n'
            '  ("kingdom_10_reinforcements_b", "{!}kingdom_10_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k5_rhodok_trained_spearman,2,4),(trp_rp_k5_rhodok_crossbowman,2,4),(trp_rp_k5_rhodok_trained_crossbowman,1,3)]),\n'
            '  ("kingdom_10_reinforcements_c", "{!}kingdom_10_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k5_rhodok_veteran_spearman,2,3),(trp_rp_k5_rhodok_sergeant,1,2),(trp_rp_k5_rhodok_sharpshooter,1,2)]),'
        )
        txt = _replace_once(txt, k6c_anchor, reinf_add, "party_templates kingdom_7..10 reinforcements")

    # Remove the 4 promoted RP kingdom outlaw templates
    removed_pts = (
        "rp_funguian_raiders",
        "rp_ancestral_horde",
        "rp_space_federation_patrol",
        "rp_termite_swarm",
    )
    txt = "\n".join(
        line for line in txt.splitlines()
        if not any(f'("{pt}",' in line for pt in removed_pts)
    ) + "\n"
    _write(mpt_path, txt)

    # Helper to strip spawn blocks for the 4 removed templates from triggers / simple_triggers
    def _strip_pt_spawn_blocks(src_txt):
        for pt in removed_pts:
            pat = re.compile(
                rf'     \(try_begin\),\n'
                rf'       \(store_num_parties_of_template, ":num_parties", "pt_{pt}"\),\n'
                rf'.*?     \(try_end\),\n',
                re.DOTALL,
            )
            src_txt = pat.sub("", src_txt)
        return src_txt

    # B. module_triggers.py: p_town_22 -> p_town_23 & strip 4 promoted spawner blocks
    mtr_path = os.path.join(ms_dir, "module_triggers.py")
    tr_txt = _read(mtr_path)
    tr_txt = tr_txt.replace(
        '(store_add, ":p_town_22_plus_one", "p_town_22", 1),',
        '(store_add, ":p_town_22_plus_one", "p_town_23", 1),',
    )
    tr_txt = _strip_pt_spawn_blocks(tr_txt)
    _write(mtr_path, tr_txt)

    # C. module_simple_triggers.py: strip 4 promoted spawner blocks
    mst_path = os.path.join(ms_dir, "module_simple_triggers.py")
    st_txt = _read(mst_path)
    st_txt = _strip_pt_spawn_blocks(st_txt)
    _write(mst_path, st_txt)


# ---------------------------------------------------------------------------
# 7. module_scripts.py & module_dialogs.py
# ---------------------------------------------------------------------------

def patch_scripts_and_dialogs(ms_dir):
    sp = os.path.join(ms_dir, "module_scripts.py")
    txt = _read(sp)

    # 7.1 Cultures tier 1..5
    if '"fac_culture_7"' not in txt:
        c6_tiers_anchor = '      (faction_set_slot, "fac_culture_6", slot_faction_tier_5_troop, "trp_sarranid_mamluke"),'
        c_tiers_add = (
            c6_tiers_anchor + "\n\n"
            '      (faction_set_slot, "fac_culture_7", slot_faction_tier_1_troop, "trp_rp_k2_vaegir_recruit"),\n'
            '      (faction_set_slot, "fac_culture_7", slot_faction_tier_2_troop, "trp_rp_k2_vaegir_footman"),\n'
            '      (faction_set_slot, "fac_culture_7", slot_faction_tier_3_troop, "trp_rp_k2_vaegir_veteran"),\n'
            '      (faction_set_slot, "fac_culture_7", slot_faction_tier_4_troop, "trp_rp_k2_vaegir_infantry"),\n'
            '      (faction_set_slot, "fac_culture_7", slot_faction_tier_5_troop, "trp_rp_k2_vaegir_knight"),\n\n'
            '      (faction_set_slot, "fac_culture_8", slot_faction_tier_1_troop, "trp_rp_k3_khergit_tribesman"),\n'
            '      (faction_set_slot, "fac_culture_8", slot_faction_tier_2_troop, "trp_rp_k3_khergit_skirmisher"),\n'
            '      (faction_set_slot, "fac_culture_8", slot_faction_tier_3_troop, "trp_rp_k3_khergit_horseman"),\n'
            '      (faction_set_slot, "fac_culture_8", slot_faction_tier_4_troop, "trp_rp_k3_khergit_horse_archer"),\n'
            '      (faction_set_slot, "fac_culture_8", slot_faction_tier_5_troop, "trp_rp_k3_khergit_lancer"),\n\n'
            '      (faction_set_slot, "fac_culture_9", slot_faction_tier_1_troop, "trp_rp_k4_nord_recruit"),\n'
            '      (faction_set_slot, "fac_culture_9", slot_faction_tier_2_troop, "trp_rp_k4_nord_footman"),\n'
            '      (faction_set_slot, "fac_culture_9", slot_faction_tier_3_troop, "trp_rp_k4_nord_trained_footman"),\n'
            '      (faction_set_slot, "fac_culture_9", slot_faction_tier_4_troop, "trp_rp_k4_nord_warrior"),\n'
            '      (faction_set_slot, "fac_culture_9", slot_faction_tier_5_troop, "trp_rp_k4_nord_veteran"),\n\n'
            '      (faction_set_slot, "fac_culture_10", slot_faction_tier_1_troop, "trp_rp_k5_rhodok_tribesman"),\n'
            '      (faction_set_slot, "fac_culture_10", slot_faction_tier_2_troop, "trp_rp_k5_rhodok_spearman"),\n'
            '      (faction_set_slot, "fac_culture_10", slot_faction_tier_3_troop, "trp_rp_k5_rhodok_trained_spearman"),\n'
            '      (faction_set_slot, "fac_culture_10", slot_faction_tier_4_troop, "trp_rp_k5_rhodok_veteran_spearman"),\n'
            '      (faction_set_slot, "fac_culture_10", slot_faction_tier_5_troop, "trp_rp_k5_rhodok_sergeant"),'
        )
        txt = _replace_once(txt, c6_tiers_anchor, c_tiers_add, "scripts culture_7..10 tiers")

        # Walkers & spies for culture_6..10 -> faction-specific RP alien citizens (rp_k6..k10_walker_m/f)
        c6_walk_old = (
            '      (faction_set_slot, "fac_culture_6", slot_faction_town_walker_male_troop, "trp_sarranid_townsman"),\n'
            '      (faction_set_slot, "fac_culture_6", slot_faction_town_walker_female_troop, "trp_sarranid_townswoman"),\n'
            '      (faction_set_slot, "fac_culture_6", slot_faction_village_walker_male_troop, "trp_sarranid_townsman"),\n'
            '      (faction_set_slot, "fac_culture_6", slot_faction_village_walker_female_troop, "trp_sarranid_townswoman"),\n'
            '      (faction_set_slot, "fac_culture_6", slot_faction_town_spy_male_troop, "trp_spy_walker_1"),\n'
            '      (faction_set_slot, "fac_culture_6", slot_faction_town_spy_female_troop, "trp_spy_walker_2"),'
        )
        walk_blocks = []
        for ck in (6, 7, 8, 9, 10):
            walk_blocks.append(
                f'      (faction_set_slot, "fac_culture_{ck}", slot_faction_town_walker_male_troop, "trp_rp_k{ck}_walker_m"),\n'
                f'      (faction_set_slot, "fac_culture_{ck}", slot_faction_town_walker_female_troop, "trp_rp_k{ck}_walker_f"),\n'
                f'      (faction_set_slot, "fac_culture_{ck}", slot_faction_village_walker_male_troop, "trp_rp_k{ck}_walker_m"),\n'
                f'      (faction_set_slot, "fac_culture_{ck}", slot_faction_village_walker_female_troop, "trp_rp_k{ck}_walker_f"),\n'
                f'      (faction_set_slot, "fac_culture_{ck}", slot_faction_town_spy_male_troop, "trp_rp_k{ck}_walker_m"),\n'
                f'      (faction_set_slot, "fac_culture_{ck}", slot_faction_town_spy_female_troop, "trp_rp_k{ck}_walker_f"),'
            )
        txt = _replace_once(txt, c6_walk_old, "\n\n".join(walk_blocks), "scripts culture_6..10 alien walkers")

    # 7.2 Faction culture / leader / renown
    if '"fac_kingdom_7",  slot_faction_culture' not in txt:
        k6_fac_anchor = (
            '      (faction_set_slot, "fac_kingdom_6",  slot_faction_culture, "fac_culture_6"),\n'
            '      (faction_set_slot, "fac_kingdom_6",  slot_faction_leader, "trp_kingdom_6_lord"),\n'
            '\t  (troop_set_slot, "trp_kingdom_6_lord", slot_troop_renown, 1200),'
        )
        k_fac_new = (
            '      (faction_set_slot, "fac_kingdom_6",  slot_faction_culture, "fac_culture_6"),\n'
            '      (faction_set_slot, "fac_kingdom_6",  slot_faction_leader, "trp_kingdom_6_lord"),\n'
            '\t  (troop_set_slot, "trp_kingdom_6_lord", slot_troop_renown, 1450),\n\n'
            '      (faction_set_slot, "fac_kingdom_7",  slot_faction_culture, "fac_culture_7"),\n'
            '      (faction_set_slot, "fac_kingdom_7",  slot_faction_leader, "trp_kingdom_7_lord"),\n'
            '\t  (troop_set_slot, "trp_kingdom_7_lord", slot_troop_renown, 1450),\n\n'
            '      (faction_set_slot, "fac_kingdom_8",  slot_faction_culture, "fac_culture_8"),\n'
            '      (faction_set_slot, "fac_kingdom_8",  slot_faction_leader, "trp_kingdom_8_lord"),\n'
            '\t  (troop_set_slot, "trp_kingdom_8_lord", slot_troop_renown, 1450),\n\n'
            '      (faction_set_slot, "fac_kingdom_9",  slot_faction_culture, "fac_culture_9"),\n'
            '      (faction_set_slot, "fac_kingdom_9",  slot_faction_leader, "trp_kingdom_9_lord"),\n'
            '\t  (troop_set_slot, "trp_kingdom_9_lord", slot_troop_renown, 1450),\n\n'
            '      (faction_set_slot, "fac_kingdom_10", slot_faction_culture, "fac_culture_10"),\n'
            '      (faction_set_slot, "fac_kingdom_10", slot_faction_leader, "trp_kingdom_10_lord"),\n'
            '\t  (troop_set_slot, "trp_kingdom_10_lord", slot_troop_renown, 1450),'
        )
        txt = _replace_once(txt, k6_fac_anchor, k_fac_new, "scripts kingdom_7..10 culture/leader")

    # 7.3 King banners (both occurrences: game_start L397 and L1099)
    banner_anchor = '      (faction_set_slot, "fac_kingdom_6", slot_faction_banner, "mesh_banner_kingdom_e"),'
    banner_add = (
        banner_anchor + "\n"
        '      (faction_set_slot, "fac_kingdom_7", slot_faction_banner, "mesh_banner_g07"),\n'
        '      (faction_set_slot, "fac_kingdom_8", slot_faction_banner, "mesh_banner_g08"),\n'
        '      (faction_set_slot, "fac_kingdom_9", slot_faction_banner, "mesh_banner_g09"),\n'
        '      (faction_set_slot, "fac_kingdom_10", slot_faction_banner, "mesh_banner_g10"),'
    )
    if '"fac_kingdom_7", slot_faction_banner' not in txt:
        assert txt.count(banner_anchor) == 2, f"Expected 2 banner anchors, got {txt.count(banner_anchor)}"
        txt = txt.replace(banner_anchor, banner_add)

    # 7.4 Sarranid banner pool covers K6..K10 + renown boost for K6..K10 kings/lords
    old_sar_banner = '          (eq, ":kingdom_hero_faction", "fac_kingdom_6"), #Sarranid Sultanate'
    new_sar_banner = '          (is_between, ":kingdom_hero_faction", "fac_kingdom_6", "fac_kingdoms_end"), #Sarranid/RP K6..K10'
    if old_sar_banner in txt:
        txt = _replace_once(txt, old_sar_banner, new_sar_banner, "scripts sarranid banner pool")

    old_renown_set = '        (troop_set_slot, ":kingdom_hero", slot_troop_renown, ":renown"),'
    new_renown_set = (
        '        (try_begin),\n'
        '          (is_between, ":kingdom_hero_faction", "fac_kingdom_6", "fac_kingdoms_end"),\n'
        '          (val_add, ":renown", 250),\n'
        '        (try_end),\n'
        '        (troop_set_slot, ":kingdom_hero", slot_troop_renown, ":renown"),'
    )
    if '(val_add, ":renown", 250),' not in txt:
        txt = _replace_once(txt, old_renown_set, new_renown_set, "scripts K6..K10 renown boost")

    # 7.5 Geographic center distribution (5 towns + 8 castles -> K6..K10, zero enclaves; K1..K5 untouched)
    old_towns = (
        '\t  (call_script, "script_give_center_to_faction_aux", "p_town_19", "fac_kingdom_6"),\n'
        '\t  (call_script, "script_give_center_to_faction_aux", "p_town_20", "fac_kingdom_6"),\n'
        '\t  (call_script, "script_give_center_to_faction_aux", "p_town_21", "fac_kingdom_6"),\n'
        '\t  (call_script, "script_give_center_to_faction_aux", "p_town_22", "fac_kingdom_6"),'
    )
    new_towns = (
        '\t  (call_script, "script_give_center_to_faction_aux", "p_town_19", "fac_kingdom_6"),\n'
        '\t  (call_script, "script_give_center_to_faction_aux", "p_town_20", "fac_kingdom_7"),\n'
        '\t  (call_script, "script_give_center_to_faction_aux", "p_town_21", "fac_kingdom_8"),\n'
        '\t  (call_script, "script_give_center_to_faction_aux", "p_town_22", "fac_kingdom_9"),\n'
        '\t  (call_script, "script_give_center_to_faction_aux", "p_town_23", "fac_kingdom_10"),'
    )
    if '"p_town_23", "fac_kingdom_10"' not in txt:
        txt = _replace_once(txt, old_towns, new_towns, "scripts give towns 19..23 to K6..K10")

    old_castles = (
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_41", "fac_kingdom_6"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_42", "fac_kingdom_6"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_43", "fac_kingdom_6"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_44", "fac_kingdom_6"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_45", "fac_kingdom_6"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_46", "fac_kingdom_6"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_47", "fac_kingdom_6"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_48", "fac_kingdom_6"),'
    )
    new_castles = (
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_41", "fac_kingdom_7"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_42", "fac_kingdom_7"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_43", "fac_kingdom_9"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_44", "fac_kingdom_8"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_45", "fac_kingdom_6"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_46", "fac_kingdom_6"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_47", "fac_kingdom_10"),\n'
        '      (call_script, "script_give_center_to_faction_aux", "p_castle_48", "fac_kingdom_8"),'
    )
    if '"p_castle_47", "fac_kingdom_10"' not in txt:
        txt = _replace_once(txt, old_castles, new_castles, "scripts give castles 41..48 to K6..K10")

    old_lords_towns = (
        '      (call_script, "script_give_center_to_lord", "p_town_19", "trp_kingdom_6_lord", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_town_20", "trp_knight_6_1", 0), \n'
        '      (call_script, "script_give_center_to_lord", "p_town_21", "trp_knight_6_2", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_town_22", "trp_knight_6_3", 0),\t  '
    )
    new_lords_towns = (
        '      (call_script, "script_give_center_to_lord", "p_town_19", "trp_kingdom_6_lord", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_town_20", "trp_kingdom_7_lord", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_town_21", "trp_kingdom_8_lord", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_town_22", "trp_kingdom_9_lord", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_town_23", "trp_kingdom_10_lord", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_castle_45", "trp_knight_6_1", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_castle_46", "trp_knight_6_2", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_castle_41", "trp_knight_6_5", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_castle_42", "trp_knight_6_6", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_castle_44", "trp_knight_6_9", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_castle_48", "trp_knight_6_10", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_castle_43", "trp_knight_6_13", 0),\n'
        '      (call_script, "script_give_center_to_lord", "p_castle_47", "trp_knight_6_17", 0),'
    )
    if '"p_town_23", "trp_kingdom_10_lord"' not in txt:
        txt = _replace_once(txt, old_lords_towns, new_lords_towns, "scripts assign capitals & castles to K6..K10")

    # 7.6 Adjectives
    if '"str_kingdom_7_adjective"' not in txt:
        adj_anchor = '\t  (faction_set_slot, "fac_kingdom_6", slot_faction_adjective, "str_kingdom_6_adjective"),'
        adj_add = (
            adj_anchor + "\n"
            '\t  (faction_set_slot, "fac_kingdom_7", slot_faction_adjective, "str_kingdom_7_adjective"),\n'
            '\t  (faction_set_slot, "fac_kingdom_8", slot_faction_adjective, "str_kingdom_8_adjective"),\n'
            '\t  (faction_set_slot, "fac_kingdom_9", slot_faction_adjective, "str_kingdom_9_adjective"),\n'
            '\t  (faction_set_slot, "fac_kingdom_10", slot_faction_adjective, "str_kingdom_10_adjective"),'
        )
        txt = _replace_once(txt, adj_anchor, adj_add, "scripts kingdom_7..10 adjectives")

    # 7.7 initialize_aristocracy: 0-overflow 5x4 Ratio A for trp_knight_6_1..trp_kingdom_1_pretender
    old_arist_seed = (
        '\t\t(else_try),\n'
        '\t\t\t(is_between, ":cur_troop", "trp_knight_6_1", "trp_kingdom_1_pretender"),\n'
        '\t\t\t(store_sub, ":npc_seed", ":cur_troop", "trp_knight_6_1"),\n'
        '\t\t\t(assign, ":ancestor_seed", 31),'
    )
    new_arist_seed = (
        '\t\t(else_try),\n'
        '\t\t\t(is_between, ":cur_troop", "trp_knight_6_1", "trp_kingdom_1_pretender"),\n'
        '\t\t\t(store_sub, ":sarranid_idx", ":cur_troop", "trp_knight_6_1"),\n'
        '\t\t\t(store_div, ":sub_kingdom", ":sarranid_idx", 4),\n'
        '\t\t\t(store_mod, ":npc_seed", ":sarranid_idx", 4),\n'
        '\t\t\t(store_mul, ":ancestor_seed", ":sub_kingdom", 6),\n'
        '\t\t\t(val_add, ":ancestor_seed", 31),'
    )
    if '":sarranid_idx"' not in txt:
        txt = _replace_once(txt, old_arist_seed, new_arist_seed, "scripts initialize_aristocracy seed")

        # Update the 3 branch conditions so K1..K5 stay (0..7 / 8..11 / 12..19) while K6..K10 use (0 / 1..2 / 3 with father=cur-3)
        old_b1 = '\t\t(try_begin),\n\t\t\t(lt, ":npc_seed", 8), #NPC seed is the order in the faction'
        new_b1 = (
            '\t\t(try_begin),\n'
            '\t\t\t(assign, ":is_married_father", 0),\n'
            '\t\t\t(assign, ":is_unmarried_older", 0),\n'
            '\t\t\t(assign, ":father_offset", 12),\n'
            '\t\t\t(try_begin),\n'
            '\t\t\t\t(lt, ":cur_troop", "trp_knight_6_1"),\n'
            '\t\t\t\t(try_begin),\n'
            '\t\t\t\t\t(lt, ":npc_seed", 8),\n'
            '\t\t\t\t\t(assign, ":is_married_father", 1),\n'
            '\t\t\t\t(else_try),\n'
            '\t\t\t\t\t(is_between, ":npc_seed", 8, 12),\n'
            '\t\t\t\t\t(assign, ":is_unmarried_older", 1),\n'
            '\t\t\t\t(try_end),\n'
            '\t\t\t(else_try),\n'
            '\t\t\t\t(assign, ":father_offset", 3),\n'
            '\t\t\t\t(try_begin),\n'
            '\t\t\t\t\t(eq, ":npc_seed", 0),\n'
            '\t\t\t\t\t(assign, ":is_married_father", 1),\n'
            '\t\t\t\t(else_try),\n'
            '\t\t\t\t\t(is_between, ":npc_seed", 1, 3),\n'
            '\t\t\t\t\t(assign, ":is_unmarried_older", 1),\n'
            '\t\t\t\t(try_end),\n'
            '\t\t\t(try_end),\n\n'
            '\t\t(try_begin),\n'
            '\t\t\t(eq, ":is_married_father", 1), #NPC seed is the order in the faction'
        )
        txt = _replace_once(txt, old_b1, new_b1, "scripts initialize_aristocracy branch1")

        old_b2 = '\t\t(else_try),\t#Older unmarried lords\n\t\t\t(is_between, ":npc_seed", 8, 12),'
        new_b2 = '\t\t(else_try),\t#Older unmarried lords\n\t\t\t(eq, ":is_unmarried_older", 1),'
        txt = _replace_once(txt, old_b2, new_b2, "scripts initialize_aristocracy branch2")

        old_b3 = '\t\t\t(store_sub, ":father", ":cur_troop", 12),'
        new_b3 = '\t\t\t(store_sub, ":father", ":cur_troop", ":father_offset"),'
        txt = _replace_once(txt, old_b3, new_b3, "scripts initialize_aristocracy father_offset")

    # 7.8 initialize_trade_routes: add p_town_23 routes
    if '"p_town_23", "p_town_19"' not in txt:
        tr_anchor = (
            '      (call_script, "script_set_trade_route_between_centers", "p_town_21", "p_town_22"), #Bariyye\n\n'
            '\t  #BARIYYE - 6 Routes\n'
            '      #Tulga, Halmar, Narra, Shariz, Durquba, Ahmerrad\n'
            '\t]),'
        )
        tr_new = (
            '      (call_script, "script_set_trade_route_between_centers", "p_town_21", "p_town_22"), #Bariyye\n\n'
            '\t  #BARIYYE - 6 Routes\n'
            '      #Tulga, Halmar, Narra, Shariz, Durquba, Ahmerrad\n\n'
            '\t  #MARS CITADEL (p_town_23) - 6 Routes\n'
            '      (call_script, "script_set_trade_route_between_centers", "p_town_23", "p_town_19"), #Shariz\n'
            '      (call_script, "script_set_trade_route_between_centers", "p_town_23", "p_town_20"), #Durquba\n'
            '      (call_script, "script_set_trade_route_between_centers", "p_town_23", "p_town_21"), #Ahmerrad\n'
            '      (call_script, "script_set_trade_route_between_centers", "p_town_23", "p_town_22"), #Bariyye\n'
            '      (call_script, "script_set_trade_route_between_centers", "p_town_23", "p_town_10"), #Tulga\n'
            '      (call_script, "script_set_trade_route_between_centers", "p_town_23", "p_town_18"), #Narra\n'
            '\t]),'
        )
        txt = _replace_once(txt, tr_anchor, tr_new, "scripts initialize_trade_routes town_23")

    # 7.9 initialize_faction_troop_types: add fac_culture_7..10
    if '"pt_kingdom_7_reinforcements_a"' not in txt:
        ftt_anchor = (
            '          (faction_set_slot, ":faction_no",  slot_faction_reinforcements_c, "pt_kingdom_6_reinforcements_c"),\n'
            '        (try_end),\n'
            '      (try_end),\n'
            '\t]),'
        )
        ftt_new = (
            '          (faction_set_slot, ":faction_no",  slot_faction_reinforcements_c, "pt_kingdom_6_reinforcements_c"),\n'
            '        (else_try),\n'
            '          (faction_slot_eq, ":faction_no", slot_faction_culture, "fac_culture_7"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_deserter_troop, "trp_rp_k2_vaegir_deserter"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_guard_troop, "trp_rp_k2_vaegir_guard"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_messenger_troop, "trp_rp_k2_vaegir_messenger"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_prison_guard_troop, "trp_rp_k2_vaegir_prison_guard"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_castle_guard_troop, "trp_rp_k2_vaegir_castle_guard"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_reinforcements_a, "pt_kingdom_7_reinforcements_a"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_reinforcements_b, "pt_kingdom_7_reinforcements_b"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_reinforcements_c, "pt_kingdom_7_reinforcements_c"),\n'
            '        (else_try),\n'
            '          (faction_slot_eq, ":faction_no", slot_faction_culture, "fac_culture_8"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_deserter_troop, "trp_rp_k3_khergit_deserter"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_guard_troop, "trp_rp_k3_khergit_horseman"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_messenger_troop, "trp_rp_k3_khergit_messenger"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_prison_guard_troop, "trp_rp_k3_khergit_prison_guard"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_castle_guard_troop, "trp_rp_k3_khergit_castle_guard"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_reinforcements_a, "pt_kingdom_8_reinforcements_a"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_reinforcements_b, "pt_kingdom_8_reinforcements_b"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_reinforcements_c, "pt_kingdom_8_reinforcements_c"),\n'
            '        (else_try),\n'
            '          (faction_slot_eq, ":faction_no", slot_faction_culture, "fac_culture_9"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_deserter_troop, "trp_rp_k4_nord_deserter"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_guard_troop, "trp_rp_k4_nord_warrior"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_messenger_troop, "trp_rp_k4_nord_messenger"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_prison_guard_troop, "trp_rp_k4_nord_prison_guard"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_castle_guard_troop, "trp_rp_k4_nord_castle_guard"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_reinforcements_a, "pt_kingdom_9_reinforcements_a"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_reinforcements_b, "pt_kingdom_9_reinforcements_b"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_reinforcements_c, "pt_kingdom_9_reinforcements_c"),\n'
            '        (else_try),\n'
            '          (faction_slot_eq, ":faction_no", slot_faction_culture, "fac_culture_10"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_deserter_troop, "trp_rp_k5_rhodok_deserter"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_guard_troop, "trp_rp_k5_rhodok_veteran_spearman"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_messenger_troop, "trp_rp_k5_rhodok_messenger"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_prison_guard_troop, "trp_rp_k5_rhodok_prison_guard"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_castle_guard_troop, "trp_rp_k5_rhodok_castle_guard"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_reinforcements_a, "pt_kingdom_10_reinforcements_a"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_reinforcements_b, "pt_kingdom_10_reinforcements_b"),\n'
            '          (faction_set_slot, ":faction_no", slot_faction_reinforcements_c, "pt_kingdom_10_reinforcements_c"),\n'
            '        (try_end),\n'
            '      (try_end),\n'
            '\t]),'
        )
        txt = _replace_once(txt, ftt_anchor, ftt_new, "scripts initialize_faction_troop_types K7..K10")

    # 7.10 initialize_town_arena_info: add p_town_23
    if '"p_town_23", slot_town_arena_melee_1_num_teams' not in txt:
        arena_anchor = '      (party_set_slot,"p_town_22", slot_town_arena_melee_3_team_size,   6),'
        arena_add = (
            arena_anchor + "\n\n"
            '      (party_set_slot,"p_town_23", slot_town_arena_melee_1_num_teams,   4),\n'
            '      (party_set_slot,"p_town_23", slot_town_arena_melee_1_team_size,   3),\n'
            '      (party_set_slot,"p_town_23", slot_town_arena_melee_2_num_teams,   3),\n'
            '      (party_set_slot,"p_town_23", slot_town_arena_melee_2_team_size,   4),\n'
            '      (party_set_slot,"p_town_23", slot_town_arena_melee_3_num_teams,   2),\n'
            '      (party_set_slot,"p_town_23", slot_town_arena_melee_3_team_size,   6),'
        )
        txt = _replace_once(txt, arena_anchor, arena_add, "scripts initialize_town_arena_info town_23")

    # 7.11 Caravan raid log: add K7..K10 branches
    if '"str_funguians"' not in txt:
        raid_anchor = (
            '\t\t\t(else_try),\t\n'
            '\t\t\t\t(eq, ":faction_object", "fac_kingdom_6"),\n'
            '\t\t\t\t(str_store_string, s39, "str_sarranids"),'
        )
        raid_add = (
            raid_anchor + "\n"
            '\t\t\t(else_try),\n'
            '\t\t\t\t(eq, ":faction_object", "fac_kingdom_7"),\n'
            '\t\t\t\t(str_store_string, s39, "str_funguians"),\n'
            '\t\t\t(else_try),\n'
            '\t\t\t\t(eq, ":faction_object", "fac_kingdom_8"),\n'
            '\t\t\t\t(str_store_string, s39, "str_ancestrals"),\n'
            '\t\t\t(else_try),\n'
            '\t\t\t\t(eq, ":faction_object", "fac_kingdom_9"),\n'
            '\t\t\t\t(str_store_string, s39, "str_space_federation"),\n'
            '\t\t\t(else_try),\n'
            '\t\t\t\t(eq, ":faction_object", "fac_kingdom_10"),\n'
            '\t\t\t\t(str_store_string, s39, "str_termites"),'
        )
        txt = _replace_once(txt, raid_anchor, raid_add, "scripts caravan raid log K7..K10")

    # 7.12 get_culture_with_faction_for_music: K6..K10 -> mtf_culture_6
    old_music = (
        '      (else_try),\n'
        '        (eq, ":faction_no", "fac_kingdom_6"),\n'
        '        (assign, ":result", mtf_culture_6),'
    )
    new_music = (
        '      (else_try),\n'
        '        (is_between, ":faction_no", "fac_kingdom_6", "fac_kingdoms_end"),\n'
        '        (assign, ":result", mtf_culture_6),'
    )
    if old_music in txt:
        txt = _replace_once(txt, old_music, new_music, "scripts music culture K6..K10")

    # 7.12b Custom Battle (game_quick_start) troop tree sync for K7..K10
    qb_anchor = (
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_1_infantry, "trp_sarranid_veteran_footman"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_2_infantry, "trp_sarranid_infantry"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_1_archer, "trp_sarranid_skirmisher"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_2_archer, "trp_sarranid_archer"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_1_cavalry, "trp_sarranid_horseman"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_2_cavalry, "trp_sarranid_mamluke"),'
    )
    qb_add = (
        qb_anchor + "\n"
        '      (faction_set_slot, "fac_kingdom_7", slot_faction_quick_battle_tier_1_infantry, "trp_rp_k2_vaegir_footman"),\n'
        '      (faction_set_slot, "fac_kingdom_7", slot_faction_quick_battle_tier_2_infantry, "trp_rp_k2_vaegir_infantry"),\n'
        '      (faction_set_slot, "fac_kingdom_7", slot_faction_quick_battle_tier_1_archer, "trp_rp_k2_vaegir_skirmisher"),\n'
        '      (faction_set_slot, "fac_kingdom_7", slot_faction_quick_battle_tier_2_archer, "trp_rp_k2_vaegir_archer"),\n'
        '      (faction_set_slot, "fac_kingdom_7", slot_faction_quick_battle_tier_1_cavalry, "trp_rp_k2_vaegir_horseman"),\n'
        '      (faction_set_slot, "fac_kingdom_7", slot_faction_quick_battle_tier_2_cavalry, "trp_rp_k2_vaegir_knight"),\n'
        '      (faction_set_slot, "fac_kingdom_8", slot_faction_quick_battle_tier_1_infantry, "trp_rp_k3_khergit_tribesman"),\n'
        '      (faction_set_slot, "fac_kingdom_8", slot_faction_quick_battle_tier_2_infantry, "trp_rp_k3_khergit_lancer"),\n'
        '      (faction_set_slot, "fac_kingdom_8", slot_faction_quick_battle_tier_1_archer, "trp_rp_k3_khergit_horse_archer"),\n'
        '      (faction_set_slot, "fac_kingdom_8", slot_faction_quick_battle_tier_2_archer, "trp_rp_k3_khergit_veteran_horse_archer"),\n'
        '      (faction_set_slot, "fac_kingdom_8", slot_faction_quick_battle_tier_1_cavalry, "trp_rp_k3_khergit_horseman"),\n'
        '      (faction_set_slot, "fac_kingdom_8", slot_faction_quick_battle_tier_2_cavalry, "trp_rp_k3_khergit_lancer"),\n'
        '      (faction_set_slot, "fac_kingdom_9", slot_faction_quick_battle_tier_1_infantry, "trp_rp_k4_nord_warrior"),\n'
        '      (faction_set_slot, "fac_kingdom_9", slot_faction_quick_battle_tier_2_infantry, "trp_rp_k4_nord_champion"),\n'
        '      (faction_set_slot, "fac_kingdom_9", slot_faction_quick_battle_tier_1_archer, "trp_rp_k4_nord_archer"),\n'
        '      (faction_set_slot, "fac_kingdom_9", slot_faction_quick_battle_tier_2_archer, "trp_rp_k4_nord_veteran_archer"),\n'
        '      (faction_set_slot, "fac_kingdom_9", slot_faction_quick_battle_tier_1_cavalry, "trp_rp_k4_nord_veteran"),\n'
        '      (faction_set_slot, "fac_kingdom_9", slot_faction_quick_battle_tier_2_cavalry, "trp_rp_k4_nord_champion"),\n'
        '      (faction_set_slot, "fac_kingdom_10", slot_faction_quick_battle_tier_1_infantry, "trp_rp_k5_rhodok_veteran_spearman"),\n'
        '      (faction_set_slot, "fac_kingdom_10", slot_faction_quick_battle_tier_2_infantry, "trp_rp_k5_rhodok_sergeant"),\n'
        '      (faction_set_slot, "fac_kingdom_10", slot_faction_quick_battle_tier_1_archer, "trp_rp_k5_rhodok_crossbowman"),\n'
        '      (faction_set_slot, "fac_kingdom_10", slot_faction_quick_battle_tier_2_archer, "trp_rp_k5_rhodok_sharpshooter"),\n'
        '      (faction_set_slot, "fac_kingdom_10", slot_faction_quick_battle_tier_1_cavalry, "trp_rp_k5_rhodok_veteran_spearman"),\n'
        '      (faction_set_slot, "fac_kingdom_10", slot_faction_quick_battle_tier_2_cavalry, "trp_rp_k5_rhodok_sergeant"),'
    )
    if '"fac_kingdom_7", slot_faction_quick_battle_tier_1_infantry' not in txt:
        txt = _replace_once(txt, qb_anchor, qb_add, "scripts quick_battle K7..K10")

    _write(sp, txt)

    # 7.13 module_dialogs.py: guard pretender > 0 for K7..K10
    dp = os.path.join(ms_dir, "module_dialogs.py")
    dtxt = _read(dp)
    old_dlg = '                            (troop_slot_ge, ":pretender", slot_troop_met, 1),'
    new_dlg = (
        '                            (gt, ":pretender", 0),\n'
        '                            (troop_slot_ge, ":pretender", slot_troop_met, 1),'
    )
    if '(gt, ":pretender", 0),' not in dtxt:
        dtxt = _replace_once(dtxt, old_dlg, new_dlg, "dialogs pretender guard")
        _write(dp, dtxt)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def _pregenerate_ids(ms_dir):
    """Pre-generate ID_*.py files in dependency order so build_module.sh succeeds on pass 1."""
    steps = [
        ("module_factions", "factions", "ID_factions.py", "fac"),
        ("module_scenes", "scenes", "ID_scenes.py", "scn"),
        ("module_strings", "strings", "ID_strings.py", "str"),
        ("module_meshes", "meshes", "ID_meshes.py", "mesh"),
        ("module_troops", "troops", "ID_troops.py", "trp"),
        ("module_party_templates", "party_templates", "ID_party_templates.py", "pt"),
        ("module_parties", "parties", "ID_parties.py", "p"),
    ]
    for mod_name, var_name, out_file, prefix in steps:
        code = (
            "import sys; sys.path.insert(0, '.'); "
            "from process_common import convert_to_identifier; "
            f"from {mod_name} import {var_name} as _arr; "
            f"f = open({out_file!r}, 'w'); "
            f"[f.write('{prefix}_%s = %d\\n' % (convert_to_identifier(_arr[i][0]), i)) for i in range(len(_arr))]; "
            "f.close()"
        )
        res = subprocess.run([sys.executable, "-c", code], cwd=ms_dir, capture_output=True, text=True)
        if res.returncode != 0:
            raise SystemExit(f"[expand_10_kingdoms] Failed to pre-generate {out_file}:\n{res.stdout}\n{res.stderr}")


def patch_presentations_and_lore(ms_dir):
    # Extend Custom Battle enemy preview tableau for K7..K10
    pp = os.path.join(ms_dir, "module_presentations.py")
    ptxt = _read(pp)
    if '"fac_kingdom_7"' not in ptxt:
        cb_anchor = (
            '        (eq, "$g_quick_battle_team_2_faction", "fac_kingdom_6"),\n'
            '        (assign, ":cur_troop", "trp_sarranid_mamluke"),'
        )
        cb_add = (
            cb_anchor + "\n"
            '      (else_try),\n'
            '        (eq, "$g_quick_battle_team_2_faction", "fac_kingdom_7"),\n'
            '        (assign, ":cur_troop", "trp_rp_k2_vaegir_knight"),\n'
            '      (else_try),\n'
            '        (eq, "$g_quick_battle_team_2_faction", "fac_kingdom_8"),\n'
            '        (assign, ":cur_troop", "trp_rp_k3_khergit_lancer"),\n'
            '      (else_try),\n'
            '        (eq, "$g_quick_battle_team_2_faction", "fac_kingdom_9"),\n'
            '        (assign, ":cur_troop", "trp_rp_k4_nord_champion"),\n'
            '      (else_try),\n'
            '        (eq, "$g_quick_battle_team_2_faction", "fac_kingdom_10"),\n'
            '        (assign, ":cur_troop", "trp_rp_k5_rhodok_sergeant"),'
        )
        if cb_anchor in ptxt:
            ptxt = _replace_once(ptxt, cb_anchor, cb_add, "presentations custom battle K7..K10 preview")
            _write(pp, ptxt)

    # In-place lore update for start_game_0 (preserves all menu/string indices)
    gmp = os.path.join(ms_dir, "module_game_menus.py")
    gtxt = _read(gmp)
    old_intro = (
        '"Welcome, adventurer, to Mount and Blade: Warband. Before beginning the game you must create your character. '
        'Remember that in the traditional medieval society depicted in the game, war and politics are usually dominated '
        'by male members of the nobility. That does not however mean that you should not choose to play a female character, '
        'or one who is not of noble birth. Male nobles may have a somewhat easier start, but women and commoners can attain '
        'all of the same goals -- and in fact may have a much more interesting if more challenging early game."'
    )
    new_intro = (
        '"Welcome, adventurer, to Crimson Advent: Pestilence & The Rift.^^'
        'When the crimson meteor tore through the sky and struck Mars Citadel in the deep south, Calradia was cleaved in two. '
        'Across the rotting north, the Black Pestilence swept through stone alleys and shattered the old crowns, leaving five '
        'fallen medieval syndicates -- The Calradia Guard, Noble Deceivers, The Rowdies, The Cleaver Clan, and The Unholy Circle -- to '
        'fight over plague-haunted ruins with blade, crossbow, and dark ritual.^^'
        'Beyond the burning sands of the south, the Crimson Rift poured forth five alien empires -- The Dark Mech Dominion, '
        'Kingdom of The Funguian, The Ancestral Khanate, The Space Federation, and The Termite Colony -- armed with off-world steel, '
        'bio-armor, and blinding energy weapons.^^'
        'Before your legend begins, forge your character. Whether you ride beneath the banner of a northern syndicate, a rift-born '
        'warlord, or your own free company, every crown and ruin waits to be claimed."'
    )
    if old_intro in gtxt:
        gtxt = _replace_once(gtxt, old_intro, new_intro, "game_menus start_game_0 lore")
        _write(gmp, gtxt)




def patch_audit_fixes(ms_dir):
    """Apply P0-P2 gameplay & consistency fixes for 10-kingdom Warband 1.174 builds."""
    # 1. module_scripts.py: weaponsmith firearms/ammo, p_town_23 economy/production, K6..K10 lady headgear guard, starting_town_faction
    sp = os.path.join(ms_dir, "module_scripts.py")
    stxt = _read(sp)
    if "itp_type_musket" not in stxt:
        old_wep = (
            '      (troop_add_merchandise_with_faction, ":cur_merchant", ":cur_faction", itp_type_arrows, 2),\n'
            '      (troop_add_merchandise_with_faction, ":cur_merchant", ":cur_faction", itp_type_bolts, 2),'
        )
        new_wep = (
            old_wep + "\n"
            '      (troop_add_merchandise_with_faction, ":cur_merchant", ":cur_faction", itp_type_pistol, 3),\n'
            '      (troop_add_merchandise_with_faction, ":cur_merchant", ":cur_faction", itp_type_musket, 3),\n'
            '      (troop_add_merchandise_with_faction, ":cur_merchant", ":cur_faction", itp_type_bullets, 2),'
        )
        stxt = _replace_once(stxt, old_wep, new_wep, "scripts weaponsmith firearms")
    # Goods merchants & loot: use troop_add_merchandise_with_faction to separate North/South specialty goods
    stxt = stxt.replace(
        '        (troop_add_merchandise, "trp_temp_troop", itp_type_goods, ":plunder_amount"),',
        '        (store_faction_of_party, ":loot_faction", "$g_enemy_party"),\n'
        '        (troop_add_merchandise_with_faction, "trp_temp_troop", ":loot_faction", itp_type_goods, ":plunder_amount"),'
    )
    stxt = stxt.replace(
        '      (troop_clear_inventory, ":merchant_troop"),\n'
        '      (troop_add_merchandise, ":merchant_troop", itp_type_goods, ":number_of_items_in_village"),',
        '      (troop_clear_inventory, ":merchant_troop"),\n'
        '      (party_get_slot, ":cur_faction", ":village_no", slot_center_original_faction),\n'
        '      (troop_add_merchandise_with_faction, ":merchant_troop", ":cur_faction", itp_type_goods, ":number_of_items_in_village"),'
    )
    stxt = stxt.replace(
        '\t  (troop_clear_inventory, ":cur_merchant"),\n'
        '      (troop_add_merchandise, ":cur_merchant", itp_type_goods, ":number_of_items_in_town"),',
        '\t  (troop_clear_inventory, ":cur_merchant"),\n'
        '      (party_get_slot, ":cur_faction", ":cur_center", slot_center_original_faction),\n'
        '      (troop_add_merchandise_with_faction, ":cur_merchant", ":cur_faction", itp_type_goods, ":number_of_items_in_town"),'
    )
    if '"p_town_23", slot_center_pottery_kilns' not in stxt:
        old_econ = (
            '\t(party_set_slot, "p_town_22", slot_center_pottery_kilns, 12),\t\t\n'
            '\t(party_set_slot, "p_town_22", slot_center_salt_pans, 2), \t\t\n'
            '\t#also produces 50 spice'
        )
        new_econ = (
            old_econ + "\n\t\n"
            '\t#Mars Citadel (pottery, salt, spice)\n'
            '\t(party_set_slot, "p_town_23", slot_center_breweries, 0),\n'
            '\t(party_set_slot, "p_town_23", slot_center_wine_presses, 0),\n'
            '\t(party_set_slot, "p_town_23", slot_center_pottery_kilns, 12),\n'
            '\t(party_set_slot, "p_town_23", slot_center_salt_pans, 2),\n'
            '\t#also produces 50 spice'
        )
        stxt = _replace_once(stxt, old_econ, new_econ, "scripts town_23 econ")
    if '(eq, ":center_no", "p_town_23"), #Mars Citadel' not in stxt:
        old_prod = (
            '\t\t\t(else_try),\n'
            '\t\t\t\t(eq, ":center_no", "p_town_22"), #Bariyye\n'
            '\t\t\t\t(assign, ":base_production", 50),'
        )
        new_prod = (
            old_prod + "\n"
            '\t\t\t(else_try),\n'
            '\t\t\t\t(eq, ":center_no", "p_town_23"), #Mars Citadel\n'
            '\t\t\t\t(assign, ":base_production", 50),'
        )
        stxt = _replace_once(stxt, old_prod, new_prod, "scripts town_23 production")
    old_lady = (
        '\t\t(else_try),\n'
        '\t\t\t(neq, ":faction_no", "fac_kingdom_3"),\n'
        '\t\t\t(neq, ":faction_no", "fac_kingdom_6"),\n'
        '\t\t\t(troop_add_item, ":lady_no", "itm_wimple_a", 0),\n\n'
        '\t\t\t(str_store_troop_name, s4, ":lady_no"),\n'
        '#\t\t\t(display_message, "@Giving red-lined wimple to {s4}"),\n'
        '\t\t(else_try),\n'
        '\t\t\t(eq, ":faction_no", "fac_kingdom_6"),\n'
        '\t\t\t(try_begin),\n'
        '\t\t\t\t(troop_has_item_equipped, ":lady_no", "itm_sarranid_lady_dress"),\n'
        '\t\t\t\t(troop_add_item, ":lady_no", "itm_sarranid_head_cloth", 0),\n'
        '\t\t\t(else_try),\n'
        '\t\t\t\t(troop_add_item, ":lady_no", "itm_sarranid_head_cloth_b", 0),\n'
        '\t\t\t(try_end),\n'
        '\t\t(try_end),'
    )
    new_lady = (
        '\t\t(else_try),\n'
        '\t\t\t(neq, ":faction_no", "fac_kingdom_3"),\n'
        '\t\t\t(neg|is_between, ":faction_no", "fac_kingdom_6", "fac_kingdoms_end"),\n'
        '\t\t\t(troop_add_item, ":lady_no", "itm_wimple_a", 0),\n\n'
        '\t\t\t(str_store_troop_name, s4, ":lady_no"),\n'
        '#\t\t\t(display_message, "@Giving red-lined wimple to {s4}"),\n'
        '\t\t(try_end),'
    )
    if old_lady in stxt:
        stxt = _replace_once(stxt, old_lady, new_lady, "scripts add_lady_items K6..K10")
    stxt = stxt.replace(
        '       (eq, ":starting_town_faction", "fac_kingdom_6"),\n       (assign, ":troop_of_merchant", "trp_sarranid_merchant"),',
        '       (is_between, ":starting_town_faction", "fac_kingdom_6", "fac_kingdoms_end"),\n       (assign, ":troop_of_merchant", "trp_sarranid_merchant"),',
    )
    # Southern 5-kingdom (K6..K10) 2-year (730-day) non-aggression pact
    if ":south_pact_block" not in stxt:
        _gs_old = (
            '\t  #this should come after assignment of territorial grievances\n'
            '      (try_for_range, ":unused", 0, 70),'
        )
        _gs_new = (
            '\t  # Southern 5-kingdom (K6..K10) 2-year (730-day) non-aggression pact\n'
            '      (try_for_range, ":south_a", "fac_kingdom_6", kingdoms_end),\n'
            '        (try_for_range, ":south_b", "fac_kingdom_6", kingdoms_end),\n'
            '          (neq, ":south_a", ":south_b"),\n'
            '          (set_relation, ":south_a", ":south_b", 20),\n'
            '          (store_add, ":truce_slot", ":south_b", slot_faction_truce_days_with_factions_begin),\n'
            '          (val_sub, ":truce_slot", kingdoms_begin),\n'
            '          (faction_set_slot, ":south_a", ":truce_slot", 730),\n'
            '        (try_end),\n'
            '      (try_end),\n\n'
            + _gs_old
        )
        stxt = _replace_once(stxt, _gs_old, _gs_new, "scripts K6..K10 730d initial truce")
        _wh_old = (
            '      (store_script_param, ":kingdom_a", 1),\n'
            '      (store_script_param, ":kingdom_b", 2),\n'
            '      (store_script_param, ":initializing_war_peace_cond", 3), #1 = after start of game\n'
        )
        _wh_new = (
            _wh_old +
            '      (store_current_day, ":cur_day"),\n'
            '      (assign, ":south_pact_block", 0),\n'
            '      (try_begin),\n'
            '        (lt, ":cur_day", 730),\n'
            '        (is_between, ":kingdom_a", "fac_kingdom_6", kingdoms_end),\n'
            '        (is_between, ":kingdom_b", "fac_kingdom_6", kingdoms_end),\n'
            '        (assign, ":south_pact_block", 1),\n'
            '      (try_end),\n'
            '      (try_begin),\n'
            '        (eq, ":south_pact_block", 0),\n'
        )
        stxt = _replace_once(stxt, _wh_old, _wh_new, "scripts K6..K10 730d war gate head")
        _wt_old = (
            '\t  (try_begin),\n'
            '\t\t(check_quest_active, "qst_cause_provocation"),\n'
            '\t    (neg|check_quest_succeeded, "qst_cause_provocation"),\n'
            '\t\t(this_or_next|eq, "$players_kingdom", ":kingdom_a"),\n'
            '\t\t\t(eq, "$players_kingdom", ":kingdom_b"),\n'
            '\t\t(call_script, "script_abort_quest", "qst_cause_provocation", 0),\n'
            '\t  (try_end),\n'
            '  ]),\n\n  \n  ("diplomacy_party_attacks_neutral",'
        )
        _wt_new = (
            '\t  (try_begin),\n'
            '\t\t(check_quest_active, "qst_cause_provocation"),\n'
            '\t    (neg|check_quest_succeeded, "qst_cause_provocation"),\n'
            '\t\t(this_or_next|eq, "$players_kingdom", ":kingdom_a"),\n'
            '\t\t\t(eq, "$players_kingdom", ":kingdom_b"),\n'
            '\t\t(call_script, "script_abort_quest", "qst_cause_provocation", 0),\n'
            '\t  (try_end),\n'
            '      (try_end),\n'
            '  ]),\n\n  \n  ("diplomacy_party_attacks_neutral",'
        )
        stxt = _replace_once(stxt, _wt_old, _wt_new, "scripts K6..K10 730d war gate tail")
        _rw_old = (
            '\t\t\t(else_try),\n'
            '\t\t\t\t(ge, ":cur_relation", 0), #AT PEACE\n'
            '\t\t\t\n'
            '\t\t\t    (call_script, "script_npc_decision_checklist_peace_or_war", ":cur_kingdom", ":cur_kingdom_2", -1),'
        )
        _rw_new = (
            '\t\t\t(else_try),\n'
            '\t\t\t\t(ge, ":cur_relation", 0), #AT PEACE\n'
            '\t\t\t\t(store_current_day, ":cur_day"),\n'
            '\t\t\t\t(this_or_next|ge, ":cur_day", 730),\n'
            '\t\t\t\t(this_or_next|neg|is_between, ":cur_kingdom", "fac_kingdom_6", kingdoms_end),\n'
            '\t\t\t\t(neg|is_between, ":cur_kingdom_2", "fac_kingdom_6", kingdoms_end),\n'
            '\t\t\t\n'
            '\t\t\t    (call_script, "script_npc_decision_checklist_peace_or_war", ":cur_kingdom", ":cur_kingdom_2", -1),'
        )
        stxt = _replace_once(stxt, _rw_old, _rw_new, "scripts K6..K10 730d random war filter")
    _write(sp, stxt)

    # 2. module_game_menus.py, module_dialogs.py, module_mission_templates.py, module_simple_triggers.py
    for rel, pairs in (
        ("module_game_menus.py", [
            ('\t\t\t(eq, ":leader_troop_faction", fac_kingdom_6),', '\t\t\t(is_between, ":leader_troop_faction", fac_kingdom_6, fac_kingdoms_end),'),
            ('                 (eq, "$g_encountered_party_faction", "fac_kingdom_6"),', '                 (is_between, "$g_encountered_party_faction", "fac_kingdom_6", "fac_kingdoms_end"),'),
            ('\t        (eq, ":starting_town_faction", "fac_kingdom_6"), #player selected Sarranid city as starting town.', '\t        (is_between, ":starting_town_faction", "fac_kingdom_6", "fac_kingdoms_end"), #player selected Southern city as starting town.'),
        ]),
        ("module_dialogs.py", [
            ('(eq, ":starting_town_faction", "fac_kingdom_6"),', '(is_between, ":starting_town_faction", "fac_kingdom_6", "fac_kingdoms_end"),'),
        ]),
        ("module_mission_templates.py", [
            ('(eq, ":starting_town_faction", "fac_kingdom_6"),', '(is_between, ":starting_town_faction", "fac_kingdom_6", "fac_kingdoms_end"),'),
        ]),
        ("module_simple_triggers.py", [
            ('     (store_add, ":fac_kingdom_6_plus_one", "fac_kingdom_6", 1),', '     (assign, ":fac_kingdom_6_plus_one", "fac_kingdoms_end"),'),
        ]),
    ):
        p = os.path.join(ms_dir, rel)
        t = _read(p)
        for o, n in pairs:
            t = t.replace(o, n)
        _write(p, t)

    # 3. module_strings.py: K1..K6 adjectives, caravan names, titles
    strp = os.path.join(ms_dir, "module_strings.py")
    strtxt = _read(strp)
    for o, n in (
        ('("kingdom_1_adjective",                     "Swadian"),', '("kingdom_1_adjective",                     "Calradia Guard"),'),
        ('("kingdom_2_adjective",                     "Vaegir"),', '("kingdom_2_adjective",                     "Noble Deceiver"),'),
        ('("kingdom_3_adjective",                     "Khergit"),', '("kingdom_3_adjective",                     "Rowdy"),'),
        ('("kingdom_4_adjective",                     "Nord"),', '("kingdom_4_adjective",                     "Cleaver Clan"),'),
        ('("kingdom_5_adjective",                     "Rhodok"),', '("kingdom_5_adjective",                     "Unholy Circle"),'),
        ('("kingdom_6_adjective",                     "Sarranid"),', '("kingdom_6_adjective",                     "Dark Mech"),'),
        ('("swadians", "Swadians"),', '("swadians", "Calradia Guard"),'),
        ('("vaegirs", "Vaegirs"),', '("vaegirs", "Noble Deceivers"),'),
        ('("khergits", "Khergits"),', '("khergits", "Rowdies"),'),
        ('("nords", "Nords"),', '("nords", "Cleaver Clan"),'),
        ('("rhodoks", "Rhodoks"),', '("rhodoks", "Unholy Circle"),'),
        ('("sarranids", "Sarranids"),', '("sarranids", "Dark Mechs"),'),
        ('("faction_title_male_1", "Count {s0}"),', '("faction_title_male_1", "Captain {s0}"),'),
        ('("faction_title_male_2", "Boyar {s0}"),', '("faction_title_male_2", "Lord {s0}"),'),
        ('("faction_title_male_3", "{s0} Noyan"),', '("faction_title_male_3", "Boss {s0}"),'),
        ('("faction_title_male_4", "Jarl {s0}"),', '("faction_title_male_4", "Warchief {s0}"),'),
        ('("faction_title_male_5", "Count {s0}"),', '("faction_title_male_5", "Inquisitor {s0}"),'),
        ('("faction_title_male_6", "Emir {s0}"),', '("faction_title_male_6", "Archon {s0}"),'),
        ('("faction_title_female_6", "Sayeda {s0}"),', '("faction_title_female_6", "Matron {s0}"),'),
    ):
        strtxt = strtxt.replace(o, n)
    _write(strp, strtxt)

    # 4. module_items.py: restrict unrestricted Native medieval gear to K1..K5
    mip = os.path.join(ms_dir, "module_items.py")
    mitxt = _read(mip)
    if "_NORTH_FACS =" not in mitxt:
        mitxt = mitxt.rstrip() + (
            "\n\n# Restrict unrestricted Native medieval combat/armor/mount merchandise to Northern K1..K5\n"
            "_NORTH_FACS = [fac_kingdom_1, fac_kingdom_2, fac_kingdom_3, fac_kingdom_4, fac_kingdom_5]\n"
            "_UNIVERSAL_TYPES = {itp_type_goods, itp_type_animal, itp_type_book}\n"
            "for _it in items:\n"
            "  if _it[0] == 'flintlock_pistol':\n"
            "    _it[3] &= ~itp_merchandise\n"
            "    continue\n"
            "  if not _it[0].startswith(('cda_', 'dd_', 'rp_')) and (_it[3] & itp_merchandise) and ((_it[3] & 0xFF) not in _UNIVERSAL_TYPES):\n"
            "    if len(_it) == 8:\n"
            "      _it.extend([[], _NORTH_FACS])\n"
            "    elif len(_it) == 9:\n"
            "      _it.append(_NORTH_FACS)\n"
            "    elif len(_it) >= 10:\n"
            "      _kept = [_f for _f in _it[9] if _f in _NORTH_FACS]\n"
            "      _it[9] = _kept if _kept else _NORTH_FACS\n"
        )
        _write(mip, mitxt)


def patch_southern_k6_k10_overhaul(ms_dir):
    """Stage 2: Complete Southern Rift K6..K10 alien overhaul while keeping Northern K1..K5 100% untouched.

    1. Normalize all active (troop_get_type, <dest>, <troop>) checks via (val_mod, <dest>, 2)
       so skin=2 (rp_alien male) evaluates as 0 (male) in marriage/dialog/title/fief scripts.
    2. Inject apply_southern_k6_k10_overhaul(troops) into merged_ext_troops.py (called at end of
       apply_troop_extensions) to deterministically fix:
       - K6..K10 5 kings + 20 lords -> skin=2, face_skin in 0..8
       - K6..K10 female ladies, walkers, town_19..23 female NPCs, sarranid_townswoman, Space Sister -> skin=1, face1/face2 skin in 6..11
       - Remove all medieval helmet/body-armor leakage across K6..K10 kings, lords, regulars (incl. full K7 Funguian RP armor overhaul)
       - Overhaul all K6..K10 prison_guard/castle_guard/messenger/deserter, castle_41..48_seneschal, village_91..110_elder,
         sarranid_merchant, sarranid_townsman, sarranid_townswoman.
    """
    # 1. Normalize troop_get_type across all module script files
    tgt_pat = re.compile(r'\(troop_get_type,\s*([^,]+?),\s*([^)]+?)\)(,?)')
    for rel in (
        "module_scripts.py",
        "module_dialogs.py",
        "module_game_menus.py",
        "module_mission_templates.py",
        "module_presentations.py",
        "module_simple_triggers.py",
        "module_triggers.py",
    ):
        fpath = os.path.join(ms_dir, rel)
        if not os.path.exists(fpath):
            continue
        lines = _read(fpath).splitlines(keepends=True)
        changed = False
        new_lines = []
        for line in lines:
            if "troop_get_type" in line and "(val_mod," not in line:
                # Split off inline comment if any so we never edit commented-out code
                code_part, sep, comment_part = line.partition("#")
                if "troop_get_type" in code_part:
                    new_code = tgt_pat.sub(
                        lambda m: f"(troop_get_type, {m.group(1).strip()}, {m.group(2).strip()}), (val_mod, {m.group(1).strip()}, 2){m.group(3)}",
                        code_part,
                    )
                    if new_code != code_part:
                        line = new_code + sep + comment_part
                        changed = True
            new_lines.append(line)
        if changed:
            _write(fpath, "".join(new_lines))

    # 2. Inject apply_southern_k6_k10_overhaul(troops) into merged_ext_troops.py
    ext_path = os.path.join(ms_dir, "merged_ext_troops.py")
    ext_txt = _read(ext_path)
    if "def apply_southern_k6_k10_overhaul(" not in ext_txt:
        overhaul_code = '''

def _set_face_skin(fc, skin_idx):
  return (fc & ~(0x3F << 204)) | ((skin_idx & 0x3F) << 204)


def _get_face_skin(fc):
  return (fc >> 204) & 0x3F


def _lock_female_alien_faces(t, idx_seed=0, randomize=False):
  t[3] = (t[3] & ~0xF) | tf_female
  while len(t) <= 12:
    t.append(0)
  f1 = t[11]
  f2 = t[12]
  if randomize or (t[3] & tf_randomize_face) or (f2 != 0 and f2 != f1):
    t[11] = _set_face_skin(f1, 6)
    t[12] = _set_face_skin(f2 if f2 != 0 else f1, 11)
  else:
    s_idx = 6 + (idx_seed % 6)
    nf = _set_face_skin(f1, s_idx)
    t[11] = nf
    t[12] = nf


def _set_male_alien_skin(t):
  t[3] = (t[3] & ~0xF) | 2
  if len(t) > 11 and _get_face_skin(t[11]) > 8:
    t[11] = _set_face_skin(t[11], _get_face_skin(t[11]) % 9)
  if len(t) > 12 and t[12] != 0 and _get_face_skin(t[12]) > 8:
    t[12] = _set_face_skin(t[12], _get_face_skin(t[12]) % 9)


def _replace_inv_items(inv, remove_set, add_list):
  out = [x for x in inv if x not in remove_set]
  for x in add_list:
    if x not in out:
      out.append(x)
  return out


def apply_southern_k6_k10_overhaul(troops):
  # Medieval items to purge from specific K6..K10 troops
  _k6_lord_rm = {itm_rich_outfit, itm_nasal_helmet, itm_courtly_outfit, itm_gambeson, itm_mail_hauberk}
  _k7_med_rm = {
      itm_nordic_helmet, itm_spiked_helmet, itm_courtly_outfit, itm_heraldic_mail_with_surcoat,
      itm_fur_coat, itm_rich_outfit, itm_lamellar_armor, itm_lamellar_vest, itm_short_tunic,
      itm_mail_hauberk, itm_rawhide_coat, itm_nomad_armor, itm_leather_vest, itm_leather_jerkin,
      itm_studded_leather_coat, itm_banded_armor,
  }
  _k8_med_rm = {
      itm_tribal_warrior_outfit, itm_leather_jerkin, itm_lamellar_vest, itm_lamellar_armor,
      itm_khergit_guard_helmet, itm_khergit_cavalry_helmet, itm_leather_warrior_cap,
  }
  _k9_med_rm = {
      itm_cuir_bouilli, itm_leather_jerkin, itm_mail_hauberk, itm_heraldic_mail_with_tabard,
      itm_nordic_helmet, itm_spiked_helmet,
  }
  _k10_med_rm = {
      itm_tabard, itm_heraldic_mail_with_surcoat, itm_heraldic_mail_with_tabard,
      itm_short_tunic, itm_mail_and_plate, itm_leather_jacket, itm_leather_jerkin,
      itm_shirt, itm_coarse_tunic, itm_ragged_outfit, itm_gambeson, itm_byrnie,
      itm_banded_armor, itm_padded_leather, itm_mail_hauberk,
  }
  _k6_aux_rm = {
      itm_coat_of_plates, itm_plate_armor, itm_guard_helmet, itm_helmet_with_neckguard,
      itm_bascinet, itm_leather_jerkin, itm_padded_cloth, itm_padded_coif,
      itm_nasal_helmet, itm_footman_helmet,
  }

  # K7 Funguian regular troop tiered RP body armor map
  _k7_reg_armors = {
      "rp_k2_vaegir_recruit": [itm_rp_brwn_gwn, itm_rp_poncho_a],
      "rp_k2_vaegir_footman": [itm_rp_poncho_a, itm_rp_tribal_mart_outfit],
      "rp_k2_vaegir_skirmisher": [itm_rp_merc_padded, itm_rp_tribal_mart_outfit],
      "rp_k2_vaegir_archer": [itm_rp_merc_padded, itm_rp_sw_arm_vest],
      "rp_k2_vaegir_veteran": [itm_rp_merc_padded, itm_rp_rep_pad_coat, itm_rp_sw_arm_vest],
      "rp_k2_vaegir_marksman": [itm_rp_rep_pad_coat, itm_rp_sw_arm_vest, itm_rp_merc_pad_full],
      "rp_k2_vaegir_infantry": [itm_rp_rep_pad_coat, itm_rp_alien_brigand, itm_rp_merc_pad_full],
      "rp_k2_vaegir_horseman": [itm_rp_rep_pad_coat, itm_rp_alien_brigand, itm_rp_jellfish_armor],
      "rp_k2_vaegir_guard": [itm_rp_jellfish_armor, itm_rp_alien_brigand, itm_rp_armure_samurai01],
      "rp_k2_vaegir_knight": [itm_rp_jellfish_armor, itm_rp_alien_brigand, itm_rp_armure_samurai01],
  }

  # Castle seneschals (castle_41..48) -> kingdom 6..10
  _castle_k = {
      "castle_41_seneschal": 7, "castle_42_seneschal": 7,
      "castle_43_seneschal": 9, "castle_44_seneschal": 8,
      "castle_45_seneschal": 6, "castle_46_seneschal": 6,
      "castle_47_seneschal": 10, "castle_48_seneschal": 8,
  }
  # Southern village elders (village_91..110; village_90 Jamiche is Northern K5!)
  _village_k = {
      "village_91_elder": 6, "village_92_elder": 6,
      "village_93_elder": 7, "village_94_elder": 7, "village_95_elder": 7,
      "village_96_elder": 10, "village_97_elder": 7, "village_98_elder": 10,
      "village_99_elder": 9, "village_100_elder": 9, "village_101_elder": 8,
      "village_102_elder": 7, "village_103_elder": 8, "village_104_elder": 9,
      "village_105_elder": 8, "village_106_elder": 6, "village_107_elder": 8,
      "village_108_elder": 6, "village_109_elder": 6, "village_110_elder": 6,
  }
  _seneschal_gear = {
      6: [itm_rp_dark_mech_noble, itm_rp_drk_mech_mouth, itm_rp_chain_boots],
      7: [itm_rp_brwn_gwn, itm_rp_mushroom_two_head_red, itm_rp_red_fungu_boots],
      8: [itm_rp_chief_armor, itm_rp_ancest_chief_hd, itm_rp_cowboy_boots],
      9: [itm_rp_white_envosuit, itm_rp_trop_comhelm, itm_rp_enviro_boots],
      10: [itm_rp_termite_arm_hvy, itm_rp_termite_c, itm_rp_termite_feet],
  }
  _elder_gear = {
      6: [itm_rp_space_male_outfit_blak, itm_rp_mech_hood, itm_rp_chain_boots],
      7: [itm_rp_poncho_a, itm_rp_mushroom_one, itm_rp_red_fungu_boots],
      8: [itm_rp_ancest_war_fit, itm_rp_ancest_hd_a, itm_rp_cowboy_boots],
      9: [itm_rp_space_male_outfit_grey, itm_rp_space_helm, itm_rp_enviro_boots],
      10: [itm_rp_tribal_mart_outfit, itm_rp_termite_a, itm_rp_termite_feet],
  }

  _k_kings = {"kingdom_6_lord", "kingdom_7_lord", "kingdom_8_lord", "kingdom_9_lord", "kingdom_10_lord"}
  _k_lords = {f"knight_6_{i}" for i in range(1, 21)}
  _k_ladies = {f"kingdom_6_lady_{i}": i for i in range(1, 21)}
  _walker_f = {"rp_k6_walker_f", "rp_k7_walker_f", "rp_k8_walker_f", "rp_k9_walker_f", "rp_k10_walker_f"}
  _south_town_prefixes = ("town_19_", "town_20_", "town_21_", "town_22_", "town_23_")

  for idx, t in enumerate(troops):
    tid = t[0]

    # A. 5 Southern Kings + 20 Southern Lords -> skin=2 + gear cleanup
    if tid in _k_kings or tid in _k_lords:
      _set_male_alien_skin(t)
      if tid == "kingdom_6_lord":
        t[7] = _replace_inv_items(t[7], _k6_lord_rm, [itm_rp_drkmch_exohed, itm_rp_dark_mech_noble])
      elif tid in ("knight_6_1", "knight_6_2", "knight_6_3", "knight_6_4"):
        t[7] = _replace_inv_items(t[7], _k6_lord_rm, [])
      elif tid == "kingdom_7_lord":
        t[7] = _replace_inv_items(t[7], _k7_med_rm, [itm_rp_armure_samurai01, itm_rp_jellfish_armor])
      elif tid in ("knight_6_5", "knight_6_6", "knight_6_7", "knight_6_8"):
        t[7] = _replace_inv_items(t[7], _k7_med_rm, [itm_rp_jellfish_armor, itm_rp_alien_brigand, itm_rp_armure_samurai01])
      elif tid == "kingdom_9_lord":
        t[7] = _replace_inv_items(t[7], _k9_med_rm, [itm_rp_trop_comsuit])
      elif tid in ("knight_6_17", "knight_6_18", "knight_6_19", "knight_6_20"):
        t[7] = _replace_inv_items(t[7], _k10_med_rm, [itm_rp_termite_arm_hvy, itm_rp_termite_arm, itm_rp_alien_brigand])
      continue

    # B. 20 Southern Ladies -> skin=1, face1/face2 skin locked in 6..11
    if tid in _k_ladies:
      _lock_female_alien_faces(t, idx_seed=_k_ladies[tid] - 1, randomize=False)
      continue

    # B2. K6 Pretender (Arwa) -> Dark Mech female alien (skin=1, face 6..11, RP armor/helm)
    if tid == "kingdom_6_pretender":
      _lock_female_alien_faces(t, idx_seed=3, randomize=False)
      t[7] = _replace_inv_items(
          t[7],
          {itm_sarranid_mail_shirt, itm_sarranid_boots_c},
          [itm_rp_drkmch_fem_plate_armor, itm_rp_drkmchfem_a, itm_rp_shadboots],
      )
      continue

    # C. Southern alien female walkers
    if tid in _walker_f:
      _lock_female_alien_faces(t, idx_seed=idx, randomize=True)
      continue

    # D. town_19..23 static NPCs: lock female faces to 6..11
    if tid.startswith(_south_town_prefixes):
      if (t[3] & 0xF) == tf_female:
        _lock_female_alien_faces(t, idx_seed=idx, randomize=True)
      else:
        _set_male_alien_skin(t)
      continue

    # E. K6 regulars & aux (sarranid_*)
    if tid in ("sarranid_skirmisher", "sarranid_archer", "sarranid_master_archer"):
      # RP K1 Dark Mech ranged line wears female armor meshes (drkmch_fem_arm / space_leather_fem)
      _lock_female_alien_faces(t, idx_seed=idx, randomize=True)
    elif tid in ("sarranid_guard", "sarranid_mamluke"):
      t[7] = _replace_inv_items(t[7], {itm_coat_of_plates}, [])
    elif tid in ("sarranid_prison_guard", "sarranid_castle_guard"):
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor
      t[7] = _replace_inv_items(t[7], _k6_aux_rm, [itm_rp_drkmch_exohed, itm_rp_shadohelm, itm_rp_dark_mech_noble, itm_rp_shad_arm])
    elif tid in ("sarranid_messenger", "sarranid_deserter"):
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor
      t[7] = _replace_inv_items(t[7], _k6_aux_rm, [itm_rp_gas_mask, itm_rp_mech_hood, itm_rp_space_leather_male, itm_rp_space_male_outfit_blak])
    elif tid == "sarranid_merchant":
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor | tf_guarantee_boots
      t[7] = [itm_sword_two_handed_a, itm_rp_dark_mech_noble, itm_rp_drk_mech_mouth, itm_rp_chain_boots]
    elif tid == "sarranid_townsman":
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor | tf_guarantee_boots
      t[7] = [itm_rp_mech_hood, itm_rp_gas_mask, itm_rp_drk_mech_mouth, itm_rp_space_leather_male, itm_rp_space_male_outfit_blak, itm_rp_chain_boots, itm_rp_shadboots]
    elif tid == "sarranid_townswoman":
      _lock_female_alien_faces(t, idx_seed=idx, randomize=True)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor | tf_guarantee_boots
      t[7] = [itm_rp_drkmchfem_a, itm_rp_mech_hood, itm_rp_space_leather_fem, itm_rp_space_fem_blak, itm_rp_chain_boots, itm_rp_shadboots]

    # F. K7 Funguian regulars & aux
    elif tid in _k7_reg_armors:
      _set_male_alien_skin(t)
      t[7] = _replace_inv_items(t[7], _k7_med_rm, _k7_reg_armors[tid])
    elif tid in ("rp_k2_vaegir_prison_guard", "rp_k2_vaegir_castle_guard"):
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor
      t[7] = _replace_inv_items(t[7], _k7_med_rm, [itm_rp_mushroom_two_head_red, itm_rp_mushroom_two_head_green, itm_rp_jellfish_armor, itm_rp_alien_brigand])
    elif tid in ("rp_k2_vaegir_messenger", "rp_k2_vaegir_deserter"):
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor
      t[7] = _replace_inv_items(t[7], _k7_med_rm, [itm_rp_mushroom_one, itm_rp_merc_padded, itm_rp_poncho_a])

    # G. K8 Ancestral regulars & aux
    elif tid in ("rp_k3_khergit_horse_archer", "rp_k3_khergit_veteran_horse_archer"):
      _set_male_alien_skin(t)
      t[7] = _replace_inv_items(t[7], _k8_med_rm, [itm_rp_ancest_war_fit, itm_rp_ancest_fleg, itm_rp_bufwarbod])
    elif tid in ("rp_k3_khergit_prison_guard", "rp_k3_khergit_castle_guard"):
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor
      t[7] = _replace_inv_items(t[7], _k8_med_rm, [itm_rp_ancest_chief_hd, itm_rp_ancest_hd_a, itm_rp_chief_armor, itm_rp_bufwarbod])
    elif tid in ("rp_k3_khergit_messenger", "rp_k3_khergit_deserter"):
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor
      t[7] = _replace_inv_items(t[7], _k8_med_rm, [itm_rp_ancest_hd_a, itm_rp_ancest_war_fit, itm_rp_bufskin_jak])

    # H. K9 Space Federation regulars & aux
    elif tid == "rp_k4_nord_archer":
      _set_male_alien_skin(t)
      t[7] = _replace_inv_items(t[7], _k9_med_rm, [])
    elif tid == "rp_k4_nord_champion":
      # Space Sister wears itm_rp_trop_comfem (female mesh) -> skin=1 + RP alien female face 6..11
      _lock_female_alien_faces(t, idx_seed=idx, randomize=True)
    elif tid in ("rp_k4_nord_prison_guard", "rp_k4_nord_castle_guard"):
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor
      t[7] = _replace_inv_items(t[7], _k9_med_rm, [itm_rp_trop_comhelm, itm_rp_space_helm, itm_rp_trop_comsuit, itm_rp_white_envosuit])
    elif tid in ("rp_k4_nord_messenger", "rp_k4_nord_deserter"):
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor
      t[7] = _replace_inv_items(t[7], _k9_med_rm, [itm_rp_space_helm, itm_rp_white_envosuit, itm_rp_space_male_outfit_grey])

    # I. K10 Termite Colony regulars & aux
    elif tid in (
        "rp_k5_rhodok_tribesman", "rp_k5_rhodok_spearman", "rp_k5_rhodok_trained_spearman",
        "rp_k5_rhodok_veteran_spearman", "rp_k5_rhodok_sergeant",
        "rp_k5_rhodok_crossbowman", "rp_k5_rhodok_trained_crossbowman",
        "rp_k5_rhodok_veteran_crossbowman", "rp_k5_rhodok_sharpshooter",
    ):
      _set_male_alien_skin(t)
      extra = []
      if tid == "rp_k5_rhodok_veteran_crossbowman":
        extra = [itm_rp_tribal_mart_outfit]
      elif tid == "rp_k5_rhodok_sharpshooter":
        extra = [itm_rp_termite_arm_hvy]
      t[7] = _replace_inv_items(t[7], _k10_med_rm, extra)
    elif tid in ("rp_k5_rhodok_prison_guard", "rp_k5_rhodok_castle_guard"):
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor
      t[7] = _replace_inv_items(t[7], _k10_med_rm, [itm_rp_termite_c, itm_rp_termite_arm_hvy, itm_rp_alien_brigand])
    elif tid in ("rp_k5_rhodok_messenger", "rp_k5_rhodok_deserter"):
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor
      t[7] = _replace_inv_items(t[7], _k10_med_rm, [itm_rp_termite_a, itm_rp_termite_arm])

    # J. 8 Southern Castle Seneschals (castle_41..48)
    elif tid in _castle_k:
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor | tf_guarantee_boots
      t[7] = list(_seneschal_gear[_castle_k[tid]])

    # K. 20 Southern Village Elders (village_91..110)
    elif tid in _village_k:
      _set_male_alien_skin(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor | tf_guarantee_boots
      t[7] = list(_elder_gear[_village_k[tid]])
'''
        hook_old = '  sol_end_idx = next(i for i, t in enumerate(troops) if t[0] == "town_walker_1")\n  troops[sol_end_idx:sol_end_idx] = INVADER_TROOPS'
        hook_new = hook_old + "\n\n  # 4. Apply Southern K6..K10 alien overhaul (Northern K1..K5 untouched)\n  apply_southern_k6_k10_overhaul(troops)"
        ext_txt = _replace_once(ext_txt, hook_old, hook_new, "merged_ext_troops overhaul hook")
        ext_txt = ext_txt.rstrip() + "\n" + overhaul_code
        _write(ext_path, ext_txt)


def apply_10_kingdoms(ms_dir, troops_1010, troops_rp, rp_idx_map):
    patch_constants(ms_dir)
    patch_factions_10(ms_dir)
    patch_strings_and_meshes(ms_dir)
    patch_parties_and_scenes(ms_dir)
    patch_troops_10(ms_dir, troops_1010, troops_rp, rp_idx_map)
    patch_templates_and_triggers(ms_dir)
    patch_scripts_and_dialogs(ms_dir)
    patch_presentations_and_lore(ms_dir)
    patch_audit_fixes(ms_dir)
    patch_southern_k6_k10_overhaul(ms_dir)
    _pregenerate_ids(ms_dir)
    print(
        "[6d/7] Applied 10-kingdom expansion (expand_10_kingdoms.py): "
        "K1..K5 CDA preserved, K6..K10 RP split + p_town_23 Mars Citadel + 0-overflow aristocracy + 2 pure catastrophe roaming armies"
    )
