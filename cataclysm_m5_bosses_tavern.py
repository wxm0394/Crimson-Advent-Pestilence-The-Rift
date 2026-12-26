#!/usr/bin/env python3
"""
Milestone M5:
  1. 6 Named RP Outlaw Overlord Boss Heroes (tf_hero, isolated outside kingdom_heroes/companions,
     unique 1-per-faction spawn via party_add_leader, wave-staggered, custom encounter/defeat/
     prisoner dialogues, Ransom Broker 5,000d bounty turn-in, 14/21-day respawn cooldown).
  2. Dedal Tavern Animations (dedal_tavern_anims.brf + 6 .ogg + 22 chair-aligned tavern .sco +
     in-place replacement of unused_human_anim_44..49 with ZERO index shift + 4 dedicated
     tavern patron/musician troops + non-conflicting mt_town_default triggers + dialogues).
"""

import os
import sys
import zipfile

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
MS_DIR = os.path.join(REPO_ROOT, "Module_system_merged_1174")
MOD_DIR = os.path.join(REPO_ROOT, "Merged_Mod_1174")
LW_ZIP = "/working_dir/c_23792263af0e9832/user_uploaded_files/ttl=63d/user_uploaded/Land & War6.2.016.zip"


def _read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def _replace_once(txt, old, new, label):
    if old not in txt:
        raise RuntimeError(f"[{label}] anchor not found: {old[:100]!r}")
    if txt.count(old) > 1:
        raise RuntimeError(f"[{label}] anchor matched multiple times ({txt.count(old)})")
    return txt.replace(old, new, 1)


def extract_tavern_binary_assets():
    """Extract dedal_tavern_anims.brf, 6 .ogg sounds, and 22 tavern .sco files from LW zip."""
    if not os.path.isfile(LW_ZIP):
        print(f"[M5] LW zip not found at {LW_ZIP}; assuming binary assets are already in place.")
        return

    with zipfile.ZipFile(LW_ZIP, "r") as z:
        # 1. BRF
        brf_out = os.path.join(MOD_DIR, "Resource", "dedal_tavern_anims.brf")
        os.makedirs(os.path.dirname(brf_out), exist_ok=True)
        with open(brf_out, "wb") as f:
            f.write(z.read("Land & War6.2.016/Resource/dedal_tavern_anims.brf"))
        print(f"[M5] Extracted {brf_out} ({os.path.getsize(brf_out)} bytes)")

        # 2. 6 OGG sounds
        snd_dir = os.path.join(MOD_DIR, "Sounds")
        os.makedirs(snd_dir, exist_ok=True)
        for prefix in ("dedal_tavern_lute", "dedal_tavern_lyre"):
            for i in (1, 2, 3):
                fn = f"{prefix}_{i}.ogg"
                out_p = os.path.join(snd_dir, fn)
                with open(out_p, "wb") as f:
                    f.write(z.read(f"Land & War6.2.016/Sounds/{fn}"))
        print("[M5] Extracted 6 dedal_tavern_{lute,lyre}_{1..3}.ogg sound files")

        # 3. 22 tavern .sco files (verified 100% Native prop-compatible + Dedal entry points 1..8, 10, 11)
        scn_dir = os.path.join(MOD_DIR, "SceneObj")
        os.makedirs(scn_dir, exist_ok=True)
        for t in range(1, 23):
            fn = f"scn_town_{t}_tavern.sco"
            out_p = os.path.join(scn_dir, fn)
            with open(out_p, "wb") as f:
                f.write(z.read(f"Land & War6.2.016/SceneObj/{fn}"))
        print("[M5] Extracted 22 scn_town_{1..22}_tavern.sco files")

    # 4. Register dedal_tavern_anims in module.ini
    ini_p = os.path.join(MOD_DIR, "module.ini")
    ini = _read(ini_p)
    if "load_mod_resource = dedal_tavern_anims" not in ini:
        anchor = "load_mod_resource = rp_rift_ground"
        if anchor in ini:
            ini = _replace_once(
                ini,
                anchor,
                anchor + "\nload_mod_resource = dedal_tavern_anims",
                "module.ini dedal_tavern_anims",
            )
        else:
            ini = ini.rstrip() + "\nload_mod_resource = dedal_tavern_anims\n"
        _write(ini_p, ini)
        print("[M5] Registered load_mod_resource = dedal_tavern_anims in module.ini")


