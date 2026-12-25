#!/usr/bin/env python3
"""
Milestone M3 & M4: Cataclysm 4-Wave Invasion Engine, Land & War 0.62.016 Anti-Zombie,
Dynamic Center Culture + Merchant Flush/Restock, 6 Independent RP Catastrophe Roamers,
3 Zero-Risk QoL Features, and 3-Layer Dynamic Cataclysm Terrain/Atmosphere Overhaul.

Pure ModuleSystem .py source transformations (zero WSE2 dependency).
Called by expand_14_kingdoms.apply_14_kingdoms(...) right before _pregenerate_ids(ms_dir).
"""

import os
import re


def _read(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def _replace_once(text, old, new, label):
    assert old in text, f"[cataclysm_m3_m4] Anchor not found ({label}): {old[:120]!r}"
    return text.replace(old, new, 1)


# ---------------------------------------------------------------------------
# 1. Constants (Slots for M3/M4)
# ---------------------------------------------------------------------------

def patch_m3_m4_constants(ms_dir):
    cp = os.path.join(ms_dir, "module_constants.py")
    txt = _read(cp)
    if "slot_center_is_rift_corrupted" in txt:
        return
    extra = (
        "\n# V2.1 M3/M4 Cataclysm & Dynamic Rift Terrain slots\n"
        "slot_faction_invasion_host    = 260\n"
        "slot_faction_cataclysm_wave   = 261\n"
        "slot_center_is_rift_corrupted = 510\n"
        "slot_center_original_icon     = 511\n"
        "slot_center_rift_marker_1     = 512\n"
        "slot_center_rift_marker_2     = 513\n"
        "slot_center_rift_marker_3     = 514\n"
        "slot_center_rift_marker_4     = 515\n"
        "slot_center_rift_marker_5     = 516\n"
        "slot_center_rift_marker_6     = 517\n"
        "slot_center_rift_marker_7     = 518\n"
        "slot_center_rift_marker_8     = 519\n"
    )
    _write(cp, txt.rstrip() + "\n" + extra)


# ---------------------------------------------------------------------------
# 2. Map Icons & Scene Props & Party Templates (M4 Visual Rift Corruption)
# ---------------------------------------------------------------------------

def patch_m4_icons_props_templates(ms_dir):
    # A. module_map_icons.py: corrupted center icons + static alien spire rift marker
    mip = os.path.join(ms_dir, "module_map_icons.py")
    mtxt = _read(mip)
    if '"rp_rift_marker"' not in mtxt:
        idx = mtxt.rfind("]")
        assert idx != -1, "Could not locate closing ']' in module_map_icons.py"
        add_icons = (
            '  # V2.1 M4 Dynamic Cataclysm world-map corruption icons\n'
            '  ("rp_rift_town", mcn_no_shadow, "map_town_steppe_a", 0.38, 0),\n'
            '  ("rp_rift_castle", mcn_no_shadow, "map_bandit_lair", 0.48, 0),\n'
            '  ("rp_rift_village", mcn_no_shadow, "map_village_burnt_a", 0.46, 0),\n'
            '  ("rp_rift_marker", mcn_no_shadow, "rp_mars_tree_e_1", 0.11, 0),\n'
            '  ("rp_rift_ground_a", mcn_no_shadow, "rp_rift_patch_a", 1.0, 0),\n'
            '  ("rp_rift_ground_b", mcn_no_shadow, "rp_rift_patch_b", 1.0, 0),\n'
            '  ("rp_rift_ground_c", mcn_no_shadow, "rp_rift_patch_c", 1.0, 0),\n'
        )
        mtxt = mtxt[:idx] + add_icons + mtxt[idx:]
        _write(mip, mtxt)

    # B. module_scene_props.py: battlefield rift spore-trees & Martian rocks for dynamic spawning
    spp = os.path.join(ms_dir, "module_scene_props.py")
    stxt = _read(spp)
    if '"rp_rift_tree_a"' not in stxt:
        idx = stxt.rfind("]")
        assert idx != -1, "Could not locate closing ']' in module_scene_props.py"
        add_props = (
            '  # V2.1 M4 Dynamic Cataclysm battlefield rift props (non-blocking visual overgrowth)\n'
            '  ("rp_rift_tree_a", 0, "rp_mars_tree_e_1", "0", []),\n'
            '  ("rp_rift_tree_b", 0, "rp_mars_tree_f_1", "0", []),\n'
            '  ("rp_rift_rock_a", 0, "rp_mars_rock_c", "0", []),\n'
        )
        stxt = stxt[:idx] + add_props + stxt[idx:]
        _write(spp, stxt)

    # C. module_party_templates.py: static visual-only world map rift marker template
    ptp = os.path.join(ms_dir, "module_party_templates.py")
    ptxt = _read(ptp)
    if '"rp_rift_marker"' not in ptxt:
        idx = ptxt.rfind("]")
        assert idx != -1, "Could not locate closing ']' in module_party_templates.py"
        add_pt = (
            '  # V2.1 M4 Static non-interactive world-map rift corruption visual marker\n'
            '  ("rp_rift_marker", "{!}Rift Spore", icon_rp_rift_marker|pf_is_static|pf_always_visible|pf_hide_defenders|pf_no_label, 0, fac_neutral, 0, []),\n'
            '  ("rp_rift_ground_a", "{!}Rift Ground A", icon_rp_rift_ground_a|pf_is_static|pf_always_visible|pf_hide_defenders|pf_no_label, 0, fac_neutral, 0, []),\n'
            '  ("rp_rift_ground_b", "{!}Rift Ground B", icon_rp_rift_ground_b|pf_is_static|pf_always_visible|pf_hide_defenders|pf_no_label, 0, fac_neutral, 0, []),\n'
            '  ("rp_rift_ground_c", "{!}Rift Ground C", icon_rp_rift_ground_c|pf_is_static|pf_always_visible|pf_hide_defenders|pf_no_label, 0, fac_neutral, 0, []),\n'
        )
        ptxt = ptxt[:idx] + add_pt + ptxt[idx:]
        _write(ptp, ptxt)


# ---------------------------------------------------------------------------
# 3. Core Scripts: Cataclysm Waves, Anti-Zombie, Culture+Merchant Sync,
#    Dynamic Rift Terrain/Atmosphere, and QoL Helpers
# ---------------------------------------------------------------------------

def patch_m3_m4_scripts(ms_dir):
    sp = os.path.join(ms_dir, "module_scripts.py")
    txt = _read(sp)

    # 3.1 Fix refresh_center_armories / weaponsmiths / stables to use CURRENT owner faction
    #     (fallback to slot_center_original_faction when owned by player/non-NPC faction)
    #     so captured towns stock the conquering faction's equipment (Alien RP vs Human CDA/DD)!
    old_orig_fac = '(party_get_slot, ":cur_faction", ":cur_town", slot_center_original_faction),'
    new_curr_fac = (
        '(store_faction_of_party, ":cur_faction", ":cur_town"),\n'
        '      (try_begin),\n'
        '        (neg|is_between, ":cur_faction", npc_kingdoms_begin, npc_kingdoms_end),\n'
        '        (party_get_slot, ":cur_faction", ":cur_town", slot_center_original_faction),\n'
        '      (try_end),'
    )
    assert txt.count(old_orig_fac) >= 3, f"Expected >=3 slot_center_original_faction in refresh_center_*, got {txt.count(old_orig_fac)}"
    txt = txt.replace(old_orig_fac, new_curr_fac)

    # 3.2 Hook script_convert_center_culture_to_owner at the end of give_center_to_faction_aux
    #     (fires for every center capture/transfer once game_start finishes: $g_cataclysm_initialized == 1)
    if '"script_convert_center_culture_to_owner"' not in txt:
        give_anchor = (
            '      (try_for_range, ":other_center", centers_begin, centers_end),\n'
            '        (party_slot_eq, ":other_center", slot_village_bound_center, ":center_no"),\n'
            '        (call_script, "script_give_center_to_faction_aux", ":other_center", ":faction_no"),\n'
            '      (try_end),\n'
            '  ]),'
        )
        give_repl = (
            '      (try_for_range, ":other_center", centers_begin, centers_end),\n'
            '        (party_slot_eq, ":other_center", slot_village_bound_center, ":center_no"),\n'
            '        (call_script, "script_give_center_to_faction_aux", ":other_center", ":faction_no"),\n'
            '      (try_end),\n'
            '      (try_begin),\n'
            '        (eq, "$g_cataclysm_initialized", 1),\n'
            '        (call_script, "script_convert_center_culture_to_owner", ":center_no", ":faction_no"),\n'
            '      (try_end),\n'
            '  ]),'
        )
        txt = _replace_once(txt, give_anchor, give_repl, "give_center_to_faction_aux -> convert_center_culture_to_owner")

    # 3.3 Initialize M3/M4 globals at end of game_start (right before end of game_start script)
    if '# V2.1 M3/M4 Cataclysm & QoL globals initialization' not in txt:
        # Locate the end of game_start right before the next script ("game_quick_start")
        gs_end_anchor = '  #script_game_quick_start'
        m_gs = re.search(r'(\n\s*\]\),\s*\n\s*#script_game_quick_start)', txt)
        assert m_gs, "Could not locate end of game_start before game_quick_start"
        gs_init = (
            '\n      # V2.1 M3/M4 Cataclysm & QoL globals initialization\n'
            '      (assign, "$g_cataclysm_paused", 0),\n'
            '      (assign, "$g_cataclysm_day_offset", 0),\n'
            '      (assign, "$g_cataclysm_wave_1_done", 0),\n'
            '      (assign, "$g_cataclysm_wave_2_done", 0),\n'
            '      (assign, "$g_cataclysm_wave_3_done", 0),\n'
            '      (assign, "$g_cataclysm_wave_4_done", 0),\n'
            '      (assign, "$g_cataclysm_battle_active", 0),\n'
            '      (assign, "$g_qol_auto_buy_food", 0),\n'
            '      (assign, "$g_qol_auto_sell_threshold", 300),\n'
            '      (try_for_range, ":c_init", centers_begin, centers_end),\n'
            '        (party_get_icon, ":orig_ic", ":c_init"),\n'
            '        (party_set_slot, ":c_init", slot_center_original_icon, ":orig_ic"),\n'
            '        (party_set_slot, ":c_init", slot_center_is_rift_corrupted, 0),\n'
            '        (try_for_range, ":ms_i", slot_center_rift_marker_1, slot_center_rift_marker_8 + 1),\n'
            '          (party_set_slot, ":c_init", ":ms_i", -1),\n'
            '        (try_end),\n'
            '      (try_end),\n'
            '      (assign, "$g_cataclysm_initialized", 1),\n'
        )
        txt = txt[:m_gs.start()] + gs_init + txt[m_gs.start():]

    # 3.4 Land & War 0.62.016 Anti-Zombie Hook 1: game_event_battle_end
    #     When an invader lord loses their party and their invading kingdom holds 0 centers, mark slot_troop_no_respawn = 1
    if 'slot_troop_no_respawn' not in txt:
        gebe_anchor = '          (troop_set_slot, ":cur_troop", slot_troop_leaded_party, -1),'
        gebe_repl = (
            '          (troop_set_slot, ":cur_troop", slot_troop_leaded_party, -1),\n'
            '          # V2.1 M3 Land & War 0.62.016 Anti-Zombie: lock respawn if invading kingdom holds 0 centers\n'
            '          (try_begin),\n'
            '            (store_troop_faction, ":z_fac", ":cur_troop"),\n'
            '            (faction_slot_eq, ":z_fac", slot_faction_is_invader, 1),\n'
            '            (assign, ":z_centers", 0),\n'
            '            (try_for_range, ":zc", centers_begin, centers_end),\n'
            '              (store_faction_of_party, ":zc_fac", ":zc"),\n'
            '              (eq, ":zc_fac", ":z_fac"),\n'
            '              (val_add, ":z_centers", 1),\n'
            '            (try_end),\n'
            '            (eq, ":z_centers", 0),\n'
            '            (troop_set_slot, ":cur_troop", slot_troop_no_respawn, 1),\n'
            '          (try_end),'
        )
        txt = _replace_once(txt, gebe_anchor, gebe_repl, "game_event_battle_end anti-zombie mark")

    # 3.5 Land & War 0.62.016 Anti-Zombie Hook 3: change_troop_faction clears slot_troop_no_respawn
    ctf_anchor = '      (store_script_param_1, ":troop_no"),\n      (store_script_param_2, ":faction_no"),\n      (try_begin),\n        #Reactivating inactive or defeated faction'
    ctf_repl = (
        '      (store_script_param_1, ":troop_no"),\n'
        '      (store_script_param_2, ":faction_no"),\n'
        '      (troop_set_slot, ":troop_no", slot_troop_no_respawn, 0),\n'
        '      (try_begin),\n'
        '        #Reactivating inactive or defeated faction'
    )
    txt = _replace_once(txt, ctf_anchor, ctf_repl, "change_troop_faction clear no_respawn")

    # 3.6 Cross-Race Defection Isolation in lord_find_alternative_faction
    #     Human lords (K1..K6) never defect to Alien kingdoms (K7..K14); Alien lords never defect to Human kingdoms!
    lfa_anchor = '	    (faction_slot_eq, ":faction_no", slot_faction_state, sfs_active),\n	    (assign, ":number_of_walled_centers", 0),'
    lfa_repl = (
        '	    (faction_slot_eq, ":faction_no", slot_faction_state, sfs_active),\n'
        '	    # V2.1 M3 Cross-race defection isolation (Humans K1..K6 vs Aliens K7..K14)\n'
        '	    (assign, ":orig_is_alien", 0),\n'
        '	    (try_begin),\n'
        '	      (is_between, ":orig_faction", "fac_kingdom_7", "fac_kingdoms_end"),\n'
        '	      (assign, ":orig_is_alien", 1),\n'
        '	    (try_end),\n'
        '	    (assign, ":cand_is_alien", 0),\n'
        '	    (try_begin),\n'
        '	      (is_between, ":faction_no", "fac_kingdom_7", "fac_kingdoms_end"),\n'
        '	      (assign, ":cand_is_alien", 1),\n'
        '	    (try_end),\n'
        '	    (eq, ":orig_is_alien", ":cand_is_alien"),\n'
        '	    (assign, ":number_of_walled_centers", 0),'
    )
    txt = _replace_once(txt, lfa_anchor, lfa_repl, "lord_find_alternative_faction cross-race guard")

    # 3.7 M4 Dynamic Cataclysm Battlefield Hijacking in setup_random_scene
    #     - Rift/Alien zone -> force scn_random_scene_desert_forest (36 RP alien trees/rocks) + cloud=98 (sf_clouds_3 blood moon!)
    #     - Normal human zone -> redirect accidental rt_desert_forest back to scn_random_scene_desert + keep cloud < 75 (0% blood moon!)
    srs_anchor = '      (jump_to_scene,":scene_to_use"),\n  ]),'
    srs_repl = (
        '      # V2.1 M4 Dynamic Cataclysm Terrain & Blood-Moon Skybox Hijack\n'
        '      (call_script, "script_check_battle_is_cataclysm_rift"),\n'
        '      (try_begin),\n'
        '        (eq, reg0, 1),\n'
        '        (assign, ":scene_to_use", "scn_random_scene_desert_forest"),\n'
        '        (assign, "$g_cataclysm_battle_active", 1),\n'
        '        (set_global_cloud_amount, 98),\n'
        '      (else_try),\n'
        '        (assign, "$g_cataclysm_battle_active", 0),\n'
        '        (try_begin),\n'
        '          (eq, ":scene_to_use", "scn_random_scene_desert_forest"),\n'
        '          (assign, ":scene_to_use", "scn_random_scene_desert"),\n'
        '        (try_end),\n'
        '        (store_random_in_range, ":safe_cloud", 15, 65),\n'
        '        (set_global_cloud_amount, ":safe_cloud"),\n'
        '      (try_end),\n'
        '      (jump_to_scene,":scene_to_use"),\n'
        '  ]),'
    )
    txt = _replace_once(txt, srs_anchor, srs_repl, "setup_random_scene M4 rift hijack")

    # 3.8 Append all new M3 & M4 scripts right before closing "]" of scripts list
    if '"launch_alien_kingdom_invasion"' not in txt:
        new_scripts = '''
  # =========================================================================
  # V2.1 M3 & M4: Cataclysm Invasion, Culture/Shop Sync, 6 Roamers, QoL & Dynamic Rift Terrain
  # =========================================================================

  # script_refresh_single_town_merchants
  # Input: arg1 = town_no
  ("refresh_single_town_merchants",
    [
      (store_script_param_1, ":cur_town"),
      (try_begin),
        (is_between, ":cur_town", towns_begin, towns_end),
        (store_faction_of_party, ":cur_faction", ":cur_town"),
        (try_begin),
          (neg|is_between, ":cur_faction", npc_kingdoms_begin, npc_kingdoms_end),
          (party_get_slot, ":cur_faction", ":cur_town", slot_center_original_faction),
        (try_end),
        (reset_item_probabilities, 100),
        (set_merchandise_modifier_quality, 150),

        # 1. Armorer
        (party_get_slot, ":m_arm", ":cur_town", slot_town_armorer),
        (try_begin),
          (gt, ":m_arm", 0),
          (troop_clear_inventory, ":m_arm"),
          (troop_add_merchandise_with_faction, ":m_arm", ":cur_faction", itp_type_body_armor, 16),
          (troop_add_merchandise_with_faction, ":m_arm", ":cur_faction", itp_type_head_armor, 16),
          (troop_add_merchandise_with_faction, ":m_arm", ":cur_faction", itp_type_foot_armor, 8),
          (troop_add_merchandise_with_faction, ":m_arm", ":cur_faction", itp_type_hand_armor, 4),
          (troop_ensure_inventory_space, ":m_arm", merchant_inventory_space),
          (troop_sort_inventory, ":m_arm"),
        (try_end),

        # 2. Weaponsmith (with firearms & ammo)
        (party_get_slot, ":m_wpn", ":cur_town", slot_town_weaponsmith),
        (try_begin),
          (gt, ":m_wpn", 0),
          (troop_clear_inventory, ":m_wpn"),
          (troop_add_merchandise_with_faction, ":m_wpn", ":cur_faction", itp_type_one_handed_wpn, 5),
          (troop_add_merchandise_with_faction, ":m_wpn", ":cur_faction", itp_type_two_handed_wpn, 5),
          (troop_add_merchandise_with_faction, ":m_wpn", ":cur_faction", itp_type_polearm, 5),
          (troop_add_merchandise_with_faction, ":m_wpn", ":cur_faction", itp_type_shield, 6),
          (troop_add_merchandise_with_faction, ":m_wpn", ":cur_faction", itp_type_bow, 4),
          (troop_add_merchandise_with_faction, ":m_wpn", ":cur_faction", itp_type_crossbow, 3),
          (troop_add_merchandise_with_faction, ":m_wpn", ":cur_faction", itp_type_thrown, 5),
          (troop_add_merchandise_with_faction, ":m_wpn", ":cur_faction", itp_type_arrows, 2),
          (troop_add_merchandise_with_faction, ":m_wpn", ":cur_faction", itp_type_bolts, 2),
          (troop_add_merchandise_with_faction, ":m_wpn", ":cur_faction", itp_type_pistol, 3),
          (troop_add_merchandise_with_faction, ":m_wpn", ":cur_faction", itp_type_musket, 3),
          (troop_add_merchandise_with_faction, ":m_wpn", ":cur_faction", itp_type_bullets, 2),
          (troop_ensure_inventory_space, ":m_wpn", merchant_inventory_space),
          (troop_sort_inventory, ":m_wpn"),
        (try_end),

        # 3. Horse Merchant
        (party_get_slot, ":m_hrs", ":cur_town", slot_town_horse_merchant),
        (try_begin),
          (gt, ":m_hrs", 0),
          (troop_clear_inventory, ":m_hrs"),
          (troop_add_merchandise_with_faction, ":m_hrs", ":cur_faction", itp_type_horse, 5),
          (troop_ensure_inventory_space, ":m_hrs", 65),
          (troop_sort_inventory, ":m_hrs"),
        (try_end),

        # 4. Goods Merchant
        (party_get_slot, ":m_gds", ":cur_town", slot_town_merchant),
        (try_begin),
          (gt, ":m_gds", 0),
          (troop_clear_inventory, ":m_gds"),
          (troop_add_merchandise_with_faction, ":m_gds", ":cur_faction", itp_type_goods, 20),
          (troop_ensure_inventory_space, ":m_gds", merchant_inventory_space),
          (troop_sort_inventory, ":m_gds"),
        (try_end),
      (try_end),
    ]),

  # script_set_center_rift_corruption
  # Input: arg1 = center_no, arg2 = 1 (corrupt) or 0 (restore human)
  ("set_center_rift_corruption",
    [
      (store_script_param_1, ":center_no"),
      (store_script_param_2, ":corrupt"),
      (try_begin),
        (eq, ":corrupt", 1),
        (party_set_slot, ":center_no", slot_center_is_rift_corrupted, 1),
        # Swap world-map center icon to corrupted Rift variant
        (try_begin),
          (is_between, ":center_no", towns_begin, towns_end),
          (party_set_icon, ":center_no", "icon_rp_rift_town"),
        (else_try),
          (is_between, ":center_no", castles_begin, castles_end),
          (party_set_icon, ":center_no", "icon_rp_rift_castle"),
        (else_try),
          (is_between, ":center_no", villages_begin, villages_end),
          (party_set_icon, ":center_no", "icon_rp_rift_village"),
        (try_end),
        # Spawn sprawling Martian red-earth ground decal biome + alien spire markers (idempotent)
        (try_begin),
          (is_between, ":center_no", walled_centers_begin, walled_centers_end),
          (try_for_range, ":mslot", slot_center_rift_marker_1, slot_center_rift_marker_8 + 1),
            (party_get_slot, ":mp", ":center_no", ":mslot"),
            (assign, ":need_spawn", 1),
            (try_begin),
              (gt, ":mp", 0),
              (party_is_active, ":mp"),
              (assign, ":need_spawn", 0),
            (try_end),
            (eq, ":need_spawn", 1),
            (try_begin),
              (eq, ":mslot", slot_center_rift_marker_1),
              (set_spawn_radius, 0),
              (spawn_around_party, ":center_no", "pt_rp_rift_ground_a"),
            (else_try),
              (is_between, ":mslot", slot_center_rift_marker_2, slot_center_rift_marker_4),
              (set_spawn_radius, 3),
              (spawn_around_party, ":center_no", "pt_rp_rift_ground_a"),
            (else_try),
              (is_between, ":mslot", slot_center_rift_marker_4, slot_center_rift_marker_6),
              (set_spawn_radius, 5),
              (spawn_around_party, ":center_no", "pt_rp_rift_ground_b"),
            (else_try),
              (eq, ":mslot", slot_center_rift_marker_6),
              (set_spawn_radius, 6),
              (spawn_around_party, ":center_no", "pt_rp_rift_ground_c"),
            (else_try),
              (set_spawn_radius, 3),
              (spawn_around_party, ":center_no", "pt_rp_rift_marker"),
            (try_end),
            (party_set_slot, ":center_no", ":mslot", reg0),
          (try_end),
        (else_try),
          # Bound villages also turn into Martian red-earth pockets so the whole province shifts color
          (is_between, ":center_no", villages_begin, villages_end),
          (try_for_range, ":mslot", slot_center_rift_marker_1, slot_center_rift_marker_4),
            (party_get_slot, ":mp", ":center_no", ":mslot"),
            (assign, ":need_spawn", 1),
            (try_begin),
              (gt, ":mp", 0),
              (party_is_active, ":mp"),
              (assign, ":need_spawn", 0),
            (try_end),
            (eq, ":need_spawn", 1),
            (try_begin),
              (eq, ":mslot", slot_center_rift_marker_1),
              (set_spawn_radius, 0),
              (spawn_around_party, ":center_no", "pt_rp_rift_ground_b"),
            (else_try),
              (eq, ":mslot", slot_center_rift_marker_2),
              (set_spawn_radius, 2),
              (spawn_around_party, ":center_no", "pt_rp_rift_ground_c"),
            (else_try),
              (set_spawn_radius, 2),
              (spawn_around_party, ":center_no", "pt_rp_rift_marker"),
            (try_end),
            (party_set_slot, ":center_no", ":mslot", reg0),
          (try_end),
        (try_end),
      (else_try),
        # Restore human world-map appearance & remove all visual red-earth patches + rift spire markers
        (party_set_slot, ":center_no", slot_center_is_rift_corrupted, 0),
        (party_get_slot, ":orig_ic", ":center_no", slot_center_original_icon),
        (try_begin),
          (gt, ":orig_ic", 0),
          (party_set_icon, ":center_no", ":orig_ic"),
        (try_end),
        (try_for_range, ":mslot", slot_center_rift_marker_1, slot_center_rift_marker_8 + 1),
          (party_get_slot, ":mp", ":center_no", ":mslot"),
          (try_begin),
            (gt, ":mp", 0),
            (party_is_active, ":mp"),
            (remove_party, ":mp"),
          (try_end),
          (party_set_slot, ":center_no", ":mslot", -1),
        (try_end),
      (try_end),
    ]),

  # script_convert_center_culture_to_owner
  # Input: arg1 = center_no, arg2 = new_faction
  # Syncs center culture, immediately flushes & restocks town merchants (V2.1 fix),
  # and toggles M4 world-map Rift corruption dynamically on capture/recapture!
  ("convert_center_culture_to_owner",
    [
      (store_script_param_1, ":center_no"),
      (store_script_param_2, ":new_fac"),
      (try_begin),
        (is_between, ":new_fac", npc_kingdoms_begin, npc_kingdoms_end),
        (faction_get_slot, ":new_cult", ":new_fac", slot_faction_culture),
        (try_begin),
          (gt, ":new_cult", 0),
          (party_set_slot, ":center_no", slot_center_culture, ":new_cult"),
        (try_end),
      (try_end),
      # Flush & restock all 4 merchants if town changed hands
      (try_begin),
        (is_between, ":center_no", towns_begin, towns_end),
        (call_script, "script_refresh_single_town_merchants", ":center_no"),
      (try_end),
      # Toggle M4 world-map Rift corruption (Alien K7..K14 = 1, Human/Player = 0)
      (try_begin),
        (is_between, ":new_fac", "fac_kingdom_7", "fac_kingdoms_end"),
        (call_script, "script_set_center_rift_corruption", ":center_no", 1),
      (else_try),
        (party_slot_eq, ":center_no", slot_center_is_rift_corrupted, 1),
        (call_script, "script_set_center_rift_corruption", ":center_no", 0),
      (try_end),
    ]),

  # script_launch_alien_kingdom_invasion
  # Input: arg1 = alien_fac (fac_kingdom_7..14), arg2 = preferred_host_fac (fac_kingdom_1..6, or -1 for largest human kingdom)
  ("launch_alien_kingdom_invasion",
    [
      (store_script_param_1, ":alien_fac"),
      (store_script_param_2, ":pref_host"),
      (try_begin),
        (is_between, ":alien_fac", "fac_kingdom_7", "fac_kingdoms_end"),
        (neg|faction_slot_eq, ":alien_fac", slot_faction_state, sfs_active),

        # 1. Pick host human kingdom (if preferred_host <= 0, pick human kingdom with most walled centers)
        (assign, ":host_fac", ":pref_host"),
        (try_begin),
          (neg|is_between, ":host_fac", "fac_kingdom_1", "fac_kingdom_7"),
          (assign, ":best_cnt", -1),
          (assign, ":host_fac", "fac_kingdom_1"),
          (try_for_range, ":hf", "fac_kingdom_1", "fac_kingdom_7"),
            (faction_slot_eq, ":hf", slot_faction_state, sfs_active),
            (assign, ":cnt", 0),
            (try_for_range, ":wc", walled_centers_begin, walled_centers_end),
              (store_faction_of_party, ":wcf", ":wc"),
              (eq, ":wcf", ":hf"),
              (val_add, ":cnt", 1),
            (try_end),
            (gt, ":cnt", ":best_cnt"),
            (assign, ":best_cnt", ":cnt"),
            (assign, ":host_fac", ":hf"),
          (try_end),
        (try_end),

        # 2. Pick 1 castle belonging to host_fac (prefer castle, never confiscate town unless host has 0 castles)
        (assign, ":target_center", -1),
        (try_for_range, ":c_no", castles_begin, castles_end),
          (eq, ":target_center", -1),
          (store_faction_of_party, ":c_fac", ":c_no"),
          (eq, ":c_fac", ":host_fac"),
          (assign, ":target_center", ":c_no"),
        (try_end),
        # Fallback: any castle owned by any human kingdom K1..K6
        (try_begin),
          (eq, ":target_center", -1),
          (try_for_range, ":c_no", castles_begin, castles_end),
            (eq, ":target_center", -1),
            (store_faction_of_party, ":c_fac", ":c_no"),
            (is_between, ":c_fac", "fac_kingdom_1", "fac_kingdom_7"),
            (assign, ":target_center", ":c_no"),
            (assign, ":host_fac", ":c_fac"),
          (try_end),
        (try_end),
        # Final fallback: any castle on map not owned by alien_fac
        (try_begin),
          (eq, ":target_center", -1),
          (try_for_range, ":c_no", castles_begin, castles_end),
            (eq, ":target_center", -1),
            (store_faction_of_party, ":c_fac", ":c_no"),
            (neq, ":c_fac", ":alien_fac"),
            (assign, ":target_center", ":c_no"),
            (assign, ":host_fac", ":c_fac"),
          (try_end),
        (try_end),
        (try_begin),
          (gt, ":target_center", 0),

          # 3. Atomic transfer: clear human garrison -> assign castle & bound villages to alien_fac -> give to alien king
          (party_clear, ":target_center"),
          (call_script, "script_give_center_to_faction_aux", ":target_center", ":alien_fac"),
          (faction_get_slot, ":alien_king", ":alien_fac", slot_faction_leader),
          (try_begin),
            (gt, ":alien_king", 0),
            (call_script, "script_give_center_to_lord", ":target_center", ":alien_king", 0),
          (try_end),

          # 4. Stock strong alien garrison (5x reinforce)
          (try_for_range, ":unused_r", 0, 5),
            (call_script, "script_cf_reinforce_party", ":target_center"),
          (try_end),

          # 5. Activate alien faction AFTER securing its stronghold (0-window against instant elimination)
          (faction_set_slot, ":alien_fac", slot_faction_state, sfs_active),
          (faction_set_note_available, ":alien_fac", 1),
          (faction_set_slot, ":alien_fac", slot_faction_cataclysm_active, 1),
          (faction_set_slot, ":alien_fac", slot_faction_invasion_host, ":host_fac"),

          # 6. Spawn full-strength expeditionary armies for the Alien King + all 4 Alien Lords around the bridgehead
          (try_for_range, ":a_lord", kings_begin, active_npcs_end),
            (store_troop_faction, ":lf", ":a_lord"),
            (eq, ":lf", ":alien_fac"),
            (troop_set_slot, ":a_lord", slot_troop_no_respawn, 0),
            (troop_set_slot, ":a_lord", slot_troop_prisoner_of_party, -1),
            (troop_get_slot, ":lp", ":a_lord", slot_troop_leaded_party),
            (assign, ":need_army", 1),
            (try_begin),
              (gt, ":lp", 0),
              (party_is_active, ":lp"),
              (assign, ":need_army", 0),
            (try_end),
            (try_begin),
              (eq, ":need_army", 1),
              (call_script, "script_create_kingdom_hero_party", ":a_lord", ":target_center"),
              (try_begin),
                (gt, "$pout_party", 0),
                (party_is_active, "$pout_party"),
                (try_for_range, ":unused_b", 0, 3),
                  (call_script, "script_cf_reinforce_party", "$pout_party"),
                (try_end),
              (try_end),
            (try_end),
          (try_end),

          # 7. Diplomacy: declare war on host human kingdom; ally/friendly with active alien kingdoms
          (try_begin),
            (is_between, ":host_fac", kingdoms_begin, kingdoms_end),
            (neq, ":host_fac", ":alien_fac"),
            (call_script, "script_diplomacy_start_war_between_kingdoms", ":alien_fac", ":host_fac", 1),
          (try_end),
          (try_for_range, ":other_af", "fac_kingdom_7", "fac_kingdoms_end"),
            (neq, ":other_af", ":alien_fac"),
            (set_relation, ":alien_fac", ":other_af", 40),
          (try_end),

          # 8. Dramatic notification to player
          (str_store_faction_name, s11, ":alien_fac"),
          (str_store_party_name, s12, ":target_center"),
          (str_store_faction_name, s13, ":host_fac"),
          (display_message, "@[THE RIFT OPENS] {s11} has torn open a crimson rift and seized {s12} from {s13}!", 0xFFFF3322),
        (try_end),
      (try_end),
    ]),

  # script_cf_cataclysm_wave_invasion
  # Input: arg1 = wave_no (1..4)
  ("cf_cataclysm_wave_invasion",
    [
      (store_script_param_1, ":wave_no"),
      (try_begin),
        (eq, ":wave_no", 1),
        (eq, "$g_cataclysm_wave_1_done", 0),
        (assign, "$g_cataclysm_wave_1_done", 1),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_7", "fac_kingdom_1"),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_8", "fac_kingdom_2"),
        (str_store_faction_name, s11, "fac_kingdom_7"),
        (str_store_faction_name, s12, "fac_kingdom_8"),
        (dialog_box, "@Crimson Rift Wave 1! {s11} and {s12} have torn through the sky and established alien bridgeheads in Calradia!", "@Crimson Rift Cataclysm - Wave 1"),
      (else_try),
        (eq, ":wave_no", 2),
        (eq, "$g_cataclysm_wave_2_done", 0),
        (assign, "$g_cataclysm_wave_2_done", 1),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_9", "fac_kingdom_3"),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_10", "fac_kingdom_4"),
        (str_store_faction_name, s11, "fac_kingdom_9"),
        (str_store_faction_name, s12, "fac_kingdom_10"),
        (dialog_box, "@Crimson Rift Wave 2! {s11} and {s12} have descended upon Calradia with fresh alien expeditionary armies!", "@Crimson Rift Cataclysm - Wave 2"),
      (else_try),
        (eq, ":wave_no", 3),
        (eq, "$g_cataclysm_wave_3_done", 0),
        (assign, "$g_cataclysm_wave_3_done", 1),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_11", "fac_kingdom_5"),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_12", "fac_kingdom_6"),
        (str_store_faction_name, s11, "fac_kingdom_11"),
        (str_store_faction_name, s12, "fac_kingdom_12"),
        (dialog_box, "@Crimson Rift Wave 3! {s11} and {s12} have breached the southern and highland borders of Calradia!", "@Crimson Rift Cataclysm - Wave 3"),
      (else_try),
        (eq, ":wave_no", 4),
        (eq, "$g_cataclysm_wave_4_done", 0),
        (assign, "$g_cataclysm_wave_4_done", 1),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_13", -1),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_14", -1),
        (str_store_faction_name, s11, "fac_kingdom_13"),
        (str_store_faction_name, s12, "fac_kingdom_14"),
        (dialog_box, "@Crimson Rift Final Wave! {s11} and {s12} have entered the war. All 8 alien powers are now unleashed!", "@Crimson Rift Cataclysm - Final Wave"),
      (try_end),
    ]),

  # script_spawn_cataclysm_roamer_in_hinterland
  # Input: arg1 = outlaw_fac, arg2 = pt_template, arg3 = target_human_fac_a, arg4 = target_human_fac_b, arg5 = max_count
  ("spawn_cataclysm_roamer_in_hinterland",
    [
      (store_script_param, ":o_fac", 1),
      (store_script_param, ":o_pt", 2),
      (store_script_param, ":h_fac_a", 3),
      (store_script_param, ":h_fac_b", 4),
      (store_script_param, ":max_cnt", 5),
      (store_num_parties_of_template, ":cur_cnt", ":o_pt"),
      (try_begin),
        (lt, ":cur_cnt", ":max_cnt"),

        # Find a human-held town or village belonging to h_fac_a or h_fac_b (fallback: any human center)
        (assign, ":spawn_center", -1),
        (store_random_in_range, ":pick_start", villages_begin, villages_end),
        (try_for_range, ":c_no", ":pick_start", villages_end),
          (eq, ":spawn_center", -1),
          (store_faction_of_party, ":cf", ":c_no"),
          (this_or_next|eq, ":cf", ":h_fac_a"),
          (eq, ":cf", ":h_fac_b"),
          (assign, ":spawn_center", ":c_no"),
        (try_end),
        (try_begin),
          (eq, ":spawn_center", -1),
          (try_for_range, ":c_no", villages_begin, ":pick_start"),
            (eq, ":spawn_center", -1),
            (store_faction_of_party, ":cf", ":c_no"),
            (this_or_next|eq, ":cf", ":h_fac_a"),
            (eq, ":cf", ":h_fac_b"),
            (assign, ":spawn_center", ":c_no"),
          (try_end),
        (try_end),
        (try_begin),
          (eq, ":spawn_center", -1),
          (try_for_range, ":c_no", towns_begin, towns_end),
            (eq, ":spawn_center", -1),
            (store_faction_of_party, ":cf", ":c_no"),
            (is_between, ":cf", "fac_kingdom_1", "fac_kingdom_7"),
            (assign, ":spawn_center", ":c_no"),
          (try_end),
        (try_end),
        (try_begin),
          (gt, ":spawn_center", 0),
          (set_spawn_radius, 6),
          (spawn_around_party, ":spawn_center", ":o_pt"),
          (assign, ":new_p", reg0),
          (party_set_faction, ":new_p", ":o_fac"),
          (party_set_aggressiveness, ":new_p", 15),
          (party_set_courage, ":new_p", 15),
          (party_set_ai_behavior, ":new_p", ai_bhvr_patrol_location),
          (party_set_ai_object, ":new_p", ":spawn_center"),
        (try_end),
      (try_end),
    ]),

  # script_check_battle_is_cataclysm_rift
  # Output: reg0 = 1 if battle is inside a Rift-corrupted zone or against Aliens/RP roamers; 0 otherwise
  ("check_battle_is_cataclysm_rift",
    [
      (assign, reg0, 0),
      # 1. Check encountered party faction (Alien K7..K14 or 6 RP outlaw factions)
      (try_begin),
        (gt, "$g_encountered_party", 0),
        (party_is_active, "$g_encountered_party"),
        (store_faction_of_party, ":ef", "$g_encountered_party"),
        (this_or_next|is_between, ":ef", "fac_kingdom_7", "fac_kingdoms_end"),
        (is_between, ":ef", "fac_rp_outlaw_golems", "fac_rp_outlaws_end"),
        (assign, reg0, 1),
      (try_end),
      # 2. Check current besieged/entered town/castle/village corruption slot
      (try_begin),
        (eq, reg0, 0),
        (gt, "$current_town", 0),
        (party_is_active, "$current_town"),
        (party_slot_eq, "$current_town", slot_center_is_rift_corrupted, 1),
        (assign, reg0, 1),
      (try_end),
      # 3. Check proximity (distance <= 20) to any Rift-corrupted center on world map (field battles only)
      (try_begin),
        (eq, reg0, 0),
        (le, "$current_town", 0),
        (party_is_active, "p_main_party"),
        (try_for_range, ":rc", centers_begin, centers_end),
          (eq, reg0, 0),
          (party_slot_eq, ":rc", slot_center_is_rift_corrupted, 1),
          (store_distance_to_party_from_party, ":dist", "p_main_party", ":rc"),
          (le, ":dist", 20),
          (assign, reg0, 1),
        (try_end),
      (try_end),
    ]),

  # script_apply_cataclysm_battle_atmosphere
  # Called on ti_before_mission_start across field/siege/village battle mission templates
  ("apply_cataclysm_battle_atmosphere",
    [
      (call_script, "script_check_battle_is_cataclysm_rift"),
      (try_begin),
        (eq, reg0, 1),
        (assign, "$g_cataclysm_battle_active", 1),
        (set_global_cloud_amount, 98),
        (set_fog_distance, 185, 0xFF5A1612),
        (set_rain, 1, 25),
      (else_try),
        (assign, "$g_cataclysm_battle_active", 0),
        (store_random_in_range, ":safe_cloud", 15, 65),
        (set_global_cloud_amount, ":safe_cloud"),
        # Check if fighting in K6 Order of the Pale Sands territory -> subtle pale-sand plague haze
        (assign, ":in_k6", 0),
        (try_begin),
          (gt, "$g_encountered_party", 0),
          (party_is_active, "$g_encountered_party"),
          (store_faction_of_party, ":ef2", "$g_encountered_party"),
          (eq, ":ef2", "fac_kingdom_6"),
          (assign, ":in_k6", 1),
        (try_end),
        (try_begin),
          (eq, ":in_k6", 1),
          (set_fog_distance, 320, 0xFF685A34),
        (try_end),
      (try_end),
    ]),

  # script_spawn_cataclysm_battle_props
  # Called once after mission start (0, 0, ti_once) in Rift/Alien battles to sprout alien flora/rocks around perimeter
  ("spawn_cataclysm_battle_props",
    [
      (try_begin),
        (eq, "$g_cataclysm_battle_active", 1),
        (neg|is_between, "$current_town", walled_centers_begin, walled_centers_end),
        (entry_point_get_position, pos1, 0),
        (try_for_range, ":k_prop", 0, 6),
          (copy_position, pos2, pos1),
          (store_random_in_range, ":dx", -5500, 5500),
          (store_random_in_range, ":dy", -5500, 5500),
          # Keep clear of center spawn (push at least 18m away)
          (try_begin),
            (is_between, ":dx", -1800, 1800),
            (val_add, ":dx", 2200),
          (try_end),
          (position_move_x, pos2, ":dx"),
          (position_move_y, pos2, ":dy"),
          (position_set_z_to_ground_level, pos2),
          (set_spawn_position, pos2),
          (store_mod, ":pkind", ":k_prop", 3),
          (try_begin),
            (eq, ":pkind", 0),
            (spawn_scene_prop, "spr_rp_rift_tree_a"),
          (else_try),
            (eq, ":pkind", 1),
            (spawn_scene_prop, "spr_rp_rift_tree_b"),
          (else_try),
            (spawn_scene_prop, "spr_rp_rift_rock_a"),
          (try_end),
        (try_end),
      (try_end),
    ]),

  # script_qol_auto_buy_food
  # Triggered on entering a friendly town menu when $g_qol_auto_buy_food == 1
  ("qol_auto_buy_food",
    [
      (try_begin),
        (eq, "$g_qol_auto_buy_food", 1),
        (gt, "$current_town", 0),
        (is_between, "$current_town", towns_begin, towns_end),
        (party_get_slot, ":merch", "$current_town", slot_town_merchant),
        (gt, ":merch", 0),
        # Count player's current food items
        (assign, ":food_cnt", 0),
        (troop_get_inventory_capacity, ":pcap", "trp_player"),
        (try_for_range, ":pslot", num_equipment_kinds, ":pcap"),
          (troop_get_inventory_slot, ":pitm", "trp_player", ":pslot"),
          (gt, ":pitm", 0),
          (is_between, ":pitm", food_begin, food_end),
          (val_add, ":food_cnt", 1),
        (try_end),
        (try_begin),
          (lt, ":food_cnt", 5),
          (assign, ":bought", 0),
          (assign, ":spent", 0),
          (troop_get_inventory_capacity, ":mcap", ":merch"),
          (try_for_range, ":mslot", num_equipment_kinds, ":mcap"),
            (lt, ":food_cnt", 5),
            (troop_get_inventory_slot, ":mitm", ":merch", ":mslot"),
            (gt, ":mitm", 0),
            (is_between, ":mitm", food_begin, food_end),
            (store_item_value, ":price", ":mitm"),
            (val_max, ":price", 15),
            (store_troop_gold, ":pgold", "trp_player"),
            (ge, ":pgold", ":price"),
            (store_free_inventory_capacity, ":pfree", "trp_player"),
            (gt, ":pfree", 0),
            (troop_remove_gold, "trp_player", ":price"),
            (troop_add_gold, ":merch", ":price"),
            (troop_add_item, "trp_player", ":mitm", 0),
            (troop_set_inventory_slot, ":merch", ":mslot", -1),
            (val_add, ":food_cnt", 1),
            (val_add, ":bought", 1),
            (val_add, ":spent", ":price"),
          (try_end),
          (try_begin),
            (gt, ":bought", 0),
            (assign, reg1, ":bought"),
            (assign, reg2, ":spent"),
            (display_message, "@[Auto-Buy Food] Purchased {reg1} provisions for {reg2} denars.", 0xFF88FF88),
          (try_end),
        (try_end),
      (try_end),
    ]),

  # script_qol_auto_sell_low_loot
  # Batch-sells inventory non-food/non-book/non-horse equipment with base value <= $g_qol_auto_sell_threshold
  ("qol_auto_sell_low_loot",
    [
      (assign, ":sold_cnt", 0),
      (assign, ":earned", 0),
      (troop_get_inventory_capacity, ":pcap", "trp_player"),
      (try_for_range, ":pslot", num_equipment_kinds, ":pcap"),
        (troop_get_inventory_slot, ":pitm", "trp_player", ":pslot"),
        (gt, ":pitm", 0),
        (neg|is_between, ":pitm", food_begin, food_end),
        (neg|is_between, ":pitm", readable_books_begin, readable_books_end),
        (item_get_type, ":itype", ":pitm"),
        (neq, ":itype", itp_type_goods),
        (neq, ":itype", itp_type_horse),
        (neq, ":itype", itp_type_book),
        (neq, ":itype", itp_type_animal),
        (neq, ":itype", itp_type_arrows),
        (neq, ":itype", itp_type_bolts),
        (neq, ":itype", itp_type_bullets),
        (store_item_value, ":val", ":pitm"),
        (gt, ":val", 0),
        (le, ":val", "$g_qol_auto_sell_threshold"),
        # Sell at 35% trade payout (safe non-exploit rate)
        (store_mul, ":pay", ":val", 35),
        (val_div, ":pay", 100),
        (val_max, ":pay", 1),
        (troop_set_inventory_slot, "trp_player", ":pslot", -1),
        (troop_add_gold, "trp_player", ":pay"),
        (val_add, ":sold_cnt", 1),
        (val_add, ":earned", ":pay"),
      (try_end),
      (try_begin),
        (gt, ":sold_cnt", 0),
        (assign, reg1, ":sold_cnt"),
        (assign, reg2, ":earned"),
        (display_message, "@[Auto-Sell Loot] Sold {reg1} low-tier items for {reg2} denars.", 0xFFFFDD66),
      (else_try),
        (assign, reg3, "$g_qol_auto_sell_threshold"),
        (display_message, "@[Auto-Sell Loot] No eligible loot items found under {reg3} denars.", 0xFFCCCCCC),
      (try_end),
    ]),
'''
        idx = txt.rfind("]")
        assert idx != -1, "Could not locate closing ']' in module_scripts.py"
        txt = txt[:idx] + new_scripts + txt[idx:]

    _write(sp, txt)


# ---------------------------------------------------------------------------
# 4. Simple Triggers: Anti-Zombie Respawn Gate, Daily Cataclysm Clock,
#    6 Independent RP Roamer Spawner + Permanent Diplomacy Lock
# ---------------------------------------------------------------------------

def patch_m3_simple_triggers(ms_dir):
    stp = os.path.join(ms_dir, "module_simple_triggers.py")
    txt = _read(stp)

    # 4.1 Land & War 0.62.016 Anti-Zombie Hook 2: block respawn of party-less invader lords marked no_respawn
    if 'slot_troop_no_respawn' not in txt:
        resp_anchor = (
            '         (neg|troop_slot_ge, ":troop_no", slot_troop_prisoner_of_party, 0),\n'
            '         (neg|troop_slot_ge, ":troop_no", slot_troop_leaded_party, 1),'
        )
        resp_repl = (
            '         (neg|troop_slot_ge, ":troop_no", slot_troop_prisoner_of_party, 0),\n'
            '         (neg|troop_slot_ge, ":troop_no", slot_troop_leaded_party, 1),\n'
            '         (neg|troop_slot_eq, ":troop_no", slot_troop_no_respawn, 1),'
        )
        txt = _replace_once(txt, resp_anchor, resp_repl, "simple_triggers anti-zombie respawn gate")

    # 4.2 Append 24h Cataclysm Wave Clock + 6 Independent RP Roamer Spawner & Diplomacy Lock
    if '"script_cf_cataclysm_wave_invasion"' not in txt:
        cataclysm_triggers = '''
  # V2.1 M3: Daily Cataclysm 4-Wave Clock (Day 45 / 75 / 105 / 135 + offset, pausable)
  (24,
   [
     (eq, "$g_cataclysm_initialized", 1),
     (eq, "$g_cataclysm_paused", 0),
     (store_current_day, ":cur_day"),
     (store_add, ":w1_day", 45, "$g_cataclysm_day_offset"),
     (store_add, ":w2_day", 75, "$g_cataclysm_day_offset"),
     (store_add, ":w3_day", 105, "$g_cataclysm_day_offset"),
     (store_add, ":w4_day", 135, "$g_cataclysm_day_offset"),
     (try_begin),
       (eq, "$g_cataclysm_wave_1_done", 0),
       (ge, ":cur_day", ":w1_day"),
       (call_script, "script_cf_cataclysm_wave_invasion", 1),
     (try_end),
     (try_begin),
       (eq, "$g_cataclysm_wave_2_done", 0),
       (ge, ":cur_day", ":w2_day"),
       (call_script, "script_cf_cataclysm_wave_invasion", 2),
     (try_end),
     (try_begin),
       (eq, "$g_cataclysm_wave_3_done", 0),
       (ge, ":cur_day", ":w3_day"),
       (call_script, "script_cf_cataclysm_wave_invasion", 3),
     (try_end),
     (try_begin),
       (eq, "$g_cataclysm_wave_4_done", 0),
       (ge, ":cur_day", ":w4_day"),
       (call_script, "script_cf_cataclysm_wave_invasion", 4),
     (try_end),
   ]),

  # V2.1 M3: 24h Maintenance for 6 Independent RP Catastrophe Roamer Factions
  # Locks relations (+50 Alien, +30 each other, -100 Humans/Player) & spawns in invaded human hinterlands
  (24,
   [
     (eq, "$g_cataclysm_initialized", 1),
     # Permanent relation lock
     (try_for_range, ":rf", "fac_rp_outlaw_golems", "fac_rp_outlaws_end"),
       (try_for_range, ":af", "fac_kingdom_7", "fac_kingdoms_end"),
         (set_relation, ":rf", ":af", 50),
       (try_end),
       (try_for_range, ":rf2", "fac_rp_outlaw_golems", "fac_rp_outlaws_end"),
         (neq, ":rf", ":rf2"),
         (set_relation, ":rf", ":rf2", 30),
       (try_end),
       (try_for_range, ":hf", "fac_kingdom_1", "fac_kingdom_7"),
         (set_relation, ":rf", ":hf", -100),
       (try_end),
       (set_relation, ":rf", "fac_player_faction", -100),
       (set_relation, ":rf", "fac_player_supporters_faction", -100),
       (set_relation, ":rf", "fac_commoners", -100),
       (set_relation, ":rf", "fac_merchants", -100),
       (set_relation, ":rf", "fac_manhunters", -100),
     (try_end),

     # Unlock hinterlands spawning per wave
     (try_begin),
       (eq, "$g_cataclysm_wave_1_done", 1),
       (call_script, "script_spawn_cataclysm_roamer_in_hinterland", "fac_rp_outlaw_golems", "pt_rp_rock_golems", "fac_kingdom_1", "fac_kingdom_2", 3),
     (try_end),
     (try_begin),
       (eq, "$g_cataclysm_wave_2_done", 1),
       (call_script, "script_spawn_cataclysm_roamer_in_hinterland", "fac_rp_outlaw_cactus", "pt_rp_cactus_bandits", "fac_kingdom_3", "fac_kingdom_4", 3),
     (try_end),
     (try_begin),
       (eq, "$g_cataclysm_wave_3_done", 1),
       (call_script, "script_spawn_cataclysm_roamer_in_hinterland", "fac_rp_outlaw_deadmen", "pt_rp_deadman_bandits", "fac_kingdom_5", "fac_kingdom_6", 3),
       (call_script, "script_spawn_cataclysm_roamer_in_hinterland", "fac_rp_outlaw_aquarians", "pt_rp_aquarian_raiders", "fac_kingdom_4", "fac_kingdom_6", 3),
     (try_end),
     (try_begin),
       (eq, "$g_cataclysm_wave_4_done", 1),
       (call_script, "script_spawn_cataclysm_roamer_in_hinterland", "fac_rp_outlaw_banditos", "pt_rp_saddled_bandits", "fac_kingdom_1", "fac_kingdom_5", 3),
       (call_script, "script_spawn_cataclysm_roamer_in_hinterland", "fac_rp_outlaw_werewolves", "pt_rp_werewolf_pack", "fac_kingdom_2", "fac_kingdom_3", 3),
     (try_end),

     # Anti-zombie sweep: any active invader kingdom with 0 centers marks all party-less lords no_respawn
     (try_for_range, ":zf", "fac_kingdom_7", "fac_kingdoms_end"),
       (faction_slot_eq, ":zf", slot_faction_state, sfs_active),
       (assign, ":zc_tot", 0),
       (try_for_range, ":zc", centers_begin, centers_end),
         (store_faction_of_party, ":zcf", ":zc"),
         (eq, ":zcf", ":zf"),
         (val_add, ":zc_tot", 1),
       (try_end),
       (eq, ":zc_tot", 0),
       (try_for_range, ":zl", kings_begin, active_npcs_end),
         (store_troop_faction, ":zlf", ":zl"),
         (eq, ":zlf", ":zf"),
         (neg|troop_slot_ge, ":zl", slot_troop_leaded_party, 1),
         (troop_set_slot, ":zl", slot_troop_no_respawn, 1),
       (try_end),
     (try_end),
   ]),
'''
        idx = txt.rfind("]")
        assert idx != -1, "Could not locate closing ']' in module_simple_triggers.py"
        txt = txt[:idx] + cataclysm_triggers + txt[idx:]

    _write(stp, txt)


# ---------------------------------------------------------------------------
# 5. Game Menus: Camp Cataclysm Control & QoL Menu + Town Auto-Buy Food Hook
# ---------------------------------------------------------------------------

def patch_m3_game_menus(ms_dir):
    gmp = os.path.join(ms_dir, "module_game_menus.py")
    txt = _read(gmp)

    # 5.1 Add Camp Menu entry right after "camp_action"
    if '"camp_cataclysm_qol"' not in txt:
        camp_anchor = (
            '      ("camp_action",[],"Take an action.",\n'
            '       [(jump_to_menu, "mnu_camp_action"),\n'
            '        ]\n'
            '       ),'
        )
        camp_repl = (
            camp_anchor + '\n'
            '      ("camp_cataclysm_qol",[],"Cataclysm & Logistics Options...",\n'
            '       [(jump_to_menu, "mnu_cataclysm_qol_menu"),\n'
            '        ]\n'
            '       ),'
        )
        txt = _replace_once(txt, camp_anchor, camp_repl, "camp menu add camp_cataclysm_qol")

    # 5.2 Hook auto-buy food in "town" menu (only when friendly/neutral and not sneaking/besieged)
    if '"script_qol_auto_buy_food"' not in txt:
        town_anchor = '        (store_relation, ":faction_relation", ":encountered_faction", "fac_player_supporters_faction"),'
        town_repl = (
            town_anchor + '\n'
            '        (try_begin),\n'
            '          (eq, "$g_qol_auto_buy_food", 1),\n'
            '          (eq, "$sneaked_into_town", 0),\n'
            '          (le, ":besieger_party", 0),\n'
            '          (ge, ":faction_relation", 0),\n'
            '          (call_script, "script_qol_auto_buy_food"),\n'
            '        (try_end),'
        )
        txt = _replace_once(txt, town_anchor, town_repl, "town menu auto_buy_food hook")

    # 5.3 Append mnu_cataclysm_qol_menu at end of game_menus
    if '"cataclysm_qol_menu"' not in txt:
        qol_menu = '''
  # V2.1 M3: Cataclysm Debug Control & Lightweight QoL Menu
  ("cataclysm_qol_menu", 0,
   "Crimson Rift Cataclysm Control & Logistics^^Current Day: {reg10} | Clock: {s21} | Day Offset: {reg11}^Waves Triggered: W1={reg12}, W2={reg13}, W3={reg14}, W4={reg15}^Auto-Buy Food: {s22} | Auto-Sell Threshold: {reg16} denars",
   "none",
   [
     (store_current_day, reg10),
     (assign, reg11, "$g_cataclysm_day_offset"),
     (assign, reg12, "$g_cataclysm_wave_1_done"),
     (assign, reg13, "$g_cataclysm_wave_2_done"),
     (assign, reg14, "$g_cataclysm_wave_3_done"),
     (assign, reg15, "$g_cataclysm_wave_4_done"),
     (assign, reg16, "$g_qol_auto_sell_threshold"),
     (try_begin),
       (eq, "$g_cataclysm_paused", 1),
       (str_store_string, s21, "@PAUSED"),
     (else_try),
       (str_store_string, s21, "@ACTIVE (45/75/105/135)"),
     (try_end),
     (try_begin),
       (eq, "$g_qol_auto_buy_food", 1),
       (str_store_string, s22, "@ON"),
     (else_try),
       (str_store_string, s22, "@OFF"),
     (try_end),
   ],
   [
     ("cataclysm_trigger_next", [], "Trigger Next Cataclysm Wave Now",
      [
        (try_begin),
          (eq, "$g_cataclysm_wave_1_done", 0),
          (call_script, "script_cf_cataclysm_wave_invasion", 1),
        (else_try),
          (eq, "$g_cataclysm_wave_2_done", 0),
          (call_script, "script_cf_cataclysm_wave_invasion", 2),
        (else_try),
          (eq, "$g_cataclysm_wave_3_done", 0),
          (call_script, "script_cf_cataclysm_wave_invasion", 3),
        (else_try),
          (eq, "$g_cataclysm_wave_4_done", 0),
          (call_script, "script_cf_cataclysm_wave_invasion", 4),
        (else_try),
          (display_message, "@All 4 Cataclysm waves have already been unleashed!", 0xFFFFAA44),
        (try_end),
        (jump_to_menu, "mnu_cataclysm_qol_menu"),
      ]),
     ("cataclysm_trigger_all", [], "Unleash ALL Remaining Cataclysm Waves Now (All 8 Alien Kingdoms)",
      [
        (call_script, "script_cf_cataclysm_wave_invasion", 1),
        (call_script, "script_cf_cataclysm_wave_invasion", 2),
        (call_script, "script_cf_cataclysm_wave_invasion", 3),
        (call_script, "script_cf_cataclysm_wave_invasion", 4),
        (jump_to_menu, "mnu_cataclysm_qol_menu"),
      ]),
     ("cataclysm_toggle_pause", [], "Pause / Resume Cataclysm Clock",
      [
        (try_begin),
          (eq, "$g_cataclysm_paused", 0),
          (assign, "$g_cataclysm_paused", 1),
        (else_try),
          (assign, "$g_cataclysm_paused", 0),
        (try_end),
        (jump_to_menu, "mnu_cataclysm_qol_menu"),
      ]),
     ("cataclysm_earlier_15", [], "Advance Cataclysm Schedule by 15 Days",
      [
        (val_sub, "$g_cataclysm_day_offset", 15),
        (jump_to_menu, "mnu_cataclysm_qol_menu"),
      ]),
     ("cataclysm_delay_15", [], "Delay Cataclysm Schedule by 15 Days",
      [
        (val_add, "$g_cataclysm_day_offset", 15),
        (jump_to_menu, "mnu_cataclysm_qol_menu"),
      ]),
     ("qol_toggle_food", [], "Toggle Auto-Buy Food on Friendly Town Entry",
      [
        (try_begin),
          (eq, "$g_qol_auto_buy_food", 0),
          (assign, "$g_qol_auto_buy_food", 1),
        (else_try),
          (assign, "$g_qol_auto_buy_food", 0),
        (try_end),
        (jump_to_menu, "mnu_cataclysm_qol_menu"),
      ]),
     ("qol_auto_sell_now", [], "Auto-Sell Low-Tier Loot in Inventory Now",
      [
        (call_script, "script_qol_auto_sell_low_loot"),
        (jump_to_menu, "mnu_cataclysm_qol_menu"),
      ]),
     ("qol_cycle_sell_threshold", [], "Cycle Auto-Sell Value Threshold (300 / 800 / 1500 denars)",
      [
        (try_begin),
          (eq, "$g_qol_auto_sell_threshold", 300),
          (assign, "$g_qol_auto_sell_threshold", 800),
        (else_try),
          (eq, "$g_qol_auto_sell_threshold", 800),
          (assign, "$g_qol_auto_sell_threshold", 1500),
        (else_try),
          (assign, "$g_qol_auto_sell_threshold", 300),
        (try_end),
        (jump_to_menu, "mnu_cataclysm_qol_menu"),
      ]),
     ("cataclysm_qol_back", [], "Back to camp.",
      [
        (jump_to_menu, "mnu_camp"),
      ]),
   ]),
'''
        idx = txt.rfind("]")
        assert idx != -1, "Could not locate closing ']' in module_game_menus.py"
        txt = txt[:idx] + qol_menu + txt[idx:]

    _write(gmp, txt)


# ---------------------------------------------------------------------------
# 6. Mission Templates: M4 Dynamic Blood Fog, Blood-Moon Skybox & Rift Props
# ---------------------------------------------------------------------------

def patch_m4_mission_templates(ms_dir):
    mtp = os.path.join(ms_dir, "module_mission_templates.py")
    txt = _read(mtp)
    if '"script_apply_cataclysm_battle_atmosphere"' in txt:
        return

    # Inject our atmosphere + prop-spawn triggers right inside common_battle_init_banner
    # (which is included in lead_charge, castle_attack_walls_belfry, castle_attack_walls_ladder,
    #  village_raid, village_attack_bandits, and all major field/siege battles!)
    cbi_anchor = (
        'common_battle_init_banner = (\n'
        '  ti_on_agent_spawn, 0, 0, [],\n'
    )
    assert cbi_anchor in txt, "Could not find common_battle_init_banner in module_mission_templates.py"

    # Define two clean helper triggers right before common_battle_init_banner
    helper_def = (
        'cataclysm_battle_atmosphere_before = (\n'
        '  ti_before_mission_start, 0, 0, [],\n'
        '  [(call_script, "script_apply_cataclysm_battle_atmosphere")],\n'
        ')\n\n'
        'cataclysm_battle_props_once = (\n'
        '  0, 0, ti_once, [],\n'
        '  [(call_script, "script_spawn_cataclysm_battle_props")],\n'
        ')\n\n'
    )
    txt = txt.replace(cbi_anchor, helper_def + cbi_anchor, 1)

    # Hook both triggers right after every UNCOMMENTED `common_battle_init_banner,`
    txt = re.sub(
        r'^([ \t]*)common_battle_init_banner,',
        r'\1common_battle_init_banner,\n\1cataclysm_battle_atmosphere_before,\n\1cataclysm_battle_props_once,',
        txt,
        flags=re.MULTILINE,
    )

    # Also hook uncommented inner/sally siege templates that use change_banners_and_chest directly
    txt = re.sub(
        r'^([ \t]*)\(ti_before_mission_start, 0, 0, \[\], \[\(call_script, "script_change_banners_and_chest"\)\]\),',
        r'\1(ti_before_mission_start, 0, 0, [], [(call_script, "script_change_banners_and_chest"), (call_script, "script_apply_cataclysm_battle_atmosphere")]),',
        txt,
        flags=re.MULTILINE,
    )

    _write(mtp, txt)


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def apply_m3_m4_cataclysm(ms_dir):
    patch_m3_m4_constants(ms_dir)
    patch_m4_icons_props_templates(ms_dir)
    patch_m3_m4_scripts(ms_dir)
    patch_m3_simple_triggers(ms_dir)
    patch_m3_game_menus(ms_dir)
    patch_m4_mission_templates(ms_dir)
    print(
        "[6e/7] Applied V2.1 M3 & M4 (cataclysm_m3_m4.py): "
        "4-wave cataclysm invasion (Day 45/75/105/135) + Land & War 0.62.016 anti-zombie + "
        "dynamic culture/merchant flush-restock + 6 independent RP roamer hinterland spawner + "
        "3 QoL menus + 3-layer dynamic Rift terrain/blood-fog/skybox/props"
    )
