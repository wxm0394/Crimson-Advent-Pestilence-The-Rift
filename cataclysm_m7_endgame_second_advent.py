#!/usr/bin/env python3
"""
Milestone M7 (Revised):
  - Stage 0 -> 1 (First Liberation Victory):
      All 4 waves done & 0 alien centers -> 15-day Continental Peace Accord (K1..K6).
      All 6 ordinary RP roamers & 6 Named RP Outlaw Overlords PERSIST throughout Stage 1!
      Human-aligned player gets First Liberation reward (+10,000d / +250 renown / +15 honor).
      Neutral player gets no personal update/reward.
  - Stage 1 -> 2 (War-Triggered Second Advent):
      After 15-day peace expires, if all active human kingdoms (K1..K6, >= 2) are simultaneously
      at war, 18%/day chance launches THE SECOND ADVENT of all 8 Alien Kingdoms (K7..K14) at
      2.6x garrison (13 vs 5), 2.67x lord armies (8 vs 3), and 2.33x roamer cap (7 vs 3),
      in rapid +0/+10/+20/+30d waves with M6 3D + World-Map cinematics.
  - Stage 2 -> 3 (Final Permanent Eradication — 3-Way Player Alignment Outcome):
      All 4 Second Advent waves done & 0 alien centers -> K7..K14 permanently sealed,
      ALL 6 ordinary RP roamers & 6 Named RP Outlaw Overlords permanently halt spawning:
        * Human-aligned (K1..K6 or fac_player_supporters_faction, not alien collaborator):
            Grand Final Victory dialog_box + +25,000d, +500 renown, +30 honor.
        * Alien Collaborator (K7..K14 or $g_player_served_alien == 1):
            NO victory reward, -25 honor, Continent-Wide Manhunt (relation -100 with K1..K6,
            commoners, merchants, manhunters; -40 with all K1..K6 kings & lords) + red-alert dialog_box.
        * Neutral (unaffiliated, never served aliens):
            NO dialog_box, NO reward, NO bounty, NO personal update.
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
    if '"start_second_advent_invasion"' in txt:
        print("[M7] module_scripts.py already patched")
        return

    # 1. Scale alien garrison (5 -> 13) & lord bonus armies (3 -> 8) by 2.6x-2.67x during Second Advent
    old_garr = """          # 4. Stock strong alien garrison (5x reinforce)
          (try_for_range, ":unused_r", 0, 5),
            (call_script, "script_cf_reinforce_party", ":target_center"),
          (try_end),"""
    new_garr = """          # 4. Stock strong alien garrison (5x First Cataclysm; 13x = 2.6x during Second Advent)
          (assign, ":garr_rounds", 5),
          (try_begin),
            (eq, "$g_cataclysm_second_advent", 1),
            (assign, ":garr_rounds", 13),
          (try_end),
          (try_for_range, ":unused_r", 0, ":garr_rounds"),
            (call_script, "script_cf_reinforce_party", ":target_center"),
          (try_end),"""
    txt = _replace_once(txt, old_garr, new_garr, "module_scripts Second Advent garrison scaling")

    old_army = """              (call_script, "script_create_kingdom_hero_party", ":a_lord", ":target_center"),
              (try_begin),
                (gt, "$pout_party", 0),
                (party_is_active, "$pout_party"),
                (try_for_range, ":unused_b", 0, 3),
                  (call_script, "script_cf_reinforce_party", "$pout_party"),
                (try_end),
              (try_end),"""
    new_army = """              (troop_set_health, ":a_lord", 100),
              (call_script, "script_create_kingdom_hero_party", ":a_lord", ":target_center"),
              (try_begin),
                (gt, "$pout_party", 0),
                (party_is_active, "$pout_party"),
                (assign, ":army_rounds", 3),
                (try_begin),
                  (eq, "$g_cataclysm_second_advent", 1),
                  (assign, ":army_rounds", 8),
                (try_end),
                (try_for_range, ":unused_b", 0, ":army_rounds"),
                  (call_script, "script_cf_reinforce_party", "$pout_party"),
                (try_end),
              (try_end),"""
    txt = _replace_once(txt, old_army, new_army, "module_scripts Second Advent army scaling")

    # 2. Update cf_spawn_rp_outlaw_boss so 6 Named Overlords PERSIST after First Liberation (Stage 1)
    #    and ONLY permanently stop spawning in Stage 3 (Permanent Seal)
    old_boss_gate = """      # Fallback to target human hinterland town if forced and no alien centers yet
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
      (eq, ":force", 1),"""

    new_boss_gate = """      # M7: Halt permanently only in Stage 3 (Second Advent defeated); persist through Stage 1!
      (this_or_next|lt, "$g_cataclysm_endgame_stage", 3),
      (eq, ":force", 1),

      # Fallback to target human hinterland town during Stage 1 (post-First-Liberation persistence) or debug force
      (try_begin),
        (eq, ":spawn_center", -1),
        (this_or_next|eq, "$g_cataclysm_endgame_stage", 1),
        (eq, ":force", 1),
        (try_for_range, ":c", towns_begin, towns_end),
          (store_faction_of_party, ":cf", ":c"),
          (this_or_next|eq, ":cf", ":ka"),
          (eq, ":cf", ":kb"),
          (assign, ":spawn_center", ":c"),
        (try_end),
        (try_begin),
          (eq, ":spawn_center", -1),
          (assign, ":spawn_center", "p_town_1"),
        (try_end),
      (try_end),

      (gt, ":spawn_center", 0),
      (this_or_next|gt, ":alien_center_count", 0),
      (this_or_next|eq, "$g_cataclysm_endgame_stage", 1),
      (eq, ":force", 1),"""
    txt = _replace_once(txt, old_boss_gate, new_boss_gate, "module_scripts cf_spawn_rp_outlaw_boss Stage 1 persistence")

    # 3. Add M7 Endgame & Second Advent helper scripts at end of module_scripts.py
    m7_scripts = """
  # =========================================================================
  # M7: Cataclysm Endgame Victory, 15-Day Peace, 2.5x-3x Second Advent & Final Seal
  # =========================================================================
  # script_enforce_human_postwar_peace
  ("enforce_human_postwar_peace",
    [
      (try_for_range, ":fa", "fac_kingdom_1", "fac_kingdom_7"),
        (faction_slot_eq, ":fa", slot_faction_state, sfs_active),
        (store_add, ":fb_start", ":fa", 1),
        (try_for_range, ":fb", ":fb_start", "fac_kingdom_7"),
          (faction_slot_eq, ":fb", slot_faction_state, sfs_active),
          (store_relation, ":rel", ":fa", ":fb"),
          (try_begin),
            (lt, ":rel", 0),
            (call_script, "script_diplomacy_start_peace_between_kingdoms", ":fa", ":fb", 1),
          (try_end),
        (try_end),
      (try_end),
    ]),

  # script_start_second_advent_invasion
  ("start_second_advent_invasion",
    [
      (try_begin),
        (lt, "$g_cataclysm_endgame_stage", 2),
        (assign, "$g_cataclysm_endgame_stage", 2),
        (assign, "$g_cataclysm_second_advent", 1),
        (store_current_day, "$g_cataclysm_second_advent_day"),
        (assign, "$g_cataclysm_wave_1_done", 0),
        (assign, "$g_cataclysm_wave_2_done", 0),
        (assign, "$g_cataclysm_wave_3_done", 0),
        (assign, "$g_cataclysm_wave_4_done", 0),

        # Cleanly revive all 8 alien factions and clear anti-zombie no_respawn locks
        (try_for_range, ":af", "fac_kingdom_7", "fac_kingdoms_end"),
          (faction_set_slot, ":af", slot_faction_state, sfs_inactive),
          (faction_set_slot, ":af", slot_faction_cataclysm_active, 0),
          (try_for_range, ":al", kings_begin, active_npcs_end),
            (store_troop_faction, ":alf", ":al"),
            (eq, ":alf", ":af"),
            (troop_set_slot, ":al", slot_troop_no_respawn, 0),
            (troop_set_health, ":al", 100),
            (party_count_prisoners_of_type, ":in_p", "p_main_party", ":al"),
            (try_begin),
              (eq, ":in_p", 0),
              (troop_set_slot, ":al", slot_troop_prisoner_of_party, -1),
            (try_end),
          (try_end),
        (try_end),

        (play_sound, "snd_gong"),
        (display_message, "@[THE SECOND ADVENT] Humanity's fratricidal war has torn the Crimson Rift wide open! All 8 Alien Kingdoms return at 2.5x-3x strength!", 0xFFFF2211),
        (call_script, "script_cf_cataclysm_wave_invasion", 1),
      (try_end),
    ]),

  # script_check_cataclysm_endgame_state
  # Output: reg0 = current total alien-held centers (towns + castles + villages)
  ("check_cataclysm_endgame_state",
    [
      # 0. Track whether player served an alien kingdom (so traitors cannot dodge manhunt if their alien master falls right before daily check)
      (try_begin),
        (is_between, "$players_kingdom", "fac_kingdom_7", "fac_kingdoms_end"),
        (assign, "$g_player_served_alien", 1),
      (else_try),
        (is_between, "$players_kingdom", "fac_kingdom_1", "fac_kingdom_7"),
        (assign, "$g_player_served_alien", 0),
      (try_end),

      # 1. Count all centers currently held by K7..K14
      (assign, ":alien_centers", 0),
      (try_for_range, ":c", centers_begin, centers_end),
        (store_faction_of_party, ":cf", ":c"),
        (is_between, ":cf", "fac_kingdom_7", "fac_kingdoms_end"),
        (val_add, ":alien_centers", 1),
      (try_end),
      (assign, reg0, ":alien_centers"),

      (store_current_day, ":cur_day"),

      # 2. Stage 0 -> Stage 1: First Liberation Victory (all 4 waves fired & 0 alien centers left)
      # Note: 6 ordinary RP roamers & 6 Named Overlords PERSIST through Stage 1!
      (try_begin),
        (eq, "$g_cataclysm_endgame_stage", 0),
        (eq, "$g_cataclysm_wave_1_done", 1),
        (eq, "$g_cataclysm_wave_2_done", 1),
        (eq, "$g_cataclysm_wave_3_done", 1),
        (eq, "$g_cataclysm_wave_4_done", 1),
        (eq, ":alien_centers", 0),

        (assign, "$g_cataclysm_endgame_stage", 1),
        (store_add, "$g_cataclysm_peace_until_day", ":cur_day", 15),
        (assign, "$g_cataclysm_peace_expired_msg", 0),
        (call_script, "script_enforce_human_postwar_peace"),
        (set_global_cloud_amount, 30),

        # Only reward human-aligned players on First Liberation
        (try_begin),
          (eq, "$g_player_served_alien", 0),
          (this_or_next|is_between, "$players_kingdom", "fac_kingdom_1", "fac_kingdom_7"),
          (eq, "$players_kingdom", "fac_player_supporters_faction"),
          (troop_add_gold, "trp_player", 10000),
          (call_script, "script_change_troop_renown", "trp_player", 250),
          (call_script, "script_change_player_honor", 15),
          (play_sound, "snd_quest_completed"),
          (dialog_box,
           "@All 8 Alien Kingdoms have been driven from Calradia! Every Rift stronghold has fallen and the Martian red earth has receded -- though remnant Crimson Roamers and their 6 Overlords still prowl the hinterlands.^^You receive 10,000 denars, +250 renown, and +15 honor.^^The surviving human kingdoms have signed a 15-day Continental Peace Accord. Yet beware: should all human kingdoms fall back into simultaneous total war after the truce expires, the bloodshed may tear open a far deadlier SECOND ADVENT (2.5x-3x strength)!",
           "@Calradia Liberated - First Cataclysm Defeated"),
        (try_end),

      # 3. Stage 1: 15-Day Peace Enforcement & All-Human-War Second Advent Watch
      (else_try),
        (eq, "$g_cataclysm_endgame_stage", 1),
        (try_begin),
          (lt, ":cur_day", "$g_cataclysm_peace_until_day"),
          (call_script, "script_enforce_human_postwar_peace"),
        (else_try),
          (try_begin),
            (eq, "$g_cataclysm_peace_expired_msg", 0),
            (assign, "$g_cataclysm_peace_expired_msg", 1),
            (display_message, "@The 15-day Post-Cataclysm Peace Accord has expired. Old rivalries awaken across Calradia...", 0xFFFFCC44),
          (try_end),

          # Check if ALL active human kingdoms (K1..K6, requiring >= 2 active) are simultaneously at war
          (assign, ":active_human_cnt", 0),
          (assign, ":at_war_human_cnt", 0),
          (try_for_range, ":hf", "fac_kingdom_1", "fac_kingdom_7"),
            (faction_slot_eq, ":hf", slot_faction_state, sfs_active),
            (val_add, ":active_human_cnt", 1),
            (assign, ":this_at_war", 0),
            (try_for_range, ":other_k", "fac_kingdom_1", "fac_kingdom_7"),
              (neq, ":hf", ":other_k"),
              (faction_slot_eq, ":other_k", slot_faction_state, sfs_active),
              (store_relation, ":r", ":hf", ":other_k"),
              (lt, ":r", 0),
              (assign, ":this_at_war", 1),
            (try_end),
            (try_begin),
              (eq, ":this_at_war", 0),
              (faction_slot_eq, "fac_player_supporters_faction", slot_faction_state, sfs_active),
              (store_relation, ":rp", ":hf", "fac_player_supporters_faction"),
              (lt, ":rp", 0),
              (assign, ":this_at_war", 1),
            (try_end),
            (try_begin),
              (eq, ":this_at_war", 1),
              (val_add, ":at_war_human_cnt", 1),
            (try_end),
          (try_end),

          # When all active human kingdoms (>= 2) are simultaneously at war: 18% daily chance to trigger Second Advent
          (try_begin),
            (ge, ":active_human_cnt", 2),
            (eq, ":at_war_human_cnt", ":active_human_cnt"),
            (store_random_in_range, ":roll", 0, 100),
            (lt, ":roll", 18),
            (call_script, "script_start_second_advent_invasion"),
          (try_end),
        (try_end),

      # 4. Stage 2 -> Stage 3: Final Permanent Eradication (Second Advent 4 waves done & 0 alien centers left)
      # 3-Way Player Alignment Outcome:
      #   (A) Alien Collaborator -> Continent-Wide Manhunt (-100 with all K1..K6/commoners/merchants/manhunters, -40 all human lords, -25 honor, 0 reward)
      #   (B) Human-Aligned (K1..K6 or player kingdom) -> Grand Final Victory dialog_box + 25,000d / +500 renown / +30 honor
      #   (C) Neutral -> NO popup, NO reward, NO bounty, NO personal update
      (else_try),
        (eq, "$g_cataclysm_endgame_stage", 2),
        (eq, "$g_cataclysm_wave_1_done", 1),
        (eq, "$g_cataclysm_wave_2_done", 1),
        (eq, "$g_cataclysm_wave_3_done", 1),
        (eq, "$g_cataclysm_wave_4_done", 1),
        (eq, ":alien_centers", 0),

        (assign, "$g_cataclysm_endgame_stage", 3),
        (assign, "$g_cataclysm_second_advent", 0),

        # Permanently deactivate all 8 alien factions and lock all alien lords no_respawn forever
        (try_for_range, ":af", "fac_kingdom_7", "fac_kingdoms_end"),
          (faction_set_slot, ":af", slot_faction_state, sfs_inactive),
          (faction_set_slot, ":af", slot_faction_cataclysm_active, 0),
          (try_for_range, ":al", kings_begin, active_npcs_end),
            (store_troop_faction, ":alf", ":al"),
            (eq, ":alf", ":af"),
            (troop_set_slot, ":al", slot_troop_no_respawn, 1),
          (try_end),
        (try_end),

        # Purify every center on the map and clear clouds
        (try_for_range, ":c_clean", centers_begin, centers_end),
          (party_slot_eq, ":c_clean", slot_center_is_rift_corrupted, 1),
          (call_script, "script_set_center_rift_corruption", ":c_clean", 0),
        (try_end),
        (set_global_cloud_amount, 25),

        # 3-Way Player Alignment Check
        (try_begin),
          # (A) Alien Collaborator / Traitor to Humanity -> Continent-Wide Manhunt!
          (this_or_next|is_between, "$players_kingdom", "fac_kingdom_7", "fac_kingdoms_end"),
          (eq, "$g_player_served_alien", 1),
          (call_script, "script_change_player_honor", -25),
          (try_for_range, ":hf", "fac_kingdom_1", "fac_kingdom_7"),
            (set_relation, "fac_player_faction", ":hf", -100),
            (set_relation, "fac_player_supporters_faction", ":hf", -100),
          (try_end),
          (set_relation, "fac_player_faction", "fac_commoners", -100),
          (set_relation, "fac_player_faction", "fac_merchants", -100),
          (set_relation, "fac_player_faction", "fac_manhunters", -100),
          (try_for_range, ":hl", kings_begin, active_npcs_end),
            (store_troop_faction, ":hlf", ":hl"),
            (is_between, ":hlf", "fac_kingdom_1", "fac_kingdom_7"),
            (troop_get_slot, ":cur_rel", ":hl", slot_troop_player_relation),
            (try_begin),
              (gt, ":cur_rel", -40),
              (troop_set_slot, ":hl", slot_troop_player_relation, -40),
            (try_end),
          (try_end),
          (play_sound, "snd_gong"),
          (dialog_box,
           "@THE CRIMSON RIFT HAS COLLAPSED -- AND HUMANITY HAS NOT FORGOTTEN YOUR BETRAYAL!^^With all 8 Alien Kingdoms permanently eradicated, every human realm of Calradia has branded you a Traitor to Humanity. A continent-wide manhunt has been declared: all human kingdoms, lords, townsfolk, and manhunters now hunt you on sight (-100 faction relations, -25 honor)!",
           "@TRAITOR TO HUMANITY - CONTINENT-WIDE MANHUNT"),
        (else_try),
          # (B) Human-Aligned (K1..K6 or Player's own Calradian kingdom) -> Final Victory & Ultimate Reward!
          (this_or_next|is_between, "$players_kingdom", "fac_kingdom_1", "fac_kingdom_7"),
          (eq, "$players_kingdom", "fac_player_supporters_faction"),
          (troop_add_gold, "trp_player", 25000),
          (call_script, "script_change_troop_renown", "trp_player", 500),
          (call_script, "script_change_player_honor", 30),
          (play_sound, "snd_quest_completed"),
          (dialog_box,
           "@THE CRIMSON RIFT IS SEALED FOREVER!^^The 2.5x-3x Second Advent of all 8 Alien Kingdoms has been utterly shattered. The Rift collapses into eternal silence: all alien warlords, roamers, and overlords are permanently eradicated and will never return to Calradia.^^You are hailed as the Eternal Savior of Calradia (+25,000 denars, +500 renown, +30 honor)!",
           "@Final Victory - The Crimson Rift Permanently Sealed"),
        (else_try),
          # (C) Neutral -> No popup, no reward, no bounty, no personal update
          (try_begin),
          (try_end),
        (try_end),
      (try_end),
    ]),
