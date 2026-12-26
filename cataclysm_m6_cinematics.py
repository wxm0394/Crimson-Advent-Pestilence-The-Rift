#!/usr/bin/env python3
"""
Milestone M6: Forced Cataclysm Invasion Cinematics (Plan B + Plan A)
  - Plan B (3D Real-Time Blood-Moon Landing Cutscene):
      mt_cataclysm_landing_cutscene on scn_random_scene_desert_forest (36 RP Martian flora +
      sf_clouds_3 Blood-Moon skybox + crimson fog/rain + fire/smoke eruption particles +
      invading Alien Kings & Vanguard marching formation + smooth mission_cam_* flyover +
      Space/Tab/Esc skip).
  - Plan A (World-Map Camera-Lock & Progressive Martian Red-Earth Sprawl):
      prsnt_cataclysm_map_invasion triggered immediately upon returning to the world map
      (via 0.0h map_free trigger): locks camera to Landing Site 1 -> crimson flash + gong +
      world-map fire/smoke eruption -> live step-by-step bloom of Martian red-earth decals
      (rp_rift_ground_a/b/c) & rift spires (rp_rift_marker) -> pans camera to Landing Site 2 ->
      live red-earth bloom + faction banners/subtitles -> restores camera to p_main_party and
      guarantees idempotent completion of all 8 markers even if skipped early.
"""

import os

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
MS_DIR = os.path.join(REPO_ROOT, "Module_system_merged_1174")


def _read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def _replace_once(txt, old, new, label):
    if old not in txt:
        raise RuntimeError(f"[{label}] anchor not found: {old[:120]!r}")
    if txt.count(old) > 1:
        raise RuntimeError(f"[{label}] anchor matched multiple times ({txt.count(old)})")
    return txt.replace(old, new, 1)