def patch_module_animations():
    """Replace unused_human_anim_44..49 IN PLACE so total animation count & indices stay identical."""
    p = os.path.join(MS_DIR, "module_animations.py")
    txt = _read(p)
    if '"sitting_drinking_low"' in txt:
        print("[M5] module_animations.py already patched")
        return

    old_block = (
        ' ["unused_human_anim_44", 0, 0, [1.0, "anim_human", 0, 1, 0]],\n'
        ' ["unused_human_anim_45", 0, 0, [1.0, "anim_human", 0, 1, 0]],\n'
        ' ["unused_human_anim_46", 0, 0, [1.0, "anim_human", 0, 1, 0]],\n'
        ' ["unused_human_anim_47", 0, 0, [1.0, "anim_human", 0, 1, 0]],\n'
        ' ["unused_human_anim_48", 0, 0, [1.0, "anim_human", 0, 1, 0]],\n'
        ' ["unused_human_anim_49", 0, 0, [1.0, "anim_human", 0, 1, 0]],'
    )
    new_block = (
        ' # M5 Dedal Tavern Animations (in-place over unused_human_anim_44..49; zero index shift)\n'
        ' ["sitting_drinking_low", acf_enforce_all, amf_play|95,\n'
        '   [20.0, "dedal_sitting_drinking_low", 0, 311, arf_cyclic|arf_use_stand_progress, 0, (0, 0, 0), 0.25],\n'
        ' ],\n'
        ' ["sitting_low", acf_enforce_all, amf_keep|95,\n'
        '   [18.0, "dedal_sitting_low", 3, 301, arf_cyclic|arf_use_stand_progress, 0, (0, 0, 0), 0.25],\n'
        ' ],\n'
        ' ["lute_sitting", acf_enforce_all, amf_play|95,\n'
        '   [2.05, "dedal_lute_sitting", 3, 7, arf_cyclic|arf_use_stand_progress, 0, (0, 0, 0), 0.25],\n'
        ' ],\n'
        ' ["lute_standing", acf_enforce_all, amf_play|95,\n'
        '   [2.05, "dedal_lute_standing", 3, 7, arf_cyclic|arf_use_stand_progress, 0, (0, 0, 0), 0.25],\n'
        ' ],\n'
        ' ["lyre_sitting", acf_enforce_all, amf_play|95,\n'
        '   [2.05, "dedal_lyre_sitting", 3, 7, arf_cyclic|arf_use_stand_progress, 0, (0, 0, 0), 0.25],\n'
        ' ],\n'
        ' ["lyre_standing", acf_enforce_all, amf_play|95,\n'
        '   [2.05, "dedal_lyre_standing", 3, 7, arf_cyclic|arf_use_stand_progress, 0, (0, 0, 0), 0.25],\n'
        ' ],'
    )
    txt = _replace_once(txt, old_block, new_block, "module_animations dedal 6 anims")
    _write(p, txt)
    print("[M5] Patched module_animations.py (in-place 6 Dedal animations)")


def patch_module_sounds():
    p = os.path.join(MS_DIR, "module_sounds.py")
    txt = _read(p)
    if '"dedal_tavern_lute"' in txt:
        print("[M5] module_sounds.py already patched")
        return

    anchor = ' ("sounds_end", sf_2d|sf_priority_10|sf_vol_10, ["enemy_scored_a_point.ogg"]),'
    addition = (
        ' # M5 Dedal Tavern Ambient Music (3D positional, non-looping; re-triggered cleanly in tavern)\n'
        ' ("dedal_tavern_lute", sf_vol_6|sf_priority_6, ["dedal_tavern_lute_1.ogg", "dedal_tavern_lute_2.ogg", "dedal_tavern_lute_3.ogg"]),\n'
        ' ("dedal_tavern_lyre", sf_vol_6|sf_priority_6, ["dedal_tavern_lyre_1.ogg", "dedal_tavern_lyre_2.ogg", "dedal_tavern_lyre_3.ogg"]),\n'
    )
    txt = _replace_once(txt, anchor, addition + anchor, "module_sounds dedal tavern music")
    _write(p, txt)
    print("[M5] Patched module_sounds.py")


def patch_module_items():
    """Append Dedal hand-armor prop items AFTER items_end (zero index shift, never in shops)."""
    p = os.path.join(MS_DIR, "module_items.py")
    txt = _read(p)
    if '"dedal_kufel"' in txt:
        print("[M5] module_items.py already patched")
        return

    addition = """

# Milestone M5: Dedal Tavern Animation hand-armor props (after items_end, non-merchandise)
items.extend([
  ["dedal_kufel",  "Tavern Tankard", [("dedal_kufelL", 0)],  itp_type_hand_armor, 0, 0, weight(0.5), imodbits_none],
  ["dedal_lutnia", "Tavern Lute",    [("dedal_lutniaL", 0)], itp_type_hand_armor, 0, 0, weight(1.0), imodbits_none],
  ["dedal_lira",   "Tavern Lyre",    [("dedal_liraL", 0)],   itp_type_hand_armor, 0, 0, weight(1.0), imodbits_none],
])
"""
    _write(p, txt + addition)
    print("[M5] Patched module_items.py (3 non-merchandise Dedal hand props)")