"""
    pos = txt.rfind("]")
    txt = txt[:pos] + m7_scripts + txt[pos:]
    _write(p, txt)
    print("[M7] Patched module_scripts.py (Stage 1 persistence + 3-way Final Victory alignment + Second Advent)")


def patch_module_simple_triggers():
    """Update 24h wave clock for Stage 0/2, and keep 6 ordinary RP roamers spawning through Stages 0, 1, 2 (halt only in Stage 3)."""
    p = os.path.join(MS_DIR, "module_simple_triggers.py")
    txt = _read(p)
    if '"script_check_cataclysm_endgame_state"' in txt:
        print("[M7] module_simple_triggers.py already patched")
        return

    old_clock = """  # V2.1 M3: Daily Cataclysm 4-Wave Clock (Day 45 / 75 / 105 / 135 + offset, pausable)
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
   ]),"""

    new_clock = """  # V2.1 M3 + M7: Daily Cataclysm 4-Wave Clock (Stage 0: Day 45/75/105/135; Stage 2 Second Advent: +0/+10/+20/+30)
  (24,
   [
     (eq, "$g_cataclysm_initialized", 1),
     (eq, "$g_cataclysm_paused", 0),
     (this_or_next|eq, "$g_cataclysm_endgame_stage", 0),
     (eq, "$g_cataclysm_endgame_stage", 2),
     (store_current_day, ":cur_day"),
     (try_begin),
       (eq, "$g_cataclysm_endgame_stage", 2),
       (assign, ":w1_day", "$g_cataclysm_second_advent_day"),
       (store_add, ":w2_day", "$g_cataclysm_second_advent_day", 10),
       (store_add, ":w3_day", "$g_cataclysm_second_advent_day", 20),
       (store_add, ":w4_day", "$g_cataclysm_second_advent_day", 30),
     (else_try),
       (store_add, ":w1_day", 45, "$g_cataclysm_day_offset"),
       (store_add, ":w2_day", 75, "$g_cataclysm_day_offset"),
       (store_add, ":w3_day", 105, "$g_cataclysm_day_offset"),
       (store_add, ":w4_day", 135, "$g_cataclysm_day_offset"),
     (try_end),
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
   ]),"""
    txt = _replace_once(txt, old_clock, new_clock, "module_simple_triggers M7 wave clock")

    old_roamers = """     # Unlock hinterlands spawning per wave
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
     (try_end),"""

    new_roamers = """     # M7: Check Endgame Victory / 15-Day Peace / Second Advent / Permanent Seal
     (call_script, "script_check_cataclysm_endgame_state"),

     # Unlock hinterlands spawning per wave across Stages 0, 1, and 2 (persists after First Liberation; stops ONLY in Stage 3 Permanent Seal!)
     (assign, ":roamer_cap", 3),
     (try_begin),
       (eq, "$g_cataclysm_second_advent", 1),
       (assign, ":roamer_cap", 7),
     (try_end),
     (try_begin),
       (lt, "$g_cataclysm_endgame_stage", 3),
       (try_begin),
         (eq, "$g_cataclysm_wave_1_done", 1),
         (call_script, "script_spawn_cataclysm_roamer_in_hinterland", "fac_rp_outlaw_golems", "pt_rp_rock_golems", "fac_kingdom_1", "fac_kingdom_2", ":roamer_cap"),
       (try_end),
       (try_begin),
         (eq, "$g_cataclysm_wave_2_done", 1),
         (call_script, "script_spawn_cataclysm_roamer_in_hinterland", "fac_rp_outlaw_cactus", "pt_rp_cactus_bandits", "fac_kingdom_3", "fac_kingdom_4", ":roamer_cap"),
       (try_end),
       (try_begin),
         (eq, "$g_cataclysm_wave_3_done", 1),
         (call_script, "script_spawn_cataclysm_roamer_in_hinterland", "fac_rp_outlaw_deadmen", "pt_rp_deadman_bandits", "fac_kingdom_5", "fac_kingdom_6", ":roamer_cap"),
         (call_script, "script_spawn_cataclysm_roamer_in_hinterland", "fac_rp_outlaw_aquarians", "pt_rp_aquarian_raiders", "fac_kingdom_4", "fac_kingdom_6", ":roamer_cap"),
       (try_end),
       (try_begin),
         (eq, "$g_cataclysm_wave_4_done", 1),
         (call_script, "script_spawn_cataclysm_roamer_in_hinterland", "fac_rp_outlaw_banditos", "pt_rp_saddled_bandits", "fac_kingdom_1", "fac_kingdom_5", ":roamer_cap"),
         (call_script, "script_spawn_cataclysm_roamer_in_hinterland", "fac_rp_outlaw_werewolves", "pt_rp_werewolf_pack", "fac_kingdom_2", "fac_kingdom_3", ":roamer_cap"),
       (try_end),
     (try_end),"""
    txt = _replace_once(txt, old_roamers, new_roamers, "module_simple_triggers M7 roamer Stage 0..2 persistence")

    _write(p, txt)
    print("[M7] Patched module_simple_triggers.py (roamers persist through Stage 1, halt permanently in Stage 3)")


def patch_module_game_menus():
    p = os.path.join(MS_DIR, "module_game_menus.py")
    txt = _read(p)
    if '"qol_debug_second_advent"' in txt:
        print("[M7] module_game_menus.py already patched")
        return

    anchor = '      ("qol_toggle_cutscenes", [], "Toggle Cataclysm Invasion Cutscenes (ON / OFF)",'
    btn = '''      ("qol_debug_second_advent", [], "[Debug] Trigger Second Advent Now (2.5x-3x Strength Reinvasion)",
       [
         (call_script, "script_start_second_advent_invasion"),
         (try_begin),
           (eq, "$g_cataclysm_cinematic_phase", 0),
           (jump_to_menu, "mnu_cataclysm_qol_menu"),
         (try_end),
       ]),
'''
    txt = _replace_once(txt, anchor, btn + anchor, "module_game_menus M7 debug second advent button")
    _write(p, txt)
    print("[M7] Patched module_game_menus.py")


def main():
    patch_module_scripts()
    patch_module_simple_triggers()
    patch_module_game_menus()
    print("[M7] All revised M7 patches applied cleanly.")


if __name__ == "__main__":
    main()