def patch_module_scripts():
    p = os.path.join(MS_DIR, "module_scripts.py")
    txt = _read(p)
    if '"spawn_center_rift_marker_slot"' in txt:
        print("[M6] module_scripts.py already patched")
        return

    # 1. Allow set_center_rift_corruption to defer marker spawning when $g_cataclysm_defer_rift_visuals == 1
    old_corrupt = """        # Spawn sprawling Martian red-earth ground decal biome + alien spire markers (idempotent)
        (try_begin),
          (is_between, ":center_no", walled_centers_begin, walled_centers_end),"""
    new_corrupt = """        # Spawn sprawling Martian red-earth ground decal biome + alien spire markers (idempotent; deferred during live M6 map cutscene)
        (try_begin),
          (eq, "$g_cataclysm_defer_rift_visuals", 1),
        (else_try),
          (is_between, ":center_no", walled_centers_begin, walled_centers_end),"""
    txt = _replace_once(txt, old_corrupt, new_corrupt, "module_scripts defer rift visuals")

    # 2. Return :target_center in reg0 at the end of launch_alien_kingdom_invasion
    old_launch_end = """          (display_message, "@[THE RIFT OPENS] {s11} has torn open a crimson rift and seized {s12} from {s13}!", 0xFFFF3322),
        (try_end),
      (try_end),
    ]),"""
    new_launch_end = """          (display_message, "@[THE RIFT OPENS] {s11} has torn open a crimson rift and seized {s12} from {s13}!", 0xFFFF3322),
          (assign, reg0, ":target_center"),
        (try_end),
      (try_end),
    ]),"""
    txt = _replace_once(txt, old_launch_end, new_launch_end, "module_scripts launch_alien return reg0")

    # 3. Update cf_cataclysm_wave_invasion to capture both landing centers and launch M6 Plan B -> Plan A cinematics
    old_wave = '''  ("cf_cataclysm_wave_invasion",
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
    ]),'''

    new_wave = '''  ("cf_cataclysm_wave_invasion",
    [
      (store_script_param_1, ":wave_no"),
      (assign, ":triggered", 0),
      (assign, ":fac_a", -1),
      (assign, ":fac_b", -1),
      (assign, ":center_a", -1),
      (assign, ":center_b", -1),

      # Defer red-earth markers on landing centers only if cinematics are enabled & not batch-suppressed
      (try_begin),
        (eq, "$g_cataclysm_cutscenes_disabled", 0),
        (eq, "$g_cataclysm_suppress_cinematic", 0),
        (assign, "$g_cataclysm_defer_rift_visuals", 1),
      (else_try),
        (assign, "$g_cataclysm_defer_rift_visuals", 0),
      (try_end),

      (try_begin),
        (eq, ":wave_no", 1),
        (eq, "$g_cataclysm_wave_1_done", 0),
        (assign, "$g_cataclysm_wave_1_done", 1),
        (assign, ":fac_a", "fac_kingdom_7"),
        (assign, ":fac_b", "fac_kingdom_8"),
        (assign, reg0, -1),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_7", "fac_kingdom_1"),
        (assign, ":center_a", reg0),
        (assign, reg0, -1),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_8", "fac_kingdom_2"),
        (assign, ":center_b", reg0),
        (assign, ":triggered", 1),
      (else_try),
        (eq, ":wave_no", 2),
        (eq, "$g_cataclysm_wave_2_done", 0),
        (assign, "$g_cataclysm_wave_2_done", 1),
        (assign, ":fac_a", "fac_kingdom_9"),
        (assign, ":fac_b", "fac_kingdom_10"),
        (assign, reg0, -1),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_9", "fac_kingdom_3"),
        (assign, ":center_a", reg0),
        (assign, reg0, -1),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_10", "fac_kingdom_4"),
        (assign, ":center_b", reg0),
        (assign, ":triggered", 1),
      (else_try),
        (eq, ":wave_no", 3),
        (eq, "$g_cataclysm_wave_3_done", 0),
        (assign, "$g_cataclysm_wave_3_done", 1),
        (assign, ":fac_a", "fac_kingdom_11"),
        (assign, ":fac_b", "fac_kingdom_12"),
        (assign, reg0, -1),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_11", "fac_kingdom_5"),
        (assign, ":center_a", reg0),
        (assign, reg0, -1),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_12", "fac_kingdom_6"),
        (assign, ":center_b", reg0),
        (assign, ":triggered", 1),
      (else_try),
        (eq, ":wave_no", 4),
        (eq, "$g_cataclysm_wave_4_done", 0),
        (assign, "$g_cataclysm_wave_4_done", 1),
        (assign, ":fac_a", "fac_kingdom_13"),
        (assign, ":fac_b", "fac_kingdom_14"),
        (assign, reg0, -1),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_13", -1),
        (assign, ":center_a", reg0),
        (assign, reg0, -1),
        (call_script, "script_launch_alien_kingdom_invasion", "fac_kingdom_14", -1),
        (assign, ":center_b", reg0),
        (assign, ":triggered", 1),
      (try_end),

      (assign, "$g_cataclysm_defer_rift_visuals", 0),

      (try_begin),
        (eq, ":triggered", 1),
        (try_begin),
          (eq, "$g_cataclysm_cutscenes_disabled", 0),
          (eq, "$g_cataclysm_suppress_cinematic", 0),
          (gt, ":center_a", 0),
          (assign, "$g_cataclysm_cinematic_wave", ":wave_no"),
          (assign, "$g_cataclysm_cinematic_fac_1", ":fac_a"),
          (assign, "$g_cataclysm_cinematic_fac_2", ":fac_b"),
          (assign, "$g_cataclysm_cinematic_center_1", ":center_a"),
          (assign, "$g_cataclysm_cinematic_center_2", ":center_b"),
          (assign, "$g_cataclysm_cinematic_phase", 1),
          (jump_to_menu, "mnu_cataclysm_cutscene_launcher"),
        (else_try),
          # Ensure markers are spawned if cinematics are disabled/suppressed
          (try_begin),
            (gt, ":center_a", 0),
            (call_script, "script_set_center_rift_corruption", ":center_a", 1),
          (try_end),
          (try_begin),
            (gt, ":center_b", 0),
            (call_script, "script_set_center_rift_corruption", ":center_b", 1),
          (try_end),
          (try_begin),
            (eq, "$g_cataclysm_suppress_cinematic", 0),
            (str_store_faction_name, s11, ":fac_a"),
            (str_store_faction_name, s12, ":fac_b"),
            (assign, reg1, ":wave_no"),
            (dialog_box, "@Crimson Rift Wave {reg1}! {s11} and {s12} have torn through the sky and established alien bridgeheads in Calradia!", "@Crimson Rift Cataclysm"),
          (try_end),
        (try_end),
      (try_end),
    ]),'''
    txt = _replace_once(txt, old_wave, new_wave, "module_scripts cf_cataclysm_wave_invasion M6")

    # 4. Add helper script_spawn_center_rift_marker_slot (for live progressive red-earth bloom during Plan A)
    helper_script = """
  # =========================================================================
  # M6: Progressive World-Map Martian Red-Earth Sprawl Helper
  # =========================================================================
  # script_spawn_center_rift_marker_slot
  # Input: arg1 = center_no, arg2 = mslot (slot_center_rift_marker_1 .. slot_center_rift_marker_8)
  ("spawn_center_rift_marker_slot",
    [
      (store_script_param_1, ":center_no"),
      (store_script_param_2, ":mslot"),
      (try_begin),
        (gt, ":center_no", 0),
        (party_is_active, ":center_no"),
        (is_between, ":mslot", slot_center_rift_marker_1, slot_center_rift_marker_8 + 1),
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
          (set_spawn_radius, 4),
          (spawn_around_party, ":center_no", "pt_rp_rift_marker"),
        (try_end),
        (party_set_slot, ":center_no", ":mslot", reg0),
        (party_set_flags, reg0, pf_no_label, 1),
      (try_end),
    ]),
"""
    pos = txt.rfind("]")
    txt = txt[:pos] + helper_script + txt[pos:]
    _write(p, txt)
    print("[M6] Patched module_scripts.py (deferred visuals + progressive sprawl helper + wave launcher)")