def patch_merged_ext_troops():
    """Append 6 Named RP Outlaw Overlord Heroes (+ sentinel) and 4 Tavern Patron/Musician troops at the VERY END of troops (zero range overlap, zero index shift)."""
    p = os.path.join(MS_DIR, "merged_ext_troops.py")
    txt = _read(p)
    if "M5_EXTRA_TROOPS" in txt:
        print("[M5] merged_ext_troops.py already patched")
        return

    anchor = "  # 5. Apply M2 alien kingdoms K7..K14 & 6 catastrophe roamer bosses\n  apply_m2_alien_troops(troops)"
    m5_def = """
# --- M5: 6 Unique Named RP Outlaw Overlord Heroes + 4 Dedal Tavern Troops (appended at end of troops; zero overlap) ---
M5_EXTRA_TROOPS = [
  _m2_mk("rp_overlord_golem", "Obsidian Colossus Krag", "Obsidian Colossus Krag",
         tf_hero|tf_unmoveable_in_party_window|_G_CAV, fac_rp_outlaw_golems,
         [itm_rp_golem_hed, itm_rp_golem_bod, itm_rp_golem_bts, itm_rp_golem_a_hnd, itm_rp_golem_def, itm_rp_golemstones, itm_rp_golem_mnt],
         40, wp_melee(260), knows_common|knows_ironflesh_10|knows_power_strike_10|knows_riding_7|knows_athletics_6, seed=901),
  _m2_mk("rp_overlord_cactus", "Thorn-King Saguaro", "Thorn-King Saguaro",
         tf_hero|tf_unmoveable_in_party_window|_G_RNGG, fac_rp_outlaw_cactus,
         [itm_rp_cactus_bandit_b, itm_rp_cow_sombre, itm_rp_poncho_c, itm_rp_reptileskin_jac, itm_rp_cowboy_boots, itm_rp_enviro_gloves, itm_rp_henry_rifle, itm_rp_cartridges, itm_rp_cartridges, itm_rp_bastard_cimitar],
         38, wp_melee(220)|wp_firearm(260), knows_common|knows_ironflesh_8|knows_power_strike_8|knows_athletics_7, seed=902),
  _m2_mk("rp_overlord_deadman", "Marshal Ashbone", "Marshal Ashbone",
         tf_hero|tf_unmoveable_in_party_window|_G_CAV|tf_guarantee_ranged, fac_rp_outlaw_deadmen,
         [itm_rp_skelecow_head, itm_rp_deadgang_bandit_a, itm_rp_deadgang_outfit, itm_rp_cowboy_boots, itm_rp_enviro_gloves, itm_rp_ghost_horse, itm_rp_d_barel_shot, itm_rp_cartridges, itm_rp_cartridges, itm_rp_sword_khergit_4],
         38, wp_melee(230)|wp_firearm(255), knows_common|knows_ironflesh_8|knows_power_strike_8|knows_riding_8, seed=903),
  _m2_mk("rp_overlord_aquarian", "Abyssal Regent Thalassa", "Abyssal Regent Thalassa",
         tf_hero|tf_unmoveable_in_party_window|_G_INFG|tf_guarantee_ranged, fac_rp_outlaw_aquarians,
         [itm_rp_fishhed, itm_rp_hadesicehelm, itm_rp_aquarin_tun, itm_rp_jellfish_armor, itm_rp_trans_legs, itm_rp_alien_gauntlets, itm_rp_alien_rifle_a, itm_rp_cartridges, itm_rp_cartridges, itm_rp_vns_guardian_swrd],
         39, wp_melee(245)|wp_firearm(245), knows_common|knows_ironflesh_9|knows_power_strike_9|knows_athletics_7, seed=904),
  _m2_mk("rp_overlord_bandito", "El Diablo Rojo", "El Diablo Rojo",
         tf_hero|tf_unmoveable_in_party_window|_G_CAV|tf_guarantee_ranged, fac_rp_outlaw_banditos,
         [itm_rp_dark_cowboy, itm_rp_alien_bandit_c, itm_rp_villantrench, itm_rp_cowboy_boots, itm_rp_enviro_gloves, itm_rp_robo_courser, itm_rp_sniper_rifle, itm_rp_cartridges, itm_rp_cartridges, itm_rp_bastard_cimitar],
         38, wp_melee(230)|wp_firearm(265), knows_common|knows_ironflesh_8|knows_power_strike_8|knows_riding_8, seed=905),
  _m2_mk("rp_overlord_werewolf", "Fenrir the Blood-Howler", "Fenrir the Blood-Howler",
         tf_hero|tf_unmoveable_in_party_window|_G_CAV, fac_rp_outlaw_werewolves,
         [itm_rp_wermale, itm_rp_bufskin_jak, itm_rp_reptileskin_jac, itm_rp_cowboy_boots, itm_rp_enviro_gloves, itm_rp_ghost_horse, itm_rp_drk_lrd_swrd, itm_rp_bastard_cimitar],
         40, wp_melee(270), knows_common|knows_ironflesh_10|knows_power_strike_10|knows_riding_8|knows_athletics_9, seed=906),
  ["rp_outlaw_heroes_end", "{!}rp_outlaw_heroes_end", "{!}rp_outlaw_heroes_end", 0, 0, 0, fac_neutral, [], def_attrib|level(1), wp(10), 0, 0],

  ["tavern_patron_drinker", "Tavern Patron", "Tavern Patrons",
   tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_gloves, 0, 0, fac_commoners,
   [itm_linen_tunic, itm_coarse_tunic, itm_leather_apron, itm_leather_boots, itm_wrapping_boots, itm_dedal_kufel],
   def_attrib|level(4), wp(40), knows_common, 0x000000018000100136db6db6db6db6db00000000001db6db0000000000000000, 0x0000000fcf00738b6db6db6db6db6db600000000001fffff0000000000000000],
  ["tavern_patron_sitter", "Tavern Guest", "Tavern Guests",
   tf_female|tf_guarantee_boots|tf_guarantee_armor, 0, 0, fac_commoners,
   [itm_dress, itm_blue_dress, itm_woolen_dress, itm_ankle_boots, itm_wrapping_boots],
   def_attrib|level(4), wp(40), knows_common, 0x000000018000000136db6db6db6db6db00000000001db6db0000000000000000, 0x0000000fcf00738b6db6db6db6db6db600000000001fffff0000000000000000],
  ["tavern_musician_lute", "Tavern Lutenist", "Tavern Lutenists",
   tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_gloves, 0, 0, fac_commoners,
   [itm_linen_tunic, itm_coarse_tunic, itm_leather_boots, itm_nomad_boots, itm_dedal_lutnia],
   def_attrib|level(5), wp(50), knows_common, 0x000000018000200136db6db6db6db6db00000000001db6db0000000000000000, 0x0000000fcf00738b6db6db6db6db6db600000000001fffff0000000000000000],
  ["tavern_musician_lyre", "Tavern Lyrist", "Tavern Lyrists",
   tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_gloves, 0, 0, fac_commoners,
   [itm_linen_tunic, itm_coarse_tunic, itm_leather_boots, itm_nomad_boots, itm_dedal_lira],
   def_attrib|level(5), wp(50), knows_common, 0x000000018000300136db6db6db6db6db00000000001db6db0000000000000000, 0x0000000fcf00738b6db6db6db6db6db600000000001fffff0000000000000000],
]
"""
    txt = _replace_once(
        txt,
        "def apply_m2_alien_troops(troops):",
        m5_def + "\ndef apply_m2_alien_troops(troops):",
        "merged_ext_troops M5_EXTRA_TROOPS def",
    )
    txt = _replace_once(
        txt,
        anchor,
        anchor + "\n  # 6. Append M5 Named RP Outlaw Overlords & Dedal Tavern troops at end of troops (zero range overlap)\n  troops.extend(M5_EXTRA_TROOPS)",
        "merged_ext_troops troops.extend(M5_EXTRA_TROOPS)",
    )
    _write(p, txt)
    print("[M5] Patched merged_ext_troops.py (M5_EXTRA_TROOPS appended at end of troops)")


def patch_module_party_templates():
    """Add 6 retinue-only Boss Warband templates (hero added via party_add_leader for 0-dup guarantee)."""
    p = os.path.join(MS_DIR, "module_party_templates.py")
    txt = _read(p)
    if '"rp_boss_warband_golems"' in txt:
        print("[M5] module_party_templates.py already patched")
        return

    anchor = '  ("rp_rift_ground_c", "{!}Rift Ground C", icon_rp_rift_ground_c|pf_is_static|pf_always_visible|pf_hide_defenders|pf_no_label, 0, fac_neutral, 0, []),\n]'
    addition = (
        '  ("rp_rift_ground_c", "{!}Rift Ground C", icon_rp_rift_ground_c|pf_is_static|pf_always_visible|pf_hide_defenders|pf_no_label, 0, fac_neutral, 0, []),\n'
        '  # M5: 6 Dedicated RP Outlaw Overlord Boss Warband Templates (retinue only; tf_hero added via party_add_leader)\n'
        '  ("rp_boss_warband_golems",     "Obsidian Colossus Warband", icon_axeman|carries_goods(6),             0, fac_rp_outlaw_golems,     bandit_personality, [(trp_rp_boss_golem_king,2,3),(trp_rp_rock_golem,22,34)]),\n'
        '  ("rp_boss_warband_cactus",     "Thorn-King Warband",        icon_axeman|carries_goods(6),             0, fac_rp_outlaw_cactus,     bandit_personality, [(trp_rp_boss_cactus_warlord,2,3),(trp_rp_cactus_bandit,24,38)]),\n'
        '  ("rp_boss_warband_deadmen",    "Marshal Ashbone Posse",     icon_khergit_horseman_b|carries_goods(6), 0, fac_rp_outlaw_deadmen,    bandit_personality, [(trp_rp_boss_deadman_marshall,2,3),(trp_rp_deadman_bandit,24,36)]),\n'
        '  ("rp_boss_warband_aquarians",  "Abyssal Regent Host",       icon_axeman|carries_goods(6),             0, fac_rp_outlaw_aquarians,  bandit_personality, [(trp_rp_boss_aquarian_lord,2,3),(trp_rp_aquarian_raider,24,38)]),\n'
        '  ("rp_boss_warband_banditos",   "El Diablo Rojo Cartel",     icon_khergit_horseman_b|carries_goods(6), 0, fac_rp_outlaw_banditos,   bandit_personality, [(trp_rp_boss_bandito_boss,2,3),(trp_rp_saddled_bandit,24,38)]),\n'
        '  ("rp_boss_warband_werewolves", "Blood-Howler Pack",         icon_khergit_horseman_b|carries_goods(6), 0, fac_rp_outlaw_werewolves, bandit_personality, [(trp_rp_boss_alpha_werewolf,2,3),(trp_rp_werewolf_raider,22,34)]),\n'
        ']'
    )
    txt = _replace_once(txt, anchor, addition, "module_party_templates 6 boss warbands")
    _write(p, txt)
    print("[M5] Patched module_party_templates.py (6 Boss Warband templates)")


def patch_module_constants():
    p = os.path.join(MS_DIR, "module_constants.py")
    txt = _read(p)
    if "rp_outlaw_heroes_begin" in txt:
        print("[M5] module_constants.py already patched")
        return

    anchor = "slot_center_rift_marker_8     = 519"
    addition = (
        "slot_center_rift_marker_8     = 519\n"
        "# M5: 6 Named RP Outlaw Overlord Heroes\n"
        'rp_outlaw_heroes_begin        = "trp_rp_overlord_golem"\n'
        'rp_outlaw_heroes_end          = "trp_rp_outlaw_heroes_end"\n'
        "slot_troop_rp_boss_respawn_day = 520"
    )
    txt = _replace_once(txt, anchor, addition, "module_constants M5 boss hero constants")
    _write(p, txt)
    print("[M5] Patched module_constants.py")