def patch_module_mission_templates():
    """Add Plan B: mt_cataclysm_landing_cutscene (3D Blood-Moon landing & smooth camera flyover)."""
    p = os.path.join(MS_DIR, "module_mission_templates.py")
    txt = _read(p)
    if '"cataclysm_landing_cutscene"' in txt:
        print("[M6] module_mission_templates.py already patched")
        return

    mt_block = """
  # =========================================================================
  # M6 Plan B: 3D Real-Time Blood-Moon Alien Landing Cutscene
  # =========================================================================
  (
    "cataclysm_landing_cutscene", 0, -1,
    "Crimson Rift Landing Cutscene",
    [
      (0, mtef_visitor_source|mtef_team_1, af_override_horse, 0, 1, []),
    ],
    [
      (ti_before_mission_start, 0, 0, [],
      [
        (scene_set_day_time, 18),
        (set_global_cloud_amount, 95),
        (set_fog_distance, 55, 0x0048100C),
        (set_rain, 1, 65),
        (assign, "$g_cataclysm_3d_elapsed", 0),
        (assign, "$g_cataclysm_3d_ending", 0),
      ]),

      (ti_after_mission_start, 0, 0, [],
      [
        (set_fixed_point_multiplier, 100),
        # Hide player agent safely on same team far behind camera so zero damage is possible
        (get_player_agent_no, ":p_ag"),
        (try_begin),
          (ge, ":p_ag", 0),
          (agent_set_team, ":p_ag", 1),
          (init_position, pos0),
          (position_set_x, pos0, 2000),
          (position_set_y, pos0, 2000),
          (position_set_z_to_ground_level, pos0),
          (agent_set_position, ":p_ag", pos0),
        (try_end),

        # Determine invading kings & vanguard troops for current cinematic wave
        (assign, ":f1", "$g_cataclysm_cinematic_fac_1"),
        (assign, ":f2", "$g_cataclysm_cinematic_fac_2"),
        (try_begin),
          (neg|is_between, ":f1", "fac_kingdom_7", "fac_kingdoms_end"),
          (assign, ":f1", "fac_kingdom_7"),
        (try_end),
        (try_begin),
          (neg|is_between, ":f2", "fac_kingdom_7", "fac_kingdoms_end"),
          (assign, ":f2", "fac_kingdom_8"),
        (try_end),
        (faction_get_slot, ":king1", ":f1", slot_faction_leader),
        (faction_get_slot, ":king2", ":f2", slot_faction_leader),
        (faction_get_slot, ":t1", ":f1", slot_faction_tier_5_troop),
        (faction_get_slot, ":t2", ":f2", slot_faction_tier_5_troop),
        (try_begin),
          (le, ":king1", 0),
          (assign, ":king1", "trp_rp_boss_golem_king"),
        (try_end),
        (try_begin),
          (le, ":king2", 0),
          (assign, ":king2", "trp_rp_boss_alpha_werewolf"),
        (try_end),
        (try_begin),
          (le, ":t1", 0),
          (assign, ":t1", "trp_rp_boss_golem_king"),
        (try_end),
        (try_begin),
          (le, ":t2", 0),
          (assign, ":t2", "trp_rp_boss_alpha_werewolf"),
        (try_end),

        # Spawn Alien Kings & 12 Vanguard troops in dramatic advancing line on Martian ridge
        (init_position, pos10),
        (position_set_x, pos10, 12000),
        (position_set_y, pos10, 13000),
        (position_set_z_to_ground_level, pos10),

        # Advance target south toward camera
        (init_position, pos11),
        (position_set_x, pos11, 12000),
        (position_set_y, pos11, 8800),
        (position_set_z_to_ground_level, pos11),

        # Spawn King 1 & King 2 in center vanguard
        (copy_position, pos12, pos10),
        (position_move_x, pos12, -250),
        (position_set_z_to_ground_level, pos12),
        (position_rotate_z, pos12, 180),
        (set_spawn_position, pos12),
        (spawn_agent, ":king1"),
        (agent_set_team, reg0, 1),
        (agent_set_scripted_destination, reg0, pos11, 0),

        (copy_position, pos12, pos10),
        (position_move_x, pos12, 250),
        (position_set_z_to_ground_level, pos12),
        (position_rotate_z, pos12, 180),
        (set_spawn_position, pos12),
        (spawn_agent, ":king2"),
        (agent_set_team, reg0, 1),
        (agent_set_scripted_destination, reg0, pos11, 0),

        # Spawn 12 vanguard soldiers flanking the kings
        (try_for_range, ":i", 0, 12),
          (store_mod, ":side", ":i", 2),
          (store_div, ":rank", ":i", 2),
          (store_mul, ":x_off", ":rank", 280),
          (val_add, ":x_off", 400),
          (try_begin),
            (eq, ":side", 0),
            (val_mul, ":x_off", -1),
            (assign, ":trp", ":t1"),
          (else_try),
            (assign, ":trp", ":t2"),
          (try_end),
          (copy_position, pos12, pos10),
          (position_move_x, pos12, ":x_off"),
          (position_move_y, pos12, 350),
          (position_set_z_to_ground_level, pos12),
          (position_rotate_z, pos12, 180),
          (set_spawn_position, pos12),
          (spawn_agent, ":trp"),
          (agent_set_team, reg0, 1),
          (copy_position, pos13, pos11),
          (position_move_x, pos13, ":x_off"),
          (position_set_z_to_ground_level, pos13),
          (agent_set_scripted_destination, reg0, pos13, 0),
        (try_end),

        # Erupting impact fires & crimson sparks along the landing ridge
        (try_for_range, ":fx", 0, 5),
          (store_sub, ":fx_o", ":fx", 2),
          (val_mul, ":fx_o", 650),
          (copy_position, pos14, pos10),
          (position_move_x, pos14, ":fx_o"),
          (position_move_y, pos14, -400),
          (position_set_z_to_ground_level, pos14),
          (particle_system_burst, "psys_village_fire_big", pos14, 150),
          (particle_system_burst, "psys_village_fire_smoke_big", pos14, 150),
          (particle_system_burst, "psys_fire_sparks_1", pos14, 150),
        (try_end),

        # Cinematic camera choreography: high wide blood-moon shot sweeping down to advancing vanguard
        (mission_cam_set_mode, 1, 0, 0),
        (mission_cam_set_screen_color, 0xFF000000),
        (mission_cam_animate_to_screen_color, 0x20660000, 1100),

        (init_position, pos20),
        (position_set_x, pos20, 12000),
        (position_set_y, pos20, 8200),
        (position_set_z_to_ground_level, pos20),
        (position_move_z, pos20, 1400),
        (position_rotate_x, pos20, -24),
        (mission_cam_set_position, pos20),
        (mission_cam_set_aperture, 70),

        (init_position, pos21),
        (position_set_x, pos21, 12000),
        (position_set_y, pos21, 10700),
        (position_set_z_to_ground_level, pos21),
        (position_move_z, pos21, 380),
        (position_rotate_x, pos21, -8),
        (mission_cam_animate_to_position, pos21, 4400, 1),
        (mission_cam_animate_to_aperture, 46, 4400, 1),

        (play_sound, "snd_gong"),
        (str_store_faction_name, s11, ":f1"),
        (str_store_faction_name, s12, ":f2"),
        (assign, reg1, "$g_cataclysm_cinematic_wave"),
        (display_message, "@[CRIMSON RIFT - WAVE {reg1}] {s11} & {s12} descend beneath the Blood Moon! (Press SPACE to skip)", 0xFFFF4422),
      ]),

      # Periodic fire burst + timer + clean fade-out to World Map (Plan A)
      (0.2, 0, 0, [],
      [
        (val_add, "$g_cataclysm_3d_elapsed", 2),
        (try_begin),
          (eq, "$g_cataclysm_3d_elapsed", 22),
          (play_sound, "snd_pistol_shot"),
        (try_end),
        (try_begin),
          (ge, "$g_cataclysm_3d_elapsed", 46),
          (eq, "$g_cataclysm_3d_ending", 0),
          (assign, "$g_cataclysm_3d_ending", 1),
          (mission_cam_animate_to_screen_color, 0xFF330000, 900),
        (try_end),
        (try_begin),
          (ge, "$g_cataclysm_3d_elapsed", 56),
          (mission_cam_set_mode, 0, 0, 0),
          (finish_mission, 0),
        (try_end),
      ]),

      # Instant skip via Space / Tab / Escape after 0.6s
      (0, 0, 0,
      [
        (ge, "$g_cataclysm_3d_elapsed", 6),
        (this_or_next|key_clicked, key_space),
        (this_or_next|key_clicked, key_tab),
        (key_clicked, key_escape),
      ],
      [
        (mission_cam_set_mode, 0, 0, 0),
        (finish_mission, 0),
      ]),
    ],
  ),
"""
    pos = txt.rfind("]")
    txt = txt[:pos] + mt_block + txt[pos:]
    _write(p, txt)
    print("[M6] Patched module_mission_templates.py (Plan B: mt_cataclysm_landing_cutscene)")