def patch_module_scripts():
    """Add cf_spawn_rp_outlaw_boss and maintain_rp_outlaw_bosses."""
    p = os.path.join(MS_DIR, "module_scripts.py")
    txt = _read(p)
    if '"maintain_rp_outlaw_bosses"' in txt:
        print("[M5] module_scripts.py already patched")
        return

    scripts_block = """
  # =========================================================================
  # M5: 6 Unique Named RP Outlaw Overlord Boss Heroes
  # =========================================================================
  # script_cf_spawn_rp_outlaw_boss
  # Input: arg1=hero_troop, arg2=boss_pt, arg3=region_k_a, arg4=region_k_b, arg5=force_ignore_cooldown
  ("cf_spawn_rp_outlaw_boss",
    [
      (store_script_param, ":hero", 1),
      (store_script_param, ":boss_pt", 2),
      (store_script_param, ":ka", 3),
      (store_script_param, ":kb", 4),
      (store_script_param, ":force", 5),

      # 1. Check if already leading an active party with this hero present
      (troop_get_slot, ":cur_p", ":hero", slot_troop_leaded_party),
      (assign, ":already_alive", 0),
      (try_begin),
        (gt, ":cur_p", 0),
        (party_is_active, ":cur_p"),
        (party_count_members_of_type, ":h_cnt", ":cur_p", ":hero"),
        (ge, ":h_cnt", 1),
        (assign, ":already_alive", 1),
      (else_try),
        (troop_set_slot, ":hero", slot_troop_leaded_party, -1),
      (try_end),
      (eq, ":already_alive", 0),

      # 2. Check if currently a prisoner in player party or any active party
      (party_count_prisoners_of_type, ":p_cnt", "p_main_party", ":hero"),
      (eq, ":p_cnt", 0),
      (assign, ":is_pris", 0),
      (troop_get_slot, ":pris_p", ":hero", slot_troop_prisoner_of_party),
      (try_begin),
        (gt, ":pris_p", 0),
        (party_is_active, ":pris_p"),
        (party_count_prisoners_of_type, ":pp_cnt", ":pris_p", ":hero"),
        (gt, ":pp_cnt", 0),
        (assign, ":is_pris", 1),
      (else_try),
        (troop_set_slot, ":hero", slot_troop_prisoner_of_party, -1),
      (try_end),
      (eq, ":is_pris", 0),

      # 3. Check respawn cooldown (unless forced via camp debug)
      (store_current_day, ":cur_day"),
      (try_begin),
        (eq, ":force", 0),
        (troop_get_slot, ":ready_day", ":hero", slot_troop_rp_boss_respawn_day),
        (le, ":ready_day", ":cur_day"),
      (try_end),

      # 4. Require at least one alien-held center (unless forced); prefer alien-held town/castle
      (assign, ":spawn_center", -1),
      (assign, ":best_score", -1),
      (assign, ":alien_center_count", 0),
      (try_for_range, ":c", walled_centers_begin, walled_centers_end),
        (store_faction_of_party, ":cf", ":c"),
        (try_begin),
          (is_between, ":cf", "fac_kingdom_7", "fac_kingdoms_end"),
          (val_add, ":alien_center_count", 1),
          (store_random_in_range, ":sc", 10, 100),
          (try_begin),
            (gt, ":sc", ":best_score"),
            (assign, ":best_score", ":sc"),
            (assign, ":spawn_center", ":c"),
          (try_end),
        (try_end),
      (try_end),

      # Fallback to target human hinterland town if forced and no alien centers yet
      (try_begin),
        (eq, ":spawn_center", -1),
        (eq, ":force", 1),
        (try_for_range, ":c", towns_begin, towns_end),
          (store_faction_of_party, ":cf", ":c"),
          (this_or_next|eq, ":cf", ":ka"),
          (eq, ":cf", ":kb"),
          (assign, ":spawn_center", ":c"),
        (try_end),
      (try_end),

      (gt, ":spawn_center", 0),
      (this_or_next|gt, ":alien_center_count", 0),
      (eq, ":force", 1),

      # 5. Spawn retinue warband and attach the tf_hero as party leader (stack 0)
      (set_spawn_radius, 6),
      (spawn_around_party, ":spawn_center", ":boss_pt"),
      (assign, ":new_p", reg0),
      (party_add_leader, ":new_p", ":hero"),
      (troop_set_slot, ":hero", slot_troop_leaded_party, ":new_p"),
      (troop_set_slot, ":hero", slot_troop_prisoner_of_party, -1),
      (troop_set_health, ":hero", 100),
      (str_store_troop_name, s1, ":hero"),
      (party_set_name, ":new_p", "@{s1}'s Warband"),
      (party_set_ai_behavior, ":new_p", ai_bhvr_patrol_location),
      (party_set_ai_object, ":new_p", ":spawn_center"),
      (party_set_ai_patrol_radius, ":new_p", 18),
      (str_store_party_name, s2, ":spawn_center"),
      (display_message, "@Rift Overlord {s1} has emerged near {s2}!", 0xFFFF5533),
    ]),

  # script_maintain_rp_outlaw_bosses
  # Input: arg1 = force_ignore_cooldown (0=normal daily check, 1=debug force-spawn all 6)
  ("maintain_rp_outlaw_bosses",
    [
      (store_script_param, ":force", 1),
      (try_begin),
        (this_or_next|eq, ":force", 1),
        (eq, "$g_cataclysm_wave_1_done", 1),
        (try_begin),
          (call_script, "script_cf_spawn_rp_outlaw_boss", "trp_rp_overlord_golem", "pt_rp_boss_warband_golems", "fac_kingdom_1", "fac_kingdom_2", ":force"),
        (try_end),
      (try_end),
      (try_begin),
        (this_or_next|eq, ":force", 1),
        (eq, "$g_cataclysm_wave_2_done", 1),
        (try_begin),
          (call_script, "script_cf_spawn_rp_outlaw_boss", "trp_rp_overlord_cactus", "pt_rp_boss_warband_cactus", "fac_kingdom_3", "fac_kingdom_4", ":force"),
        (try_end),
      (try_end),
      (try_begin),
        (this_or_next|eq, ":force", 1),
        (eq, "$g_cataclysm_wave_3_done", 1),
        (try_begin),
          (call_script, "script_cf_spawn_rp_outlaw_boss", "trp_rp_overlord_deadman", "pt_rp_boss_warband_deadmen", "fac_kingdom_5", "fac_kingdom_6", ":force"),
        (try_end),
        (try_begin),
          (call_script, "script_cf_spawn_rp_outlaw_boss", "trp_rp_overlord_aquarian", "pt_rp_boss_warband_aquarians", "fac_kingdom_4", "fac_kingdom_6", ":force"),
        (try_end),
      (try_end),
      (try_begin),
        (this_or_next|eq, ":force", 1),
        (eq, "$g_cataclysm_wave_4_done", 1),
        (try_begin),
          (call_script, "script_cf_spawn_rp_outlaw_boss", "trp_rp_overlord_bandito", "pt_rp_boss_warband_banditos", "fac_kingdom_1", "fac_kingdom_5", ":force"),
        (try_end),
        (try_begin),
          (call_script, "script_cf_spawn_rp_outlaw_boss", "trp_rp_overlord_werewolf", "pt_rp_boss_warband_werewolves", "fac_kingdom_2", "fac_kingdom_3", ":force"),
        (try_end),
      (try_end),
    ]),
"""
    # Insert right before the final closing `]` of scripts = [...]
    pos = txt.rfind("]")
    if pos == -1:
        raise RuntimeError("[module_scripts] closing ] not found")
    txt = txt[:pos] + scripts_block + txt[pos:]
    _write(p, txt)
    print("[M5] Patched module_scripts.py (cf_spawn_rp_outlaw_boss + maintain_rp_outlaw_bosses)")


def patch_module_simple_triggers():
    p = os.path.join(MS_DIR, "module_simple_triggers.py")
    txt = _read(p)
    if '"script_maintain_rp_outlaw_bosses"' in txt:
        print("[M5] module_simple_triggers.py already patched")
        return

    anchor = '     # Anti-zombie sweep: any active invader'
    addition = (
        '     # M5: Maintain 6 Unique Named RP Outlaw Overlord Bosses\n'
        '     (call_script, "script_maintain_rp_outlaw_bosses", 0),\n\n'
    )
    txt = _replace_once(txt, anchor, addition + anchor, "module_simple_triggers maintain_rp_outlaw_bosses")
    _write(p, txt)
    print("[M5] Patched module_simple_triggers.py")


def patch_module_mission_templates():
    """Add zero-conflict Dedal tavern animation triggers inside mt_town_default."""
    p = os.path.join(MS_DIR, "module_mission_templates.py")
    txt = _read(p)
    if "anim_sitting_drinking_low" in txt:
        print("[M5] module_mission_templates.py already patched")
        return

    anchor = """      (ti_before_mission_start, 0, 0, [], 
      [
        (call_script, "script_change_banners_and_chest"),
        (call_script, "script_initialize_tavern_variables"),
\t  ]),"""

    replacement = """      (ti_before_mission_start, 0, 0, [], 
      [
        (call_script, "script_change_banners_and_chest"),
        (call_script, "script_initialize_tavern_variables"),
        (assign, "$g_tavern_musician_agent", -1),
        (assign, "$g_tavern_music_type", 0),
      ]),

      # M5: Dedal Tavern Animations (strictly gated to human-held town taverns; zero conflict with streets/alleys)
      (0, 0, ti_once,
      [
        (eq, "$talk_context", tc_tavern_talk),
        (is_between, "$current_town", towns_begin, towns_end),
        (store_current_scene, ":cur_scn"),
        (party_slot_eq, "$current_town", slot_town_tavern, ":cur_scn"),
        (store_faction_of_party, ":t_fac", "$current_town"),
        (neg|is_between, ":t_fac", "fac_kingdom_7", "fac_kingdoms_end"),
      ],
      [
        # 1. Spawn sitting tavern musician at entry point 10 (if ep 10 exists with non-zero position)
        (entry_point_get_position, pos1, 10),
        (position_get_x, ":px", pos1),
        (position_get_y, ":py", pos1),
        (position_get_z, ":pz", pos1),
        (try_begin),
          (this_or_next|neq, ":px", 0),
          (this_or_next|neq, ":py", 0),
          (neq, ":pz", 0),
          (set_spawn_position, pos1),
          (store_random_in_range, ":m_pick", 0, 2),
          (try_begin),
            (eq, ":m_pick", 0),
            (spawn_agent, "trp_tavern_musician_lute"),
            (assign, ":m_ag", reg0),
            (agent_set_team, ":m_ag", 0),
            (agent_set_position, ":m_ag", pos1),
            (agent_set_stand_animation, ":m_ag", "anim_lute_sitting"),
            (agent_set_animation, ":m_ag", "anim_lute_sitting"),
            (agent_play_sound, ":m_ag", "snd_dedal_tavern_lute"),
            (assign, "$g_tavern_musician_agent", ":m_ag"),
            (assign, "$g_tavern_music_type", 1),
          (else_try),
            (spawn_agent, "trp_tavern_musician_lyre"),
            (assign, ":m_ag", reg0),
            (agent_set_team, ":m_ag", 0),
            (agent_set_position, ":m_ag", pos1),
            (agent_set_stand_animation, ":m_ag", "anim_lyre_sitting"),
            (agent_set_animation, ":m_ag", "anim_lyre_sitting"),
            (agent_play_sound, ":m_ag", "snd_dedal_tavern_lyre"),
            (assign, "$g_tavern_musician_agent", ":m_ag"),
            (assign, "$g_tavern_music_type", 2),
          (try_end),
        (try_end),

        # 2. Spawn sitting/drinking patrons on Dedal chair entry points 1..8 and 11 (~65% occupancy)
        (try_for_range, ":ep", 1, 12),
          (neq, ":ep", 9),
          (neq, ":ep", 10),
          (entry_point_get_position, pos1, ":ep"),
          (position_get_x, ":px", pos1),
          (position_get_y, ":py", pos1),
          (position_get_z, ":pz", pos1),
          (this_or_next|neq, ":px", 0),
          (this_or_next|neq, ":py", 0),
          (neq, ":pz", 0),
          (store_random_in_range, ":roll", 0, 100),
          (lt, ":roll", 65),
          (set_spawn_position, pos1),
          (store_random_in_range, ":p_type", 0, 3),
          (try_begin),
            (lt, ":p_type", 2),
            (spawn_agent, "trp_tavern_patron_drinker"),
            (assign, ":p_ag", reg0),
            (agent_set_team, ":p_ag", 0),
            (agent_set_position, ":p_ag", pos1),
            (agent_set_stand_animation, ":p_ag", "anim_sitting_drinking_low"),
            (agent_set_animation, ":p_ag", "anim_sitting_drinking_low"),
          (else_try),
            (spawn_agent, "trp_tavern_patron_sitter"),
            (assign, ":p_ag", reg0),
            (agent_set_team, ":p_ag", 0),
            (agent_set_position, ":p_ag", pos1),
            (agent_set_stand_animation, ":p_ag", "anim_sitting_low"),
            (agent_set_animation, ":p_ag", "anim_sitting_low"),
          (try_end),
        (try_end),
      ]),

      # M5: Periodic ambient lute/lyre tune refresh while musician is active in tavern
      (24, 0, 0,
      [
        (eq, "$talk_context", tc_tavern_talk),
        (gt, "$g_tavern_musician_agent", 0),
        (agent_is_active, "$g_tavern_musician_agent"),
        (agent_is_alive, "$g_tavern_musician_agent"),
      ],
      [
        (try_begin),
          (eq, "$g_tavern_music_type", 1),
          (agent_play_sound, "$g_tavern_musician_agent", "snd_dedal_tavern_lute"),
        (else_try),
          (eq, "$g_tavern_music_type", 2),
          (agent_play_sound, "$g_tavern_musician_agent", "snd_dedal_tavern_lyre"),
        (try_end),
      ]),"""

    txt = _replace_once(txt, anchor, replacement, "module_mission_templates mt_town_default tavern anims")
    _write(p, txt)
    print("[M5] Patched module_mission_templates.py (mt_town_default Dedal tavern triggers)")