def patch_module_presentations():
    """Add Plan A: prsnt_cataclysm_map_invasion (World-Map Camera-Lock + Live Red-Earth Sprawl + Letterbox)."""
    p = os.path.join(MS_DIR, "module_presentations.py")
    txt = _read(p)
    if '"cataclysm_map_invasion"' in txt:
        print("[M6] module_presentations.py already patched")
        return

    prsnt_block = """
  # =========================================================================
  # M6 Plan A: World-Map Forced Camera-Lock & Live Martian Red-Earth Sprawl
  # =========================================================================
  ("cataclysm_map_invasion", prsntf_read_only, 0, [
    (ti_on_presentation_load,
     [
       (set_fixed_point_multiplier, 1000),
       (presentation_set_duration, 999999),
       (assign, "$g_cataclysm_map_step", 0),
       (assign, "$g_cataclysm_map_done", 0),

       # Full-screen crimson flash overlay (fades out after each landing impact)
       (create_mesh_overlay, "$g_cataclysm_ov_flash", "mesh_white_plane"),
       (overlay_set_color, "$g_cataclysm_ov_flash", 0xAA0808),
       (position_set_x, pos1, 0),
       (position_set_y, pos1, 0),
       (overlay_set_position, "$g_cataclysm_ov_flash", pos1),
       (position_set_x, pos1, 60000),
       (position_set_y, pos1, 45000),
       (overlay_set_size, "$g_cataclysm_ov_flash", pos1),
       (overlay_set_alpha, "$g_cataclysm_ov_flash", 0x99),
       (overlay_animate_to_alpha, "$g_cataclysm_ov_flash", 1100, 0x00),

       # Top cinematic letterbox bar
       (create_mesh_overlay, "$g_cataclysm_ov_top", "mesh_white_plane"),
       (overlay_set_color, "$g_cataclysm_ov_top", 0x080204),
       (position_set_x, pos1, 0),
       (position_set_y, pos1, 645),
       (overlay_set_position, "$g_cataclysm_ov_top", pos1),
       (position_set_x, pos1, 60000),
       (position_set_y, pos1, 6500),
       (overlay_set_size, "$g_cataclysm_ov_top", pos1),
       (overlay_set_alpha, "$g_cataclysm_ov_top", 0xE6),

       # Bottom cinematic letterbox bar
       (create_mesh_overlay, "$g_cataclysm_ov_bot", "mesh_white_plane"),
       (overlay_set_color, "$g_cataclysm_ov_bot", 0x080204),
       (position_set_x, pos1, 0),
       (position_set_y, pos1, 0),
       (overlay_set_position, "$g_cataclysm_ov_bot", pos1),
       (position_set_x, pos1, 60000),
       (position_set_y, pos1, 6800),
       (overlay_set_size, "$g_cataclysm_ov_bot", pos1),
       (overlay_set_alpha, "$g_cataclysm_ov_bot", 0xE6),

       # Top wave header text
       (assign, reg1, "$g_cataclysm_cinematic_wave"),
       (create_text_overlay, "$g_cataclysm_ov_title", "@CRIMSON RIFT CATACLYSM  --  WAVE {reg1}", tf_center_justify|tf_with_outline),
       (overlay_set_color, "$g_cataclysm_ov_title", 0xFFFF4422),
       (position_set_x, pos1, 500),
       (position_set_y, pos1, 675),
       (overlay_set_position, "$g_cataclysm_ov_title", pos1),
       (position_set_x, pos1, 1300),
       (position_set_y, pos1, 1300),
       (overlay_set_size, "$g_cataclysm_ov_title", pos1),

       # Bottom dynamic subtitle
       (str_store_faction_name, s11, "$g_cataclysm_cinematic_fac_1"),
       (str_store_party_name, s13, "$g_cataclysm_cinematic_center_1"),
       (create_text_overlay, "$g_cataclysm_ov_sub", "@{s11} has torn open the Rift at {s13}! Martian red earth is spreading...", tf_center_justify|tf_with_outline),
       (overlay_set_color, "$g_cataclysm_ov_sub", 0xFFFFDDAA),
       (position_set_x, pos1, 500),
       (position_set_y, pos1, 68),
       (overlay_set_position, "$g_cataclysm_ov_sub", pos1),
       (position_set_x, pos1, 950),
       (position_set_y, pos1, 950),
       (overlay_set_size, "$g_cataclysm_ov_sub", pos1),

       # Hint line (Space / Esc to continue)
       (create_text_overlay, "$g_cataclysm_ov_hint", "@[Press SPACE or ESC to return to your party]", tf_center_justify),
       (overlay_set_color, "$g_cataclysm_ov_hint", 0xFFBBBBBB),
       (position_set_x, pos1, 500),
       (position_set_y, pos1, 22),
       (overlay_set_position, "$g_cataclysm_ov_hint", pos1),
       (position_set_x, pos1, 750),
       (position_set_y, pos1, 750),
       (overlay_set_size, "$g_cataclysm_ov_hint", pos1),

       # Lock world-map camera onto Landing Site 1 + erupt fire/smoke particles + gong
       (try_begin),
         (gt, "$g_cataclysm_cinematic_center_1", 0),
         (party_is_active, "$g_cataclysm_cinematic_center_1"),
         (set_camera_follow_party, "$g_cataclysm_cinematic_center_1"),
         (party_add_particle_system, "$g_cataclysm_cinematic_center_1", "psys_map_village_fire"),
         (party_add_particle_system, "$g_cataclysm_cinematic_center_1", "psys_map_village_fire_smoke"),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_1", slot_center_rift_marker_1),
       (try_end),
       (play_sound, "snd_gong"),
     ]),

    (ti_on_presentation_run,
     [
       (store_trigger_param_1, ":cur_time"), # milliseconds since presentation load

       # Progressive red-earth bloom around Landing Site 1 (0.35s .. 2.45s)
       (try_begin),
         (eq, "$g_cataclysm_map_step", 0),
         (ge, ":cur_time", 350),
         (assign, "$g_cataclysm_map_step", 1),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_1", slot_center_rift_marker_2),
       (else_try),
         (eq, "$g_cataclysm_map_step", 1),
         (ge, ":cur_time", 700),
         (assign, "$g_cataclysm_map_step", 2),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_1", slot_center_rift_marker_3),
       (else_try),
         (eq, "$g_cataclysm_map_step", 2),
         (ge, ":cur_time", 1050),
         (assign, "$g_cataclysm_map_step", 3),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_1", slot_center_rift_marker_4),
       (else_try),
         (eq, "$g_cataclysm_map_step", 3),
         (ge, ":cur_time", 1400),
         (assign, "$g_cataclysm_map_step", 4),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_1", slot_center_rift_marker_5),
       (else_try),
         (eq, "$g_cataclysm_map_step", 4),
         (ge, ":cur_time", 1750),
         (assign, "$g_cataclysm_map_step", 5),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_1", slot_center_rift_marker_6),
       (else_try),
         (eq, "$g_cataclysm_map_step", 5),
         (ge, ":cur_time", 2100),
         (assign, "$g_cataclysm_map_step", 6),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_1", slot_center_rift_marker_7),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_1", slot_center_rift_marker_8),
       (else_try),
         # Jump camera to Landing Site 2 at 3.1s
         (eq, "$g_cataclysm_map_step", 6),
         (ge, ":cur_time", 3100),
         (assign, "$g_cataclysm_map_step", 7),
         (try_begin),
           (gt, "$g_cataclysm_cinematic_center_1", 0),
           (party_is_active, "$g_cataclysm_cinematic_center_1"),
           (party_clear_particle_systems, "$g_cataclysm_cinematic_center_1"),
         (try_end),
         (try_begin),
           (gt, "$g_cataclysm_cinematic_center_2", 0),
           (party_is_active, "$g_cataclysm_cinematic_center_2"),
           (set_camera_follow_party, "$g_cataclysm_cinematic_center_2"),
           (party_add_particle_system, "$g_cataclysm_cinematic_center_2", "psys_map_village_fire"),
           (party_add_particle_system, "$g_cataclysm_cinematic_center_2", "psys_map_village_fire_smoke"),
           (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_2", slot_center_rift_marker_1),
           (overlay_set_alpha, "$g_cataclysm_ov_flash", 0x99),
           (overlay_animate_to_alpha, "$g_cataclysm_ov_flash", 1100, 0x00),
           (play_sound, "snd_gong"),
           (str_store_faction_name, s12, "$g_cataclysm_cinematic_fac_2"),
           (str_store_party_name, s14, "$g_cataclysm_cinematic_center_2"),
           (overlay_set_text, "$g_cataclysm_ov_sub", "@{s12} has established a second Rift bridgehead at {s14}!"),
         (else_try),
           (assign, "$g_cataclysm_map_step", 13),
         (try_end),
       (else_try),
         # Progressive red-earth bloom around Landing Site 2 (3.45s .. 5.20s)
         (eq, "$g_cataclysm_map_step", 7),
         (ge, ":cur_time", 3450),
         (assign, "$g_cataclysm_map_step", 8),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_2", slot_center_rift_marker_2),
       (else_try),
         (eq, "$g_cataclysm_map_step", 8),
         (ge, ":cur_time", 3800),
         (assign, "$g_cataclysm_map_step", 9),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_2", slot_center_rift_marker_3),
       (else_try),
         (eq, "$g_cataclysm_map_step", 9),
         (ge, ":cur_time", 4150),
         (assign, "$g_cataclysm_map_step", 10),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_2", slot_center_rift_marker_4),
       (else_try),
         (eq, "$g_cataclysm_map_step", 10),
         (ge, ":cur_time", 4500),
         (assign, "$g_cataclysm_map_step", 11),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_2", slot_center_rift_marker_5),
       (else_try),
         (eq, "$g_cataclysm_map_step", 11),
         (ge, ":cur_time", 4850),
         (assign, "$g_cataclysm_map_step", 12),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_2", slot_center_rift_marker_6),
       (else_try),
         (eq, "$g_cataclysm_map_step", 12),
         (ge, ":cur_time", 5200),
         (assign, "$g_cataclysm_map_step", 13),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_2", slot_center_rift_marker_7),
         (call_script, "script_spawn_center_rift_marker_slot", "$g_cataclysm_cinematic_center_2", slot_center_rift_marker_8),
       (try_end),

       # Finish at 6.6s OR immediately on Space / Escape / Enter (after 0.4s)
       (assign, ":should_end", 0),
       (try_begin),
         (ge, ":cur_time", 6600),
         (assign, ":should_end", 1),
       (else_try),
         (ge, ":cur_time", 400),
         (this_or_next|key_clicked, key_space),
         (this_or_next|key_clicked, key_escape),
         (key_clicked, key_enter),
         (assign, ":should_end", 1),
       (try_end),

       (try_begin),
         (eq, ":should_end", 1),
         (eq, "$g_cataclysm_map_done", 0),
         (assign, "$g_cataclysm_map_done", 1),
         # Clean temporary fire particles and guarantee all 8 red-earth markers on both landing centers
         (assign, "$g_cataclysm_defer_rift_visuals", 0),
         (try_begin),
           (gt, "$g_cataclysm_cinematic_center_1", 0),
           (party_is_active, "$g_cataclysm_cinematic_center_1"),
           (party_clear_particle_systems, "$g_cataclysm_cinematic_center_1"),
           (store_faction_of_party, ":cf1", "$g_cataclysm_cinematic_center_1"),
           (try_begin),
             (is_between, ":cf1", "fac_kingdom_7", "fac_kingdoms_end"),
             (call_script, "script_set_center_rift_corruption", "$g_cataclysm_cinematic_center_1", 1),
           (else_try),
             (call_script, "script_set_center_rift_corruption", "$g_cataclysm_cinematic_center_1", 0),
           (try_end),
         (try_end),
         (try_begin),
           (gt, "$g_cataclysm_cinematic_center_2", 0),
           (party_is_active, "$g_cataclysm_cinematic_center_2"),
           (party_clear_particle_systems, "$g_cataclysm_cinematic_center_2"),
           (store_faction_of_party, ":cf2", "$g_cataclysm_cinematic_center_2"),
           (try_begin),
             (is_between, ":cf2", "fac_kingdom_7", "fac_kingdoms_end"),
             (call_script, "script_set_center_rift_corruption", "$g_cataclysm_cinematic_center_2", 1),
           (else_try),
             (call_script, "script_set_center_rift_corruption", "$g_cataclysm_cinematic_center_2", 0),
           (try_end),
         (try_end),
         (set_camera_follow_party, "p_main_party"),
         (presentation_set_duration, 0),
       (try_end),
     ]),
  ]),
"""
    pos = txt.rfind("]")
    txt = txt[:pos] + prsnt_block + txt[pos:]
    _write(p, txt)
    print("[M6] Patched module_presentations.py (Plan A: prsnt_cataclysm_map_invasion)")