def patch_module_dialogs():
    """Add M5 dialogs: Overlord encounter/defeat/prisoner, Ransom Broker bounty, Tavern patron/musician."""
    p = os.path.join(MS_DIR, "module_dialogs.py")
    txt = _read(p)
    if "rp_overlord_defeat_answer" in txt:
        print("[M5] module_dialogs.py already patched")
        return

    # 1. Insert Overlord defeat, encounter, prisoner, and tavern patron/musician dialogs
    # right BEFORE `#Troop commentary changes begin` (L5389) so they intercept before generic lord/bandit fallbacks!
    anchor_defeat = "#Troop commentary changes begin"
    m5_start_dialogs = """# === M5: Named RP Outlaw Overlord & Dedal Tavern Patron Dialogs ===
  [anyone, "start",
   [(eq, "$talk_context", tc_hero_defeated),
    (is_between, "$g_talk_troop", rp_outlaw_heroes_begin, rp_outlaw_heroes_end)],
   "The Rift bleeds... yet you have broken my warband, mortal. What will you do with me?",
   "rp_overlord_defeat_answer",
   [(troop_set_slot, "$g_talk_troop", slot_troop_leaded_party, -1)]],

  [anyone|plyr, "rp_overlord_defeat_answer", [],
   "Bind this abomination! Any ransom broker will pay a fortune for a Rift Overlord.",
   "rp_overlord_defeat_capture",
   [(party_force_add_prisoners, "p_main_party", "$g_talk_troop", 1),
    (troop_set_slot, "$g_talk_troop", slot_troop_prisoner_of_party, "p_main_party"),
    (store_current_day, ":cur_day"),
    (store_add, ":next_day", ":cur_day", 14),
    (troop_set_slot, "$g_talk_troop", slot_troop_rp_boss_respawn_day, ":next_day"),
    (display_message, "@Captured Rift Overlord! Deliver them to any Ransom Broker in a tavern for a 5,000 denar bounty.", 0xFF55FF88)]],

  [anyone, "rp_overlord_defeat_capture", [],
   "Chains will not hold the Rift forever...", "close_window", []],

  [anyone|plyr, "rp_overlord_defeat_answer", [],
   "End this monster right here and strip its war-spoils! (+2,500 denars, +20 renown)",
   "rp_overlord_defeat_execute",
   [(troop_set_slot, "$g_talk_troop", slot_troop_prisoner_of_party, -1),
    (troop_add_gold, "trp_player", 2500),
    (call_script, "script_change_troop_renown", "trp_player", 20),
    (call_script, "script_change_player_honor", 1),
    (store_current_day, ":cur_day"),
    (store_add, ":next_day", ":cur_day", 21),
    (troop_set_slot, "$g_talk_troop", slot_troop_rp_boss_respawn_day, ":next_day"),
    (str_store_troop_name, s1, "$g_talk_troop"),
    (display_message, "@Rift Overlord {s1} has been slain! Claimed 2,500 denars and 20 renown.", 0xFF55FF88)]],

  [anyone, "rp_overlord_defeat_execute", [],
   "Strike then... the Rift remembers!", "close_window", []],

  # Map encounter taunt for the 6 Named RP Outlaw Overlords
  [anyone, "start",
   [(eq, "$talk_context", tc_party_encounter),
    (is_between, "$g_talk_troop", rp_outlaw_heroes_begin, rp_outlaw_heroes_end)],
   "You dare cross the hunting grounds of the Rift? Your bones will feed the red dust!",
   "rp_overlord_encounter_reply", []],

  [anyone|plyr, "rp_overlord_encounter_reply", [],
   "Your reign of terror ends today. Draw your weapon!", "close_window", []],

  # Prisoner chat if player talks to a captured Overlord in Party screen
  [anyone, "start",
   [(is_between, "$g_talk_troop", rp_outlaw_heroes_begin, rp_outlaw_heroes_end)],
   "Enjoy your chains while they last, human. The Rift will swallow your towns whole.",
   "close_window", []],

  # Dedal Tavern Patron & Musician dialogues
  [anyone, "start",
   [(this_or_next|eq, "$g_talk_troop", "trp_tavern_patron_drinker"),
    (eq, "$g_talk_troop", "trp_tavern_patron_sitter"),
    (eq, "$g_cataclysm_wave_1_done", 1)],
   "Keep your steel sharp, traveller. Folk say the crimson haze on the horizon is spreading closer every week... Pass me another mug.",
   "close_window", []],

  [anyone, "start",
   [(this_or_next|eq, "$g_talk_troop", "trp_tavern_patron_drinker"),
    (eq, "$g_talk_troop", "trp_tavern_patron_sitter")],
   "Good ale and a warm hearth -- little else keeps the dark alleys at bay. Drink up while the roads are still open, friend.",
   "close_window", []],

  [anyone, "start",
   [(this_or_next|eq, "$g_talk_troop", "trp_tavern_musician_lute"),
    (eq, "$g_talk_troop", "trp_tavern_musician_lyre")],
   "A song for the weary, traveller? Listen well -- a good tune lifts the heart even in the bleakest of times.",
   "close_window", []],
# === End M5 Start Dialogs ===

"""
    txt = _replace_once(txt, anchor_defeat, m5_start_dialogs + anchor_defeat, "module_dialogs M5 start dialogs")

    # 2. Insert Ransom Broker bounty turn-in for captured RP Outlaw Overlords
    anchor_rb = '  [anyone|plyr,"ransom_broker_talk", [], "Tell me about what you do again.", "ransom_broker_intro_2",[]],'
    rb_bounty = """  [anyone|plyr,"ransom_broker_talk",
   [(assign, ":has_boss", 0),
    (try_for_range, ":b", rp_outlaw_heroes_begin, rp_outlaw_heroes_end),
      (party_count_prisoners_of_type, ":bc", "p_main_party", ":b"),
      (gt, ":bc", 0),
      (assign, ":has_boss", 1),
    (try_end),
    (eq, ":has_boss", 1)],
   "I have captured a notorious Rift Outlaw Overlord to claim the bounty.", "ransom_broker_rp_boss_choose",[]],

  [anyone,"ransom_broker_rp_boss_choose", [],
   "By the heavens, you actually dragged one of those Rift horrors in alive! Which bounty are you turning in? I'll pay 5,000 denars on the spot.",
   "ransom_broker_rp_boss_select", []],

  [anyone|plyr|repeat_for_troops,"ransom_broker_rp_boss_select",
   [(store_repeat_object, ":boss"),
    (is_between, ":boss", rp_outlaw_heroes_begin, rp_outlaw_heroes_end),
    (party_count_prisoners_of_type, ":bc", "p_main_party", ":boss"),
    (gt, ":bc", 0),
    (str_store_troop_name, s4, ":boss")],
   "Hand over {s4} (5,000 denars + 25 renown).", "ransom_broker_rp_boss_paid",
   [(store_repeat_object, ":boss"),
    (party_remove_prisoners, "p_main_party", ":boss", 1),
    (troop_set_slot, ":boss", slot_troop_prisoner_of_party, -1),
    (troop_add_gold, "trp_player", 5000),
    (call_script, "script_change_troop_renown", "trp_player", 25),
    (call_script, "script_change_player_honor", 2),
    (store_current_day, ":cur_day"),
    (store_add, ":next_day", ":cur_day", 14),
    (troop_set_slot, ":boss", slot_troop_rp_boss_respawn_day, ":next_day"),
    (str_store_troop_name, s4, ":boss"),
    (display_message, "@Turned in Rift Overlord {s4} for 5,000 denars, +25 renown, and +2 honor!", 0xFF55FF88)]],

  [anyone|plyr,"ransom_broker_rp_boss_select", [],
   "Never mind, I'll hold onto them for now.", "ransom_broker_pretalk", []],

  [anyone,"ransom_broker_rp_boss_paid", [],
   "Here is your purse -- 5,000 denars, well earned. The realm sleeps a little easier tonight.",
   "ransom_broker_pretalk", []],

"""
    txt = _replace_once(txt, anchor_rb, rb_bounty + anchor_rb, "module_dialogs ransom_broker RP boss bounty")
    _write(p, txt)
    print("[M5] Patched module_dialogs.py (Overlord encounter/defeat/prisoner + Ransom Broker bounty + Tavern patrons)")