def patch_module_triggers():
    """Add 0.0h map_free trigger to launch Plan A presentation on the very first frame back on world map."""
    p = os.path.join(MS_DIR, "module_triggers.py")
    txt = _read(p)
    if '"prsnt_cataclysm_map_invasion"' in txt:
        print("[M6] module_triggers.py already patched")
        return

    trig_block = """
  # M6 Plan A: Fire world-map camera-lock & live Martian red-earth sprawl presentation on first frame back on map
  (0.0, 0, 0,
   [
     (eq, "$g_cataclysm_map_cutscene_pending", 1),
     (map_free),
   ],
   [
     (assign, "$g_cataclysm_map_cutscene_pending", 0),
     (start_presentation, "prsnt_cataclysm_map_invasion"),
   ]),
"""
    pos = txt.rfind("]")
    txt = txt[:pos] + trig_block + txt[pos:]
    _write(p, txt)
    print("[M6] Patched module_triggers.py (0.0h map_free Plan A launcher)")


def patch_module_game_menus():
    """Add mnu_cataclysm_cutscene_launcher bridge + Camp Debug preview & toggle options."""
    p = os.path.join(MS_DIR, "module_game_menus.py")
    txt = _read(p)
    if '"cataclysm_cutscene_launcher"' in txt:
        print("[M6] module_game_menus.py already patched")
        return

    # 0. Guard cataclysm_trigger_next so jump_to_menu("mnu_cataclysm_qol_menu") does NOT overwrite cutscene launcher
    old_next = """        (else_try),
          (display_message, "@All 4 Cataclysm waves have already been unleashed!", 0xFFFFAA44),
        (try_end),
        (jump_to_menu, "mnu_cataclysm_qol_menu"),"""
    new_next = """        (else_try),
          (display_message, "@All 4 Cataclysm waves have already been unleashed!", 0xFFFFAA44),
        (try_end),
        (try_begin),
          (eq, "$g_cataclysm_cinematic_phase", 0),
          (jump_to_menu, "mnu_cataclysm_qol_menu"),
        (try_end),"""
    txt = _replace_once(txt, old_next, new_next, "module_game_menus cataclysm_trigger_next guard")

    # 1. Update cataclysm_trigger_all so it suppresses intermediate cutscenes and plays once for the last wave
    old_all = '''     ("cataclysm_trigger_all", [], "Unleash ALL Remaining Cataclysm Waves Now (All 8 Alien Kingdoms)",
      [
        (call_script, "script_cf_cataclysm_wave_invasion", 1),
        (call_script, "script_cf_cataclysm_wave_invasion", 2),
        (call_script, "script_cf_cataclysm_wave_invasion", 3),
        (call_script, "script_cf_cataclysm_wave_invasion", 4),
        (jump_to_menu, "mnu_cataclysm_qol_menu"),
      ]),'''
    new_all = '''     ("cataclysm_trigger_all", [], "Unleash ALL Remaining Cataclysm Waves Now (All 8 Alien Kingdoms)",
      [
        (assign, "$g_cataclysm_suppress_cinematic", 1),
        (call_script, "script_cf_cataclysm_wave_invasion", 1),
        (call_script, "script_cf_cataclysm_wave_invasion", 2),
        (call_script, "script_cf_cataclysm_wave_invasion", 3),
        (assign, "$g_cataclysm_suppress_cinematic", 0),
        (call_script, "script_cf_cataclysm_wave_invasion", 4),
      ]),'''
    txt = _replace_once(txt, old_all, new_all, "module_game_menus cataclysm_trigger_all suppress")

    # 2. Add Debug Replay Cutscene & Toggle Cutscenes buttons in cataclysm_qol_menu
    anchor_back = '      ("cataclysm_qol_back", [], "Back to camp.",'
    extra_btns = '''      ("qol_debug_replay_cutscene", [], "[Debug] Preview Cataclysm Cutscene (3D Blood-Moon + World-Map Red-Earth)",
       [
         (assign, ":c1", "$g_cataclysm_cinematic_center_1"),
         (assign, ":c2", "$g_cataclysm_cinematic_center_2"),
         (try_begin),
           (le, ":c1", 0),
           (assign, ":c1", "p_castle_1"),
           (assign, ":c2", "p_castle_6"),
           (assign, "$g_cataclysm_cinematic_wave", 1),
           (assign, "$g_cataclysm_cinematic_fac_1", "fac_kingdom_7"),
           (assign, "$g_cataclysm_cinematic_fac_2", "fac_kingdom_8"),
           (assign, "$g_cataclysm_cinematic_center_1", ":c1"),
           (assign, "$g_cataclysm_cinematic_center_2", ":c2"),
         (try_end),
         (assign, "$g_cataclysm_cinematic_phase", 1),
         (jump_to_menu, "mnu_cataclysm_cutscene_launcher"),
       ]),
      ("qol_toggle_cutscenes", [], "Toggle Cataclysm Invasion Cutscenes (ON / OFF)",
       [
         (try_begin),
           (eq, "$g_cataclysm_cutscenes_disabled", 0),
           (assign, "$g_cataclysm_cutscenes_disabled", 1),
           (display_message, "@Cataclysm Invasion Cutscenes: OFF", 0xFFFFCC44),
         (else_try),
           (assign, "$g_cataclysm_cutscenes_disabled", 0),
           (display_message, "@Cataclysm Invasion Cutscenes: ON (3D Blood-Moon + World-Map Camera)", 0xFF55FF88),
         (try_end),
         (jump_to_menu, "mnu_cataclysm_qol_menu"),
       ]),
'''
    txt = _replace_once(txt, anchor_back, extra_btns + anchor_back, "module_game_menus M6 debug buttons")

    # 3. Append mnu_cataclysm_cutscene_launcher bridge menu at the end of game_menus
    launcher_menu = """
  # M6: Seamless bridge menu chaining Plan B (3D Blood-Moon Cutscene) -> World Map -> Plan A (Camera-Lock & Live Red-Earth Sprawl)
  ("cataclysm_cutscene_launcher", mnf_disable_all_keys,
   "The sky above Calradia splits in crimson fire...",
   "none",
   [
     (try_begin),
       (eq, "$g_cataclysm_cinematic_phase", 1),
       (assign, "$g_cataclysm_cinematic_phase", 2),
       (set_jump_mission, "mt_cataclysm_landing_cutscene"),
       (jump_to_scene, "scn_random_scene_desert_forest"),
       (change_screen_mission),
     (else_try),
       (eq, "$g_cataclysm_cinematic_phase", 2),
       (assign, "$g_cataclysm_cinematic_phase", 0),
       (assign, "$g_cataclysm_map_cutscene_pending", 1),
       (change_screen_return),
     (else_try),
       (change_screen_return),
     (try_end),
   ],
   [
     ("cutscene_continue", [], "Continue...",
      [
        (assign, "$g_cataclysm_cinematic_phase", 0),
        (change_screen_return),
      ]),
   ]),
"""
    pos = txt.rfind("]")
    txt = txt[:pos] + launcher_menu + txt[pos:]
    _write(p, txt)
    print("[M6] Patched module_game_menus.py (mnu_cataclysm_cutscene_launcher + preview/toggle buttons)")


def main():
    patch_module_scripts()
    patch_module_mission_templates()
    patch_module_presentations()
    patch_module_triggers()
    patch_module_game_menus()
    print("[M6] All M6 Plan A + Plan B patches applied cleanly.")


if __name__ == "__main__":
    main()