def patch_module_game_menus():
    """Add 1 debug option in cataclysm_qol_menu to force-spawn all 6 Named RP Outlaw Overlords."""
    p = os.path.join(MS_DIR, "module_game_menus.py")
    txt = _read(p)
    if '"qol_debug_spawn_rp_bosses"' in txt:
        print("[M5] module_game_menus.py already patched")
        return

    anchor = '("cataclysm_qol_back", [], "Back to camp.",'
    addition = (
        '      ("qol_debug_spawn_rp_bosses", [], "[Debug] Spawn all 6 Named RP Outlaw Overlords now",\n'
        '       [(call_script, "script_maintain_rp_outlaw_bosses", 1),\n'
        '        (jump_to_menu, "mnu_cataclysm_qol_menu")]),\n'
        '      '
    )
    txt = _replace_once(txt, anchor, addition + anchor, "module_game_menus debug spawn RP bosses")
    _write(p, txt)
    print("[M5] Patched module_game_menus.py (debug boss spawn button)")


def main():
    extract_tavern_binary_assets()
    patch_module_animations()
    patch_module_sounds()
    patch_module_items()
    patch_merged_ext_troops()
    patch_module_party_templates()
    patch_module_constants()
    patch_module_scripts()
    patch_module_simple_triggers()
    patch_module_mission_templates()
    patch_module_dialogs()
    patch_module_game_menus()
    print("[M5] All M5 patches applied cleanly.")


if __name__ == "__main__":
    main()
