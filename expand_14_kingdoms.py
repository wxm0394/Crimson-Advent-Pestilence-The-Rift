#!/usr/bin/env python3
"""
Modular 14-Kingdom Expansion Framework for Module_system_merged_1174/ (V2.1).

Milestone M1 (active):
- Restores Warband 1.174 native 22 towns / 48 castles / 110 villages layout (no p_town_23).
- Preserves CDA Northern K1..K5 100% untouched.
- Expands diplomacy faction slot stride to 30 (120 / 150 / 180 / 210) for M2 readiness.
- Overhauls K6 (fac_kingdom_6 -> Order of the Pale Sands, fac_culture_6) as a 100% pure-human
  Death & Disease religious order occupying all Sarranid lands (town_19..22, castle_41..48,
  village_91..110, knight_6_1..20, kingdom_6_lady_1..20, kingdom_6_pretender).
- Full K6 troop tree (15 male mainline + 6 female Quarantine Sister branch, 0 gender swaps,
  48/48 itm_dd_* items mapped, 0 skin=2, 0 rp_womanface, 0 itm_rp_*).
- 3-channel Quarantine Sister recruitment: tavern mercenaries, K6 reinforcements (~25%),
  and K6 village menu ('village_recruit_sisters' with daily cooldown).
- Keeps human/alien boundary at K7 (K1..K6 shops have 0 RP sci-fi items).
- Caps normal overworld global cloud amount < 75 so sf_clouds_3 (64) blood-moon skyboxes
  never appear in the M1 human world.

Milestone M2 (reserved entry point):
- apply_m2_alien_kingdoms_and_roamers(...) for K7..K14 and 6 independent catastrophe roamers.
"""

import os
import re
import subprocess
import sys


def _read(path):
    with open(path, "r", encoding="latin-1") as f:
        return f.read()


def _write(path, text):
    with open(path, "w", encoding="latin-1") as f:
        f.write(text)


def _replace_once(text, old, new, label):
    assert old in text, f"[expand_14_kingdoms] Anchor not found ({label}): {old[:120]!r}"
    return text.replace(old, new, 1)


# ---------------------------------------------------------------------------
# 1. module_constants.py (diplomacy stride = 30 + village sister cooldown slot)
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
        "slot_faction_provocation_days_with_factions_begin \t\t= 150\n"
        "slot_faction_war_damage_inflicted_on_factions_begin \t= 180\n"
        "slot_faction_sum_advice_about_factions_begin \t\t\t= 210"
    )
    if "slot_faction_sum_advice_about_factions_begin \t\t\t= 210" not in txt:
        txt = _replace_once(txt, old_block, new_block, "constants diplomacy slots stride 30")

    if "slot_village_last_sister_recruit_day" not in txt:
        txt = txt.rstrip() + "\n\nslot_village_last_sister_recruit_day = 235\n"

    _write(path, txt)


# ---------------------------------------------------------------------------
# 2. K6 Order of the Pale Sands troops, nobles, NPCs & upgrade tree
# ---------------------------------------------------------------------------

def patch_k6_pale_sands_troops(ms_dir):
    """Inject K6 male extra troops, female Quarantine Sisters, K6 overhaul, and upgrade tree."""
    ext_path = os.path.join(ms_dir, "merged_ext_troops.py")
    ext_txt = _read(ext_path)

    if "def apply_k6_pale_sands_overhaul(" not in ext_txt:
        k6_code = r'''

# ---------------------------------------------------------------------------
# K6: Order of the Pale Sands (100% pure-human DD religious order)
# ---------------------------------------------------------------------------

from header_skills import *


def wp(x):
  n = 0
  n |= wp_one_handed(x)
  n |= wp_two_handed(x)
  n |= wp_polearm(x)
  n |= wp_archery(x)
  n |= wp_crossbow(x)
  n |= wp_throwing(x)
  return n


def wp_melee(x):
  n = 0
  n |= wp_one_handed(x + 20)
  n |= wp_two_handed(x)
  n |= wp_polearm(x + 10)
  return n


knows_common = knows_riding_1|knows_trade_2|knows_inventory_management_2|knows_prisoner_management_1|knows_leadership_1
def_attrib = str_7 | agi_5 | int_4 | cha_4


from header_skills import *

def wp(x):
  return (wp_one_handed(x) | wp_two_handed(x) | wp_polearm(x) |
          wp_archery(x) | wp_crossbow(x) | wp_throwing(x))

def wp_melee(x):
  return wp_one_handed(x + 20) | wp_two_handed(x) | wp_polearm(x + 10)

knows_common = knows_riding_1 | knows_trade_2 | knows_inventory_management_2 | knows_prisoner_management_1 | knows_leadership_1
def_attrib = str_7 | agi_5 | int_4 | cha_4


def _k6_set_face_skin(fc, skin_idx):
  return (fc & ~(0x3F << 204)) | ((skin_idx & 0x3F) << 204)


def _k6_get_face_skin(fc):
  return (fc >> 204) & 0x3F


def _k6_lock_human_male(t):
  t[3] = (t[3] & ~0xF) | 0
  if len(t) > 11 and _k6_get_face_skin(t[11]) > 7:
    t[11] = _k6_set_face_skin(t[11], _k6_get_face_skin(t[11]) % 8)
  if len(t) > 12 and t[12] != 0 and _k6_get_face_skin(t[12]) > 7:
    t[12] = _k6_set_face_skin(t[12], _k6_get_face_skin(t[12]) % 8)


def _k6_lock_human_female(t, idx_seed=0, randomize=False):
  t[3] = (t[3] & ~0xF) | tf_female
  while len(t) <= 12:
    t.append(0)
  f1 = t[11] if t[11] != 0 else 0x000000000000000100000000000000000000000000000000
  f2 = t[12]
  if randomize or (t[3] & tf_randomize_face) or (f2 != 0 and f2 != f1):
    t[11] = _k6_set_face_skin(f1, 0)
    t[12] = _k6_set_face_skin(f2 if f2 != 0 else f1, 4)
  else:
    s_idx = idx_seed % 5
    nf = _k6_set_face_skin(f1, s_idx)
    t[11] = nf
    t[12] = nf


_K6_MALE_FACE_1 = 0x000000018000000136db6db6db6db6db00000000001db6db0000000000000000
_K6_MALE_FACE_2 = 0x00000003bf0030037fffffff7fffffff00000000001fffff0000000000000000
_K6_WOMAN_FACE_1 = 0x0000000000000001000000000000000000000000000000000000000000000000
_K6_WOMAN_FACE_2 = 0x00000004000030037fffffff7fffffff00000000001fffff0000000000000000

K6_MERC_SISTERS = [
  ["k6_bandaged_sister", "Bandaged Sister", "Bandaged Sisters",
   tf_female|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet, 0, 0, fac_kingdom_6,
   [itm_dd_head_wrappings, itm_dd_bandaged_fem, itm_dd_tattered_dress, itm_wrapping_boots, itm_sarranid_mace_1],
   def_attrib|level(9), wp_melee(75), knows_common|knows_ironflesh_1|knows_athletics_2|knows_power_strike_1,
   _K6_WOMAN_FACE_1, _K6_WOMAN_FACE_2],
]

K6_EXTRA_TROOPS = [
  # Male mainline extra 5 nodes (fac_kingdom_6, skin=0)
  ["k6_plague_doctor", "Plague Doctor", "Plague Doctors",
   tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_gloves|tf_guarantee_ranged|tf_guarantee_shield, 0, 0, fac_kingdom_6,
   [itm_dd_plague_doctor, itm_dd_doctor_outfit, itm_dd_throwing_skull, itm_dd_silver_bolts, itm_dd_siege_crossbow, itm_dd_sickle_shield, itm_sarranid_boots_b, itm_leather_gloves, itm_arabian_sword_b],
   def_attrib|level(19), wp_melee(105)|wp_crossbow(120), knows_common|knows_ironflesh_3|knows_power_strike_3|knows_power_throw_3|knows_shield_3|knows_athletics_3,
   _K6_MALE_FACE_1, _K6_MALE_FACE_2],
  ["k6_chief_physician", "Chief Plague Physician", "Chief Plague Physicians",
   tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_gloves|tf_guarantee_ranged, 0, 0, fac_kingdom_6,
   [itm_dd_plague_doctor, itm_dd_doctor_outfit, itm_dd_the_the_book, itm_dd_throwing_skull, itm_dd_witch_crossbow, itm_dd_silver_bolts, itm_sarranid_boots_c, itm_mail_mittens, itm_arabian_sword_d],
   def_attrib|level(25), wp_melee(125)|wp_crossbow(145)|wp_firearm(145), knows_common|knows_ironflesh_4|knows_power_strike_4|knows_power_throw_4|knows_athletics_4,
   _K6_MALE_FACE_1, _K6_MALE_FACE_2],
  ["k6_black_death_reaper", "Black Death Reaper", "Black Death Reapers",
   tf_mounted|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_gloves|tf_guarantee_horse, 0, 0, fac_kingdom_6,
   [itm_dd_black_death_hood, itm_dd_bone_winged_helmet, itm_dd_death_robe, itm_dd_scythe1, itm_dd_blood_hunter, itm_sarranid_boots_d, itm_lamellar_gauntlets],
   def_attrib|level(27), wp_melee(150), knows_common|knows_riding_5|knows_ironflesh_5|knows_power_strike_5|knows_athletics_4,
   _K6_MALE_FACE_1, _K6_MALE_FACE_2],
  ["k6_witch_inquisitor", "Witch Inquisitor", "Witch Inquisitors",
   tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_gloves|tf_guarantee_ranged|tf_guarantee_shield, 0, 0, fac_kingdom_6,
   [itm_dd_skull_byzantion, itm_dd_black_helmet, itm_dd_witch_hunter, itm_dd_witch_crossbow, itm_dd_silver_bolts, itm_dd_shield_bastard, itm_sarranid_boots_d, itm_mail_mittens, itm_arabian_sword_d],
   def_attrib|level(25), wp_melee(125)|wp_crossbow(150)|wp_firearm(150), knows_common|knows_ironflesh_4|knows_power_strike_4|knows_shield_4|knows_athletics_4,
   _K6_MALE_FACE_1, _K6_MALE_FACE_2],
  ["k6_witch_outrider", "Witch Outrider", "Witch Outriders",
   tf_mounted|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_gloves|tf_guarantee_horse|tf_guarantee_shield, 0, 0, fac_kingdom_6,
   [itm_dd_skull_byzantion, itm_dd_witch_hunter, itm_dd_witch_courser, itm_dd_shield_bastard, itm_sarranid_boots_c, itm_mail_mittens, itm_sarranid_cavalry_sword],
   def_attrib|level(20), wp_melee(115), knows_common|knows_riding_4|knows_ironflesh_3|knows_power_strike_3|knows_shield_3,
   _K6_MALE_FACE_1, _K6_MALE_FACE_2],

  # Female Quarantine Sister branch (5 upgraded nodes, pure tf_female + human female faces 0..4)
  ["k6_blood_rose_sister", "Blood Rose Sister", "Blood Rose Sisters",
   tf_female|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet, 0, 0, fac_kingdom_6,
   [itm_dd_pilgrim_hood, itm_dd_dark_rose_dress, itm_dd_fem_lion, itm_dd_throwing_sickle, itm_sarranid_boots_a, itm_arabian_sword_a],
   def_attrib|level(14), wp_melee(95), knows_common|knows_ironflesh_2|knows_power_strike_2|knows_power_throw_2|knows_athletics_3,
   _K6_WOMAN_FACE_1, _K6_WOMAN_FACE_2],
  ["k6_crimson_lion_sister", "Crimson Lion Sister", "Crimson Lion Sisters",
   tf_female|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_gloves|tf_guarantee_shield, 0, 0, fac_kingdom_6,
   [itm_dd_byzantion_helmet_a, itm_dd_fem_lion_sleeve, itm_dd_sickle_shield, itm_sarranid_boots_b, itm_leather_gloves, itm_arabian_sword_b],
   def_attrib|level(19), wp_melee(115), knows_common|knows_ironflesh_3|knows_power_strike_3|knows_shield_3|knows_athletics_4,
   _K6_WOMAN_FACE_1, _K6_WOMAN_FACE_2],
  ["k6_resown_sister", "Resown Sister", "Resown Sisters",
   tf_female|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet, 0, 0, fac_kingdom_6,
   [itm_dd_pilgrim_hood, itm_dd_resown_dress, itm_dd_throwing_sickle, itm_sarranid_boots_a, itm_arabian_sword_a],
   def_attrib|level(14), wp_melee(95), knows_common|knows_ironflesh_2|knows_power_strike_2|knows_power_throw_2|knows_athletics_3,
   _K6_WOMAN_FACE_1, _K6_WOMAN_FACE_2],
  ["k6_mail_sister", "Mail Quarantine Sister", "Mail Quarantine Sisters",
   tf_female|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_gloves|tf_guarantee_shield, 0, 0, fac_kingdom_6,
   [itm_dd_byzantion_helmet_a, itm_dd_fem_mail, itm_dd_sickle_shield, itm_sarranid_boots_b, itm_leather_gloves, itm_arabian_sword_b],
   def_attrib|level(19), wp_melee(115), knows_common|knows_ironflesh_3|knows_power_strike_3|knows_shield_3|knows_athletics_4,
   _K6_WOMAN_FACE_1, _K6_WOMAN_FACE_2],
  ["k6_relic_inquisitor_sister", "Relic Inquisitor Sister", "Relic Inquisitor Sisters",
   tf_female|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_gloves|tf_guarantee_shield, 0, 0, fac_kingdom_6,
   [itm_dd_black_death_hood, itm_dd_fem_mail_sleev, itm_dd_great_bardiche, itm_dd_shield_bastard, itm_sarranid_boots_c, itm_mail_mittens, itm_arabian_sword_d],
   def_attrib|level(24), wp_melee(135), knows_common|knows_ironflesh_4|knows_power_strike_4|knows_shield_4|knows_athletics_5,
   _K6_WOMAN_FACE_1, _K6_WOMAN_FACE_2],
]


def apply_k6_pale_sands_overhaul(troops):
  # 10 native sarranid_* regular slots -> K6 Order of the Pale Sands male mainline
  _k6_regulars = {
    "sarranid_recruit": (
      "Oasis Pilgrim", "Oasis Pilgrims",
      tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet,
      [itm_dd_head_wrappings, itm_dd_straw_arm, itm_dd_clergy_robe, itm_wrapping_boots, itm_sickle, itm_sarranid_mace_1],
      def_attrib|level(4), wp_melee(60), knows_common|knows_athletics_1,
    ),
    "sarranid_footman": (
      "Flagellant Ascetic", "Flagellant Ascetics",
      tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet,
      [itm_dd_plague_hood, itm_dd_flagellant_body, itm_dd_throwing_sickle, itm_wrapping_boots, itm_sarranid_mace_1, itm_sarranid_axe_a],
      def_attrib|level(9), wp_melee(80), knows_common|knows_ironflesh_1|knows_power_strike_2|knows_power_throw_2|knows_athletics_2,
    ),
    "sarranid_veteran_footman": (
      "Flagellant Martyr", "Flagellant Martyrs",
      tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_shield,
      [itm_dd_plague_hood, itm_dd_flagellant_outfit, itm_dd_shortened_military_scythe, itm_dd_throwing_sickle, itm_dd_sickle_shield, itm_sarranid_boots_a, itm_sarranid_axe_a],
      def_attrib|level(14), wp_melee(95), knows_common|knows_ironflesh_2|knows_power_strike_3|knows_power_throw_2|knows_shield_2|knows_athletics_3,
    ),
    "sarranid_infantry": (
      "Horse-Head Zealot", "Horse-Head Zealots",
      tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_gloves,
      [itm_dd_horse_head_mask, itm_dd_wood_plate_armor, itm_dd_sword_two_handed_b, itm_dd_throwing_skull, itm_sarranid_boots_b, itm_leather_gloves],
      def_attrib|level(19), wp_melee(115), knows_common|knows_ironflesh_3|knows_power_strike_4|knows_power_throw_3|knows_athletics_3,
    ),
    "sarranid_guard": (
      "Black Executioner", "Black Executioners",
      tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_gloves,
      [itm_dd_black_helmet, itm_dd_black_armor, itm_dd_sword_two_handed_a, itm_dd_great_bardiche, itm_sarranid_boots_d, itm_lamellar_gauntlets],
      def_attrib|level(25), wp_melee(140), knows_common|knows_ironflesh_5|knows_power_strike_5|knows_athletics_4,
    ),
    "sarranid_skirmisher": (
      "Order Pilgrim Guard", "Order Pilgrim Guards",
      tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_ranged,
      [itm_dd_pilgrim_hood, itm_dd_clergy_shirt, itm_dd_pilgrim_disguise, itm_sarranid_boots_a, itm_arabian_sword_a, itm_light_crossbow, itm_bolts],
      def_attrib|level(9), wp_melee(75)|wp_crossbow(85), knows_common|knows_athletics_2|knows_ironflesh_1,
    ),
    "sarranid_archer": (
      "Quarantine Crossbowman", "Quarantine Crossbowmen",
      tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_ranged,
      [itm_dd_byzantion_helmet_a, itm_dd_red_rich, itm_dd_siege_crossbow, itm_bolts, itm_sarranid_boots_b, itm_arabian_sword_a],
      def_attrib|level(14), wp_melee(85)|wp_crossbow(110), knows_common|knows_ironflesh_2|knows_power_strike_2|knows_athletics_2,
    ),
    "sarranid_master_archer": (
      "Witch Hunter Crossbowman", "Witch Hunter Crossbowmen",
      tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_gloves|tf_guarantee_ranged,
      [itm_dd_skull_byzantion, itm_dd_witch_hunter, itm_dd_witch_crossbow, itm_dd_silver_bolts, itm_sarranid_boots_c, itm_leather_gloves, itm_arabian_sword_b],
      def_attrib|level(20), wp_melee(105)|wp_crossbow(135)|wp_firearm(135), knows_common|knows_ironflesh_3|knows_power_strike_3|knows_athletics_3,
    ),
    "sarranid_horseman": (
      "Desert Corpse Collector", "Desert Corpse Collectors",
      tf_mounted|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_horse,
      [itm_dd_skull_fur, itm_dd_wood_plate_armor, itm_dd_red_rich, itm_dd_throwing_skull, itm_sarranid_boots_b, itm_arabian_horse_a, itm_sarranid_axe_b],
      def_attrib|level(14), wp_melee(95), knows_common|knows_riding_3|knows_ironflesh_2|knows_power_strike_2|knows_power_throw_2,
    ),
    "sarranid_mamluke": (
      "Bone Inquisitor Knight", "Bone Inquisitor Knights",
      tf_mounted|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_gloves|tf_guarantee_horse|tf_guarantee_shield,
      [itm_dd_bone_helmet, itm_dd_bone_winged_helmet, itm_dd_black_armor, itm_dd_blood_hunter, itm_dd_shield_bastard, itm_sarranid_boots_d, itm_lamellar_gauntlets, itm_sarranid_cavalry_sword, itm_dd_sword_two_handed_a],
      def_attrib|level(26), wp_melee(145), knows_common|knows_riding_5|knows_ironflesh_5|knows_power_strike_5|knows_shield_4,
    ),
  }

  _lord_helmets = [itm_dd_bone_winged_helmet, itm_dd_black_helmet, itm_dd_plague_doctor, itm_dd_skull_byzantion]
  _lord_armors = [itm_dd_black_armor, itm_dd_witch_hunter, itm_dd_death_robe]
  _lord_horses = [itm_dd_blood_hunter, itm_dd_witch_courser]
  _lord_weapons = [itm_dd_sword_two_handed_a, itm_sarranid_cavalry_sword]
  _lady_dresses = [itm_dd_dark_rose_dress, itm_dd_resown_dress, itm_dd_tattered_dress]
  _k6_town_prefixes = ("town_19_", "town_20_", "town_21_", "town_22_")
  _k6_castle_seneschals = {f"castle_{i}_seneschal" for i in range(41, 49)}
  _k6_village_elders = {f"village_{i}_elder" for i in range(91, 111)}
  _k6_lord_ids = {f"knight_6_{i}": i for i in range(1, 21)}
  _k6_lady_ids = {f"kingdom_6_lady_{i}": i for i in range(1, 21)}

  for idx, t in enumerate(troops):
    tid = t[0]

    # 1. K6 Regulars (10 native sarranid_* slots)
    if tid in _k6_regulars:
      nm, pl, fl, inv, att, wp_val, skl = _k6_regulars[tid]
      t[1] = nm
      t[2] = pl
      t[3] = fl
      t[6] = fac_kingdom_6
      t[7] = list(inv)
      t[8] = att
      t[9] = wp_val
      t[10] = skl
      _k6_lock_human_male(t)
      continue

    # 2. K6 King (Grand Inquisitor Hakim)
    if tid == "kingdom_6_lord":
      t[1] = "Grand Inquisitor Hakim"
      t[2] = "Hakim"
      t[6] = fac_kingdom_6
      t[7] = [itm_dd_headless, itm_dd_black_armor, itm_dd_scythe1, itm_dd_blood_hunter, itm_sarranid_boots_d, itm_lamellar_gauntlets]
      t[10] = t[10] | knows_leadership_8 | knows_trainer_6
      _k6_lock_human_male(t)
      continue

    # 3. K6 20 Lords (knight_6_1..20)
    if tid in _k6_lord_ids:
      n = _k6_lord_ids[tid] - 1
      t[6] = fac_kingdom_6
      t[7] = [
        _lord_helmets[n % len(_lord_helmets)],
        _lord_armors[n % len(_lord_armors)],
        _lord_horses[n % len(_lord_horses)],
        _lord_weapons[n % len(_lord_weapons)],
        itm_dd_shield_bastard,
        itm_sarranid_boots_d,
        itm_lamellar_gauntlets,
      ]
      _k6_lock_human_male(t)
      continue

    # 4. K6 20 Ladies (kingdom_6_lady_1..20)
    if tid in _k6_lady_ids:
      n = _k6_lady_ids[tid] - 1
      t[6] = fac_kingdom_6
      t[7] = [_lady_dresses[n % len(_lady_dresses)], itm_sarranid_head_cloth, itm_sarranid_boots_a]
      _k6_lock_human_female(t, idx_seed=n, randomize=False)
      continue

    # 5. K6 Pretender (Arwa)
    if tid == "kingdom_6_pretender":
      t[6] = fac_kingdom_6
      t[7] = [itm_dd_dark_rose_dress, itm_dd_resown_dress, itm_sarranid_head_cloth, itm_sarranid_boots_b, itm_arabian_horse_b, itm_arabian_sword_d]
      _k6_lock_human_female(t, idx_seed=2, randomize=False)
      continue

    # 6. K6 Auxiliaries & Citizens & Desert Bandit
    if tid in ("sarranid_prison_guard", "sarranid_castle_guard"):
      _k6_lock_human_male(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor | tf_guarantee_boots
      t[7] = [itm_dd_byzantion_helmet_a, itm_dd_black_helmet, itm_dd_wood_plate_armor, itm_dd_witch_hunter, itm_dd_sickle_shield, itm_sarranid_boots_c, itm_arabian_sword_b]
    elif tid in ("sarranid_messenger", "sarranid_deserter"):
      _k6_lock_human_male(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor | tf_guarantee_boots
      t[7] = [itm_dd_pilgrim_hood, itm_dd_plague_hood, itm_dd_clergy_shirt, itm_dd_pilgrim_disguise, itm_sarranid_boots_a, itm_arabian_sword_a]
    elif tid == "sarranid_merchant":
      _k6_lock_human_male(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor | tf_guarantee_boots
      t[7] = [itm_dd_pilgrim_hood, itm_dd_red_rich, itm_sarranid_boots_b, itm_arabian_sword_a]
    elif tid == "sarranid_townsman":
      _k6_lock_human_male(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor | tf_guarantee_boots
      t[7] = [itm_dd_head_wrappings, itm_dd_pilgrim_hood, itm_dd_clergy_robe, itm_dd_clergy_shirt, itm_dd_pilgrim_disguise, itm_wrapping_boots, itm_sarranid_boots_a]
    elif tid == "sarranid_townswoman":
      _k6_lock_human_female(t, idx_seed=idx, randomize=True)
      t[3] |= tf_guarantee_armor | tf_guarantee_boots
      t[7] = [itm_dd_tattered_dress, itm_dd_resown_dress, itm_dd_dark_rose_dress, itm_sarranid_head_cloth, itm_wrapping_boots, itm_sarranid_boots_a]
    elif tid == "desert_bandit":
      _k6_lock_human_male(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor | tf_guarantee_boots | tf_guarantee_horse | tf_mounted
      t[7] = [itm_dd_head_wrappings, itm_dd_plague_hood, itm_dd_flagellant_body, itm_dd_clergy_robe, itm_dd_throwing_sickle, itm_sarranid_boots_a, itm_arabian_horse_a, itm_arabian_sword_a, itm_sarranid_axe_a]
    elif tid.startswith(_k6_town_prefixes):
      if (t[3] & 0xF) == tf_female:
        _k6_lock_human_female(t, idx_seed=idx, randomize=True)
        t[3] |= tf_guarantee_armor | tf_guarantee_boots
        t[7] = [itm_dd_resown_dress, itm_dd_dark_rose_dress, itm_sarranid_head_cloth, itm_sarranid_boots_a]
      else:
        _k6_lock_human_male(t)
        t[3] |= tf_guarantee_helmet | tf_guarantee_armor | tf_guarantee_boots
        t[7] = [itm_dd_pilgrim_hood, itm_dd_clergy_robe, itm_dd_red_rich, itm_sarranid_boots_b]
    elif tid in _k6_castle_seneschals:
      _k6_lock_human_male(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor | tf_guarantee_boots
      t[7] = [itm_dd_plague_hood, itm_dd_doctor_outfit, itm_dd_red_rich, itm_sarranid_boots_b]
    elif tid in _k6_village_elders:
      _k6_lock_human_male(t)
      t[3] |= tf_guarantee_helmet | tf_guarantee_armor | tf_guarantee_boots
      t[7] = [itm_dd_head_wrappings, itm_dd_clergy_robe, itm_dd_straw_arm, itm_wrapping_boots]
'''
        merc_hook = '  merc_idx = next(i for i, t in enumerate(troops) if t[0] == "mercenaries_end")\n  troops[merc_idx:merc_idx] = MERCENARY_TROOPS'
        merc_hook_new = merc_hook + "\n  merc_idx2 = next(i for i, t in enumerate(troops) if t[0] == \"mercenaries_end\")\n  troops[merc_idx2:merc_idx2] = K6_MERC_SISTERS"
        ext_txt = _replace_once(ext_txt, merc_hook, merc_hook_new, "merged_ext_troops K6_MERC_SISTERS hook")

        sol_hook = '  sol_end_idx = next(i for i, t in enumerate(troops) if t[0] == "town_walker_1")\n  troops[sol_end_idx:sol_end_idx] = INVADER_TROOPS'
        sol_hook_new = (
            sol_hook
            + '\n  sol_end_idx2 = next(i for i, t in enumerate(troops) if t[0] == "town_walker_1")\n'
            + '  troops[sol_end_idx2:sol_end_idx2] = K6_EXTRA_TROOPS\n\n'
            + '  # 4. Apply K6 Order of the Pale Sands pure-human DD overhaul (K1..K5 untouched)\n'
            + '  apply_k6_pale_sands_overhaul(troops)'
        )
        ext_txt = _replace_once(ext_txt, sol_hook, sol_hook_new, "merged_ext_troops K6_EXTRA_TROOPS & overhaul hook")
        ext_txt = ext_txt.rstrip() + "\n" + k6_code
        _write(ext_path, ext_txt)

    # Replace native sarranid_* upgrade block in module_troops.py with exact K6 15-male + 6-female upgrade trees
    mt_path = os.path.join(ms_dir, "module_troops.py")
    mt_txt = _read(mt_path)
    old_sar_upg = re.compile(
        r'upgrade\(troops,"sarranid_recruit","sarranid_footman"\).*?upgrade\(troops,"sarranid_horseman","sarranid_mamluke"\)',
        re.DOTALL,
    )
    new_sar_upg = '''# K6 Order of the Pale Sands Male Mainline (15 nodes, zero gender swaps)
upgrade2(troops,"sarranid_recruit","sarranid_footman","sarranid_skirmisher")
upgrade(troops,"sarranid_footman","sarranid_veteran_footman")
upgrade2(troops,"sarranid_veteran_footman","sarranid_infantry","k6_plague_doctor")
upgrade(troops,"sarranid_infantry","sarranid_guard")
upgrade2(troops,"k6_plague_doctor","k6_chief_physician","k6_black_death_reaper")
upgrade2(troops,"sarranid_skirmisher","sarranid_archer","sarranid_horseman")
upgrade(troops,"sarranid_archer","sarranid_master_archer")
upgrade(troops,"sarranid_master_archer","k6_witch_inquisitor")
upgrade(troops,"sarranid_horseman","k6_witch_outrider")
upgrade(troops,"k6_witch_outrider","sarranid_mamluke")
# K6 Quarantine Sisters Female Branch (6 nodes, pure tf_female)
upgrade2(troops,"k6_bandaged_sister","k6_blood_rose_sister","k6_resown_sister")
upgrade(troops,"k6_blood_rose_sister","k6_crimson_lion_sister")
upgrade(troops,"k6_resown_sister","k6_mail_sister")
upgrade(troops,"k6_mail_sister","k6_relic_inquisitor_sister")'''
    m_u = old_sar_upg.search(mt_txt)
    assert m_u, "[expand_14_kingdoms] Could not locate native sarranid_* upgrade block in module_troops.py"
    mt_txt = mt_txt[:m_u.start()] + new_sar_upg + mt_txt[m_u.end():]
    _write(mt_path, mt_txt)


# ---------------------------------------------------------------------------
# 3. Party templates (K6 ~25% Quarantine Sisters + M1 low-freq Heretic roamers)
# ---------------------------------------------------------------------------

def patch_party_templates_and_cloud_cap(ms_dir):
    # A. Mix ~25% Quarantine Sisters into pt_kingdom_6_reinforcements_a/b/c
    mpt_path = os.path.join(ms_dir, "module_party_templates.py")
    txt = _read(mpt_path)
    txt = _replace_once(
        txt,
        '  ("kingdom_6_reinforcements_a", "{!}kingdom_6_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_sarranid_recruit,5,10),(trp_sarranid_footman,2,4)]),',
        '  ("kingdom_6_reinforcements_a", "{!}kingdom_6_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_sarranid_recruit,5,10),(trp_sarranid_footman,2,4),(trp_k6_bandaged_sister,2,4)]),',
        "pt_kingdom_6_reinforcements_a",
    )
    txt = _replace_once(
        txt,
        '  ("kingdom_6_reinforcements_b", "{!}kingdom_6_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_sarranid_skirmisher,2,4),(trp_sarranid_veteran_footman,2,3),(trp_sarranid_footman,1,3)]),',
        '  ("kingdom_6_reinforcements_b", "{!}kingdom_6_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_sarranid_skirmisher,2,4),(trp_sarranid_veteran_footman,2,3),(trp_k6_blood_rose_sister,1,3),(trp_k6_resown_sister,1,2)]),',
        "pt_kingdom_6_reinforcements_b",
    )
    txt = _replace_once(
        txt,
        '  ("kingdom_6_reinforcements_c", "{!}kingdom_6_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_sarranid_horseman,3,5)]),',
        '  ("kingdom_6_reinforcements_c", "{!}kingdom_6_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_sarranid_horseman,2,4),(trp_k6_plague_doctor,1,2),(trp_k6_crimson_lion_sister,1,2),(trp_k6_mail_sister,1,2)]),',
        "pt_kingdom_6_reinforcements_c",
    )
    txt = txt.replace(
        '("dd_plague_horde", "Plague Horde",',
        '("dd_plague_horde", "Heretic Ascetic Fanatics",',
        1,
    )
    _write(mpt_path, txt)

    # B. Keep normal overworld global cloud amount < 75 (0% blood-moon skybox in M1 human world)
    mst_path = os.path.join(ms_dir, "module_simple_triggers.py")
    st_txt = _read(mst_path)
    if "# M1 human world cloud cap (< 75)" not in st_txt:
        cloud_trigger = '''
  # M1 human world cloud cap (< 75) so sf_clouds_3 (64) blood-moon skyboxes never trigger
  (1,
   [
     (get_global_cloud_amount, ":cur_cloud"),
     (try_begin),
       (ge, ":cur_cloud", 75),
       (set_global_cloud_amount, 70),
     (try_end),
   ]),
]
'''
        idx = st_txt.rfind("]")
        assert idx != -1
        st_txt = st_txt[:idx] + cloud_trigger
        _write(mst_path, st_txt)

    # C. Set initial cloud amount safely below 75 on game start
    mtr_path = os.path.join(ms_dir, "module_triggers.py")
    tr_txt = _read(mtr_path)
    if "# M1 initial cloud clamp" not in tr_txt:
        init_cloud = '''
  # M1 initial cloud clamp (< 75)
  (0.1, 0, ti_once, [],
   [
     (set_global_cloud_amount, 30),
   ]),
]
'''
        idx = tr_txt.rfind("]")
        assert idx != -1
        tr_txt = tr_txt[:idx] + init_cloud
        _write(mtr_path, tr_txt)


# ---------------------------------------------------------------------------
# 4. Village menu: Recruit Quarantine Sisters in K6 villages (daily cooldown)
# ---------------------------------------------------------------------------

def patch_village_sister_recruitment(ms_dir):
    gmp = os.path.join(ms_dir, "module_game_menus.py")
    gtxt = _read(gmp)
    if '"village_recruit_sisters"' not in gtxt:
        anchor = (
            '      ("recruit_volunteers",\n'
            '      [\n'
            '        (call_script, "script_cf_village_recruit_volunteers_cond"),\n'
            '       ]\n'
            '       ,"Recruit Volunteers.",\n'
            '       [\n'
            '         (try_begin),\n'
            '           (call_script, "script_cf_enter_center_location_bandit_check"),\n'
            '         (else_try),\n'
            '           (jump_to_menu, "mnu_recruit_volunteers"),\n'
            '         (try_end),\n'
            '        ]),'
        )
        sister_opt = '''
      ("village_recruit_sisters",
      [
        (neg|party_slot_eq, "$current_town", slot_village_state, svs_looted),
        (neg|party_slot_eq, "$current_town", slot_village_state, svs_being_raided),
        (neg|party_slot_ge, "$current_town", slot_village_infested_by_bandits, 1),
        (party_slot_eq, "$current_town", slot_center_culture, "fac_culture_6"),
        (party_slot_ge, "$current_town", slot_center_player_relation, 0),
        (store_current_day, ":cur_day"),
        (neg|party_slot_ge, "$current_town", slot_village_last_sister_recruit_day, ":cur_day"),
      ],
      "Recruit Quarantine Sisters.",
      [
        (store_random_in_range, ":num_sisters", 3, 8),
        (party_get_free_companions_capacity, ":free_cap", "p_main_party"),
        (val_min, ":num_sisters", ":free_cap"),
        (store_troop_gold, ":gold", "trp_player"),
        (store_div, ":gold_cap", ":gold", 40),
        (val_min, ":num_sisters", ":gold_cap"),
        (try_begin),
          (gt, ":num_sisters", 0),
          (store_mul, ":cost", ":num_sisters", 40),
          (troop_remove_gold, "trp_player", ":cost"),
          (party_add_members, "p_main_party", "trp_k6_bandaged_sister", ":num_sisters"),
          (store_current_day, ":cur_day"),
          (val_add, ":cur_day", 1),
          (party_set_slot, "$current_town", slot_village_last_sister_recruit_day, ":cur_day"),
          (assign, reg1, ":num_sisters"),
          (assign, reg2, ":cost"),
          (display_message, "@You recruited {reg1} Bandaged Sisters for {reg2} denars."),
        (else_try),
          (display_message, "@You lack sufficient party space or denars (40 denars per Sister)."),
        (try_end),
        (jump_to_menu, "mnu_village"),
      ]),'''
        gtxt = _replace_once(gtxt, anchor, anchor + sister_opt, "game_menus village_recruit_sisters")

    # Update start_game_0 lore for V2.1 M1 (6 human kingdoms)
    old_intro = (
        '"Welcome, adventurer, to Mount and Blade: Warband. Before beginning the game you must create your character. '
        'Remember that in the traditional medieval society depicted in the game, war and politics are usually dominated '
        'by male members of the nobility. That does not however mean that you should not choose to play a female character, '
        'or one who is not of noble birth. Male nobles may have a somewhat easier start, but women and commoners can attain '
        'all of the same goals -- and in fact may have a much more interesting if more challenging early game."'
    )
    new_intro = (
        '"Welcome, adventurer, to Crimson Advent: Pestilence & The Rift.^^'
        'Across the rotting north, the Black Pestilence swept through stone alleys and shattered the old crowns, leaving five '
        'fallen medieval syndicates -- The Calradia Guard, Noble Deceivers, The Rowdies, The Cleaver Clan, and The Unholy Circle -- to '
        'fight over plague-haunted ruins with blade, crossbow, and black powder.^^'
        'Across the southern dunes, the fanatic Order of the Pale Sands -- plague doctors, witch hunters, bone inquisitors, and '
        'quarantine sisters -- enforces a ruthless desert quarantine as dark omens gather beyond the horizon.^^'
        'Before your legend begins, forge your character. Every crown and ruin waits to be claimed."'
    )
    if old_intro in gtxt:
        gtxt = _replace_once(gtxt, old_intro, new_intro, "game_menus start_game_0 lore")

    _write(gmp, gtxt)


# ---------------------------------------------------------------------------
# 5. Audit fixes: human/alien boundary at K7, shops, loot, strings, troop_get_type
# ---------------------------------------------------------------------------

def patch_audit_fixes(ms_dir):
    # 1. module_scripts.py: firearms/ammo in shops, faction-isolated goods/loot, K6 custom battle sync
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

    # Goods merchants & loot faction isolation
    stxt = stxt.replace(
        '        (troop_add_merchandise, "trp_temp_troop", itp_type_goods, ":plunder_amount"),',
        '        (store_faction_of_party, ":loot_faction", "$g_enemy_party"),\n'
        '        (troop_add_merchandise_with_faction, "trp_temp_troop", ":loot_faction", itp_type_goods, ":plunder_amount"),',
    )
    stxt = stxt.replace(
        '      (troop_clear_inventory, ":merchant_troop"),\n'
        '      (troop_add_merchandise, ":merchant_troop", itp_type_goods, ":number_of_items_in_village"),',
        '      (troop_clear_inventory, ":merchant_troop"),\n'
        '      (store_faction_of_party, ":cur_faction", ":village_no"),\n'
        '      (try_begin),\n'
        '        (neg|is_between, ":cur_faction", npc_kingdoms_begin, npc_kingdoms_end),\n'
        '        (party_get_slot, ":cur_faction", ":village_no", slot_center_original_faction),\n'
        '      (try_end),\n'
        '      (troop_add_merchandise_with_faction, ":merchant_troop", ":cur_faction", itp_type_goods, ":number_of_items_in_village"),',
    )
    stxt = stxt.replace(
        '\t  (troop_clear_inventory, ":cur_merchant"),\n'
        '      (troop_add_merchandise, ":cur_merchant", itp_type_goods, ":number_of_items_in_town"),',
        '\t  (troop_clear_inventory, ":cur_merchant"),\n'
        '      (store_faction_of_party, ":cur_faction", ":cur_center"),\n'
        '      (try_begin),\n'
        '        (neg|is_between, ":cur_faction", npc_kingdoms_begin, npc_kingdoms_end),\n'
        '        (party_get_slot, ":cur_faction", ":cur_center", slot_center_original_faction),\n'
        '      (try_end),\n'
        '      (troop_add_merchandise_with_faction, ":cur_merchant", ":cur_faction", itp_type_goods, ":number_of_items_in_town"),',
    )

    # Custom battle K6 sync to new DD Order troops
    old_qb = (
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_1_infantry, "trp_sarranid_veteran_footman"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_2_infantry, "trp_sarranid_infantry"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_1_archer, "trp_sarranid_skirmisher"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_2_archer, "trp_sarranid_archer"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_1_cavalry, "trp_sarranid_horseman"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_2_cavalry, "trp_sarranid_mamluke"),'
    )
    new_qb = (
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_1_infantry, "trp_sarranid_veteran_footman"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_2_infantry, "trp_sarranid_guard"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_1_archer, "trp_sarranid_archer"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_2_archer, "trp_sarranid_master_archer"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_1_cavalry, "trp_k6_witch_outrider"),\n'
        '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_2_cavalry, "trp_sarranid_mamluke"),'
    )
    if old_qb in stxt:
        stxt = _replace_once(stxt, old_qb, new_qb, "scripts quick_battle K6 DD Order")

    _write(sp, stxt)

    # 2. module_strings.py: K1..K6 adjectives, caravan names, titles
    strp = os.path.join(ms_dir, "module_strings.py")
    strtxt = _read(strp)
    for o, n in (
        ('("kingdom_1_adjective",                     "Swadian"),', '("kingdom_1_adjective",                     "Calradia Guard"),'),
        ('("kingdom_2_adjective",                     "Vaegir"),', '("kingdom_2_adjective",                     "Noble Deceiver"),'),
        ('("kingdom_3_adjective",                     "Khergit"),', '("kingdom_3_adjective",                     "Rowdy"),'),
        ('("kingdom_4_adjective",                     "Nord"),', '("kingdom_4_adjective",                     "Cleaver Clan"),'),
        ('("kingdom_5_adjective",                     "Rhodok"),', '("kingdom_5_adjective",                     "Unholy Circle"),'),
        ('("kingdom_6_adjective",                     "Sarranid"),', '("kingdom_6_adjective",                     "Pale Sands"),'),
        ('("swadians", "Swadians"),', '("swadians", "Calradia Guard"),'),
        ('("vaegirs", "Vaegirs"),', '("vaegirs", "Noble Deceivers"),'),
        ('("khergits", "Khergits"),', '("khergits", "Rowdies"),'),
        ('("nords", "Nords"),', '("nords", "Cleaver Clan"),'),
        ('("rhodoks", "Rhodoks"),', '("rhodoks", "Unholy Circle"),'),
        ('("sarranids", "Sarranids"),', '("sarranids", "Pale Sands Order"),'),
        ('("faction_title_male_1", "Count {s0}"),', '("faction_title_male_1", "Captain {s0}"),'),
        ('("faction_title_male_2", "Boyar {s0}"),', '("faction_title_male_2", "Lord {s0}"),'),
        ('("faction_title_male_3", "{s0} Noyan"),', '("faction_title_male_3", "Boss {s0}"),'),
        ('("faction_title_male_4", "Jarl {s0}"),', '("faction_title_male_4", "Warchief {s0}"),'),
        ('("faction_title_male_5", "Count {s0}"),', '("faction_title_male_5", "Inquisitor {s0}"),'),
        ('("faction_title_male_6", "Emir {s0}"),', '("faction_title_male_6", "Inquisitor {s0}"),'),
        ('("faction_title_female_6", "Sayeda {s0}"),', '("faction_title_female_6", "Abbess {s0}"),'),
    ):
        strtxt = strtxt.replace(o, n)
    _write(strp, strtxt)

    # 3. module_items.py: restrict unrestricted Native medieval gear to _HUMAN_FACS (K1..K6), hide flintlock_pistol
    mip = os.path.join(ms_dir, "module_items.py")
    mitxt = _read(mip)
    if "_HUMAN_FACS =" not in mitxt:
        mitxt = mitxt.rstrip() + (
            "\n\n# Human/Alien shop boundary at K7: Native medieval merchandise restricted to _HUMAN_FACS (K1..K6)\n"
            "_HUMAN_FACS = [fac_kingdom_1, fac_kingdom_2, fac_kingdom_3, fac_kingdom_4, fac_kingdom_5, fac_kingdom_6]\n"
            "_UNIVERSAL_TYPES = {itp_type_goods, itp_type_animal, itp_type_book}\n"
            "for _it in items:\n"
            "  if _it[0] == 'flintlock_pistol':\n"
            "    _it[3] &= ~itp_merchandise\n"
            "    continue\n"
            "  if not _it[0].startswith(('cda_', 'dd_', 'rp_')) and (_it[3] & itp_merchandise) and ((_it[3] & 0xFF) not in _UNIVERSAL_TYPES):\n"
            "    if len(_it) == 8:\n"
            "      _it.extend([[], _HUMAN_FACS])\n"
            "    elif len(_it) == 9:\n"
            "      _it.append(_HUMAN_FACS)\n"
            "    elif len(_it) >= 10:\n"
            "      _kept = [_f for _f in _it[9] if _f in _HUMAN_FACS]\n"
            "      _it[9] = _kept if _kept else _HUMAN_FACS\n"
        )
        _write(mip, mitxt)

    # 4. Normalize troop_get_type across module scripts (val_mod, <dest>, 2) for M2/M3 alien skin=2 readiness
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


# ---------------------------------------------------------------------------
# 6. Pre-generate IDs & M2 Reserved Entry Point
# ---------------------------------------------------------------------------

def _pregenerate_ids(ms_dir):
    """Pre-generate ID_*.py files in dependency order so build_module.sh succeeds on pass 1."""
    steps = [
        ("module_factions", "factions", "ID_factions.py", "fac"),
        ("module_map_icons", "map_icons", "ID_map_icons.py", "icon"),
        ("module_scene_props", "scene_props", "ID_scene_props.py", "spr"),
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
            raise SystemExit(f"[expand_14_kingdoms] Failed to pre-generate {out_file}:\n{res.stdout}\n{res.stderr}")


def _m2_patch_constants(ms_dir):
    path = os.path.join(ms_dir, "module_constants.py")
    txt = _read(path)
    additions = (
        "\n# Milestone M2: Alien invader & catastrophe slots (above diplomacy stride 210..239)\n"
        "slot_faction_is_invader = 250\n"
        "slot_faction_cataclysm_active = 251\n"
        "slot_troop_no_respawn = 252\n"
    )
    if "slot_faction_is_invader" not in txt:
        txt = txt.rstrip() + "\n" + additions
        _write(path, txt)


def _m2_patch_factions(ms_dir):
    path = os.path.join(ms_dir, "module_factions.py")
    txt = _read(path)
    if '"culture_7"' not in txt:
        old_c6 = '  ("culture_6",  "{!}culture_6", 0, 0.9, [], []),'
        new_c = old_c6 + "\n" + "\n".join(
            f'  ("culture_{i}",  "{{!}}culture_{i}", 0, 0.9, [], []),' for i in range(7, 15)
        )
        txt = _replace_once(txt, old_c6, new_c, "module_factions culture_7..14")

    if '"kingdom_7"' not in txt:
        old_k6 = (
            '  ("kingdom_6",  "Order of the Pale Sands",  0, 0.9, '
            '[("outlaws",-0.05),("peasant_rebels", -0.1),("deserters", -0.02),'
            '("mountain_bandits", -0.05),("forest_bandits", -0.05)], [], 0xDDDD33),'
        )
        rel_str = (
            '[("outlaws",-0.05),("peasant_rebels", -0.1),("deserters", -0.02),'
            '("mountain_bandits", -0.05),("forest_bandits", -0.05)]'
        )
        k7_14_defs = [
            ("kingdom_7", "The Dark Mech Dominion", "0x4444AA"),
            ("kingdom_8", "Kingdom of The Funguian", "0x55AA44"),
            ("kingdom_9", "The Ancestral Khanate", "0xCC8833"),
            ("kingdom_10", "The Space Federation", "0x3399FF"),
            ("kingdom_11", "The Termite Colony", "0xAA6622"),
            ("kingdom_12", "The Venusian Dominion", "0xFF55AA"),
            ("kingdom_13", "The Martian Syndicate", "0xCC2222"),
            ("kingdom_14", "The Iron Shogunate", "0x8899AA"),
        ]
        k7_14_lines = "\n".join(
            f'  ("{fid}",  "{fname}", 0, 0.9, {rel_str}, [], {col}),'
            for fid, fname, col in k7_14_defs
        )
        txt = _replace_once(txt, old_k6, old_k6 + "\n" + k7_14_lines, "module_factions kingdom_7..14")

    if '"rp_outlaw_golems"' not in txt:
        old_fb = (
            '  ("forest_bandits","Forest Bandits", 0, 0.5,'
            '[("commoners",-0.2),("merchants",-0.5),("manhunters",-0.6),("player_faction",-0.15)], [], 0x888888),'
        )
        roamer_rel = '[("commoners",-0.8),("merchants",-0.8),("manhunters",-0.8),("player_faction",-0.8)]'
        roamers = [
            ("rp_outlaw_golems", "Obsidian Golem Brood", "0x666677"),
            ("rp_outlaw_cactus", "Cactus Wastelanders", "0x558833"),
            ("rp_outlaw_deadmen", "Deadman Outlaws", "0x773333"),
            ("rp_outlaw_aquarians", "Abyssal Aquarians", "0x227799"),
            ("rp_outlaw_banditos", "Crimson Banditos", "0xAA3322"),
            ("rp_outlaw_werewolves", "Crimson Werewolf Pack", "0x552244"),
        ]
        roamer_lines = "\n".join(
            f'  ("{fid}","{fname}", max_player_rating(-30), 0.5,{roamer_rel}, [], {col}),'
            for fid, fname, col in roamers
        ) + '\n  ("rp_outlaws_end", "{!}rp_outlaws_end", 0, 0.5, [], []),'
        txt = _replace_once(txt, old_fb, old_fb + "\n" + roamer_lines, "module_factions 6 rp_outlaw_*")

    _write(path, txt)


def _m2_patch_meshes_and_strings(ms_dir):
    # 1. module_meshes.py: pic_arms_kingdom_7..14 right after pic_sarranid_arms
    mp = os.path.join(ms_dir, "module_meshes.py")
    mtxt = _read(mp)
    if '"pic_arms_kingdom_7"' not in mtxt:
        old_m = '  ("pic_sarranid_arms", 0, "pic_sarranid_arms", 0, 0, 0, 0, 0, 0, 1, 1, 1),'
        res_cycle = [
            "pic_arms_swadian",
            "pic_arms_vaegir",
            "pic_arms_khergit",
            "pic_arms_nord",
            "pic_arms_rhodok",
            "pic_sarranid_arms",
            "pic_arms_swadian",
            "pic_arms_vaegir",
        ]
        new_m = old_m + "\n" + "\n".join(
            f'  ("pic_arms_kingdom_{7 + i}", 0, "{res_cycle[i]}", 0, 0, 0, 0, 0, 0, 1, 1, 1),'
            for i in range(8)
        )
        mtxt = _replace_once(mtxt, old_m, new_m, "module_meshes pic_arms_kingdom_7..14")
        _write(mp, mtxt)

    # 2. module_strings.py: faction_title_male/female_7..14 + kingdom_7..14_adjective
    sp = os.path.join(ms_dir, "module_strings.py")
    stxt = _read(sp)
    if '"faction_title_male_7"' not in stxt:
        old_tm = '  ("faction_title_male_6", "Inquisitor {s0}"),'
        male_titles = [
            (7, "Arch-Mech {s0}"),
            (8, "Spore-Lord {s0}"),
            (9, "Chieftain {s0}"),
            (10, "Commander {s0}"),
            (11, "Hive-Lord {s0}"),
            (12, "Archon {s0}"),
            (13, "Syndicate Boss {s0}"),
            (14, "Shogun {s0}"),
        ]
        new_tm = old_tm + "\n" + "\n".join(
            f'  ("faction_title_male_{k}", "{t}"),' for k, t in male_titles
        )
        stxt = _replace_once(stxt, old_tm, new_tm, "module_strings faction_title_male_7..14")

    if '"faction_title_female_7"' not in stxt:
        old_tf = '  ("faction_title_female_6", "Abbess {s0}"),'
        female_titles = [
            (7, "Arch-Mech {s0}"),
            (8, "Spore-Lady {s0}"),
            (9, "Matriarch {s0}"),
            (10, "Commander {s0}"),
            (11, "Hive-Queen {s0}"),
            (12, "Archoness {s0}"),
            (13, "Syndicate Dame {s0}"),
            (14, "Onna-Shogun {s0}"),
        ]
        new_tf = old_tf + "\n" + "\n".join(
            f'  ("faction_title_female_{k}", "{t}"),' for k, t in female_titles
        )
        stxt = _replace_once(stxt, old_tf, new_tf, "module_strings faction_title_female_7..14")

    if '"kingdom_7_adjective"' not in stxt:
        old_adj = '  ("kingdom_6_adjective",                     "Pale Sands"),'
        adjs = [
            (7, "Dark Mech"),
            (8, "Funguian"),
            (9, "Ancestral"),
            (10, "Space Federation"),
            (11, "Termite"),
            (12, "Venusian"),
            (13, "Martian Syndicate"),
            (14, "Iron Shogunate"),
        ]
        new_adj = old_adj + "\n" + "\n".join(
            f'  ("kingdom_{k}_adjective",                     "{a}"),' for k, a in adjs
        )
        stxt = _replace_once(stxt, old_adj, new_adj, "module_strings kingdom_7..14_adjective")

    _write(sp, stxt)


def _m2_patch_items(ms_dir):
    """Bind all 406 itm_rp_* items to [fac_kingdom_7..14] (0 RP items in K1..K6 human shops at game start)."""
    mip = os.path.join(ms_dir, "module_items.py")
    mitxt = _read(mip)
    if "_ALIEN_FACS =" not in mitxt:
        mitxt = mitxt.rstrip() + (
            "\n\n# Milestone M2: Bind all itm_rp_* items to Alien Kingdoms K7..K14\n"
            "_ALIEN_FACS = [fac_kingdom_7, fac_kingdom_8, fac_kingdom_9, fac_kingdom_10, "
            "fac_kingdom_11, fac_kingdom_12, fac_kingdom_13, fac_kingdom_14]\n"
            "for _it in items:\n"
            "  if _it[0].startswith('rp_'):\n"
            "    if len(_it) >= 10:\n"
            "      _it[9] = _ALIEN_FACS\n"
            "    elif len(_it) == 9:\n"
            "      _it.append(_ALIEN_FACS)\n"
            "    elif len(_it) == 8:\n"
            "      _it.extend([[], _ALIEN_FACS])\n"
        )
        _write(mip, mitxt)


def _m2_patch_troops(ms_dir):
    """Inject K7..K14 troops, auxiliaries, walkers, 8 kings, 32 lords, 6 roamer bosses, upgrades & strict RP gear/skin sanitization."""
    ext_path = os.path.join(ms_dir, "merged_ext_troops.py")
    ext_txt = _read(ext_path)

    # Fix mercenary horseman upgrade2 -> rp_camel_rider
    old_merc_upg = '  upgrade(troops, "rp_mercenary_horseman", "rp_tarusaur_rider")'
    new_merc_upg = '  upgrade2(troops, "rp_mercenary_horseman", "rp_tarusaur_rider", "rp_camel_rider")'
    if old_merc_upg in ext_txt:
        ext_txt = _replace_once(ext_txt, old_merc_upg, new_merc_upg, "rp_mercenary_horseman upgrade2")

    if "def apply_m2_alien_troops(" not in ext_txt:
        m2_code = r'''

# ---------------------------------------------------------------------------
# Milestone M2: K7..K14 Alien Kingdoms, 8 Kings, 32 Lords, 16 Walkers, 6 Roamer Bosses
# ---------------------------------------------------------------------------

_M2_ALIEN_MALE_F1 = 0x0000000000000001000000000000000000000000000000000000000000000000
_M2_ALIEN_MALE_F2 = 0x00000008000030037fffffff7fffffff00000000001fffff0000000000000000
_M2_ALIEN_FEM_F1  = 0x0000000600000001000000000000000000000000000000000000000000000000
_M2_ALIEN_FEM_F2  = 0x0000000b000030037fffffff7fffffff00000000001fffff0000000000000000

_M2_ALL_RP_ITEM_IDS = {v for k, v in globals().items() if k.startswith("itm_rp_") and isinstance(v, int)}


def _m2_lock_alien_male(t, seed=0, randomize=True):
  t[3] = (t[3] & ~0xF) | 2
  while len(t) <= 12:
    t.append(0)
  if randomize:
    t[11] = _k6_set_face_skin(_M2_ALIEN_MALE_F1, 0)
    t[12] = _k6_set_face_skin(_M2_ALIEN_MALE_F2, 8)
  else:
    f = _k6_set_face_skin(_M2_ALIEN_MALE_F1 | ((seed * 0x13579BDF) & 0xFFFFFFFFFFFF), seed % 9)
    t[11] = f
    t[12] = f


def _m2_lock_alien_female(t, seed=0, randomize=True):
  t[3] = (t[3] & ~0xF) | tf_female
  while len(t) <= 12:
    t.append(0)
  if randomize:
    t[11] = _k6_set_face_skin(_M2_ALIEN_FEM_F1, 6)
    t[12] = _k6_set_face_skin(_M2_ALIEN_FEM_F2, 11)
  else:
    f = _k6_set_face_skin(_M2_ALIEN_FEM_F1 | ((seed * 0x2468ACE1) & 0xFFFFFFFFFFFF), 6 + (seed % 6))
    t[11] = f
    t[12] = f


def _m2_mk(tid, name, plural, flags, fac, inv, lvl, wp_v, skl, female=False, seed=0):
  f1, f2 = (_M2_ALIEN_FEM_F1, _M2_ALIEN_FEM_F2) if female else (_M2_ALIEN_MALE_F1, _M2_ALIEN_MALE_F2)
  skin_bit = tf_female if female else 2
  t = [tid, name, plural, (flags & ~0xF) | skin_bit, 0, 0, fac, list(inv), def_attrib|level(lvl), wp_v, skl, f1, f2]
  if female:
    _m2_lock_alien_female(t, seed=seed, randomize=True)
  else:
    _m2_lock_alien_male(t, seed=seed, randomize=True)
  return t


_G_INF = tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet
_G_INFG = _G_INF|tf_guarantee_gloves
_G_RNG = _G_INF|tf_guarantee_ranged
_G_RNGG = _G_INFG|tf_guarantee_ranged
_G_CAV = tf_mounted|_G_INFG|tf_guarantee_horse

M2_SOLDIER_TROOPS = [
  # --- K7: The Dark Mech Dominion (independent rp_k1_* 10 mainline + 4 aux) ---
  _m2_mk("rp_k1_recruit", "Dark Mech Recruit", "Dark Mech Recruits", _G_INF, fac_kingdom_7,
         [itm_rp_mech_hood, itm_rp_shad_arm, itm_rp_shadboots, itm_rp_drk_mch_swrd], 5, wp_melee(70), knows_common|knows_athletics_2),
  _m2_mk("rp_k1_militia", "Dark Mech Trooper", "Dark Mech Troopers", _G_INF, fac_kingdom_7,
         [itm_rp_mech_hood, itm_rp_drk_mech_mouth, itm_rp_shad_arm, itm_rp_shadboots, itm_rp_mech_gloves, itm_rp_drk_mch_swrd], 10, wp_melee(90), knows_common|knows_ironflesh_2|knows_power_strike_2|knows_athletics_2),
  _m2_mk("rp_k1_footman", "Dark Mech Footman", "Dark Mech Footmen", _G_INFG, fac_kingdom_7,
         [itm_rp_shadohelm, itm_rp_drk_mech_mouth, itm_rp_shad_arm, itm_rp_dark_mech_noble, itm_rp_shadboots, itm_rp_mech_gloves, itm_rp_drk_mch_swrd], 15, wp_melee(110), knows_common|knows_ironflesh_3|knows_power_strike_3|knows_athletics_3),
  _m2_mk("rp_k1_infantry", "Dark Mech Exo-Infantry", "Dark Mech Exo-Infantry", _G_INFG, fac_kingdom_7,
         [itm_rp_drkmch_exohed, itm_rp_shadohelm, itm_rp_dark_mech_noble, itm_rp_black_armor, itm_rp_chain_boots, itm_rp_mech_gloves, itm_rp_drk_mch_swrd, itm_rp_drk_lrd_swrd], 20, wp_melee(130), knows_common|knows_ironflesh_4|knows_power_strike_4|knows_athletics_3),
  _m2_mk("rp_k1_sergeant", "Dark Mech Heavy Guard", "Dark Mech Heavy Guards", _G_INFG, fac_kingdom_7,
         [itm_rp_drkmch_exohed, itm_rp_visor_helm, itm_rp_black_armor, itm_rp_dark_mech_noble, itm_rp_chain_boots, itm_rp_mech_gloves, itm_rp_drk_lrd_swrd], 25, wp_melee(150), knows_common|knows_ironflesh_5|knows_power_strike_5|knows_athletics_4),
  _m2_mk("rp_k1_skirmisher", "Dark Mech Skirmisher", "Dark Mech Skirmishers", _G_RNG, fac_kingdom_7,
         [itm_rp_mech_hood, itm_rp_shad_arm, itm_rp_shadboots, itm_rp_laser_pistol_a, itm_rp_cartridges, itm_rp_cartridges, itm_rp_drk_mch_swrd], 11, wp_melee(85)|wp_firearm(110), knows_common|knows_athletics_2|knows_ironflesh_2),
  _m2_mk("rp_k1_crossbowman", "Dark Mech Rifleman", "Dark Mech Riflemen", _G_RNGG, fac_kingdom_7,
         [itm_rp_visor_helm, itm_rp_shad_arm, itm_rp_shadboots, itm_rp_mech_gloves, itm_rp_stissue_lrifle, itm_rp_cartridges, itm_rp_cartridges, itm_rp_drk_mch_swrd], 17, wp_melee(100)|wp_firearm(135), knows_common|knows_ironflesh_3|knows_power_strike_2|knows_athletics_3),
  _m2_mk("rp_k1_sharpshooter", "Dark Mech Marksman", "Dark Mech Marksmen", _G_RNGG, fac_kingdom_7,
         [itm_rp_drkmch_exohed, itm_rp_dark_mech_noble, itm_rp_chain_boots, itm_rp_mech_gloves, itm_rp_alien_rifle_a, itm_rp_cartridges, itm_rp_cartridges, itm_rp_drk_mch_swrd], 23, wp_melee(115)|wp_firearm(160), knows_common|knows_ironflesh_4|knows_power_strike_3|knows_athletics_3),
  _m2_mk("rp_k1_man_at_arms", "Dark Mech Outrider", "Dark Mech Outriders", _G_CAV, fac_kingdom_7,
         [itm_rp_shadohelm, itm_rp_dark_mech_noble, itm_rp_chain_boots, itm_rp_mech_gloves, itm_rp_robo_courser, itm_rp_drk_mch_swrd], 21, wp_melee(130), knows_common|knows_riding_4|knows_ironflesh_4|knows_power_strike_4),
  _m2_mk("rp_k1_knight", "Dark Mech Exo-Knight", "Dark Mech Exo-Knights", _G_CAV, fac_kingdom_7,
         [itm_rp_drkmch_exohed, itm_rp_black_armor, itm_rp_chain_boots, itm_rp_mech_gloves, itm_rp_drkmch_charger, itm_rp_drk_lrd_swrd], 27, wp_melee(160), knows_common|knows_riding_6|knows_ironflesh_5|knows_power_strike_5),
  _m2_mk("rp_k1_deserter", "Dark Mech Deserter", "Dark Mech Deserters", _G_INF, fac_kingdom_7,
         [itm_rp_mech_hood, itm_rp_shad_arm, itm_rp_shadboots, itm_rp_drk_mch_swrd], 12, wp_melee(95), knows_common|knows_athletics_2),
  _m2_mk("rp_k1_messenger", "Dark Mech Messenger", "Dark Mech Messengers", _G_CAV, fac_kingdom_7,
         [itm_rp_visor_helm, itm_rp_shad_arm, itm_rp_shadboots, itm_rp_mech_gloves, itm_rp_robo_courser, itm_rp_drk_mch_swrd], 18, wp_melee(110), knows_common|knows_riding_5),
  _m2_mk("rp_k1_prison_guard", "Dark Mech Prison Guard", "Dark Mech Prison Guards", _G_INFG, fac_kingdom_7,
         [itm_rp_shadohelm, itm_rp_dark_mech_noble, itm_rp_chain_boots, itm_rp_mech_gloves, itm_rp_drk_mch_swrd], 20, wp_melee(125), knows_common|knows_ironflesh_3|knows_power_strike_3),
  _m2_mk("rp_k1_castle_guard", "Dark Mech Citadel Guard", "Dark Mech Citadel Guards", _G_INFG, fac_kingdom_7,
         [itm_rp_drkmch_exohed, itm_rp_black_armor, itm_rp_chain_boots, itm_rp_mech_gloves, itm_rp_drk_lrd_swrd], 24, wp_melee(140), knows_common|knows_ironflesh_4|knows_power_strike_4),

  # --- K8..K11 Auxiliaries (deserter, messenger, prison_guard, castle_guard) ---
  _m2_mk("rp_k2_deserter", "Funguian Deserter", "Funguian Deserters", _G_INF, fac_kingdom_8,
         [itm_rp_mushroom_two, itm_rp_rep_pad_coat, itm_rp_red_fungu_boots, itm_rp_dagsord], 12, wp_melee(95), knows_common|knows_athletics_2),
  _m2_mk("rp_k2_messenger", "Funguian Messenger", "Funguian Messengers", _G_CAV, fac_kingdom_8,
         [itm_rp_mushroom_one, itm_rp_alien_brigand, itm_rp_red_fungu_boots, itm_rp_alien_gauntlets, itm_rp_steppe_horse, itm_rp_strange_sword], 18, wp_melee(110), knows_common|knows_riding_5),
  _m2_mk("rp_k2_prison_guard", "Funguian Prison Guard", "Funguian Prison Guards", _G_INFG, fac_kingdom_8,
         [itm_rp_mushroom_red_two, itm_rp_alien_brigand, itm_rp_red_fungu_boots, itm_rp_alien_gauntlets, itm_rp_strange_sword], 20, wp_melee(125), knows_common|knows_ironflesh_3|knows_power_strike_3),
  _m2_mk("rp_k2_castle_guard", "Funguian Spore Guard", "Funguian Spore Guards", _G_INFG, fac_kingdom_8,
         [itm_rp_mushroom_two_head_red, itm_rp_alien_brigand, itm_rp_red_fungu_boots, itm_rp_alien_gauntlets, itm_rp_strange_great_sword], 24, wp_melee(140), knows_common|knows_ironflesh_4|knows_power_strike_4),

  _m2_mk("rp_k3_deserter", "Ancestral Deserter", "Ancestral Deserters", _G_INF, fac_kingdom_9,
         [itm_rp_ancest_hd_a, itm_rp_ancest_war_fit, itm_rp_red_fungu_boots, itm_rp_dagsord], 12, wp_melee(95), knows_common|knows_athletics_2),
  _m2_mk("rp_k3_messenger", "Ancestral Messenger", "Ancestral Messengers", _G_CAV, fac_kingdom_9,
         [itm_rp_ancest_hd_b, itm_rp_bufwarbod, itm_rp_red_fungu_boots, itm_rp_ancest_gauntlets, itm_rp_steppe_horse, itm_rp_sword_khergit_3], 18, wp_melee(110), knows_common|knows_riding_5),
  _m2_mk("rp_k3_prison_guard", "Ancestral Prison Guard", "Ancestral Prison Guards", _G_INFG, fac_kingdom_9,
         [itm_rp_buffahed, itm_rp_bufwarbod_b, itm_rp_red_fungu_boots, itm_rp_ancest_gauntlets, itm_rp_sword_khergit_3], 20, wp_melee(125), knows_common|knows_ironflesh_3|knows_power_strike_3),
  _m2_mk("rp_k3_castle_guard", "Ancestral Totem Guard", "Ancestral Totem Guards", _G_INFG, fac_kingdom_9,
         [itm_rp_ancest_chief_hd, itm_rp_chief_armor, itm_rp_red_fungu_boots, itm_rp_ancest_gauntlets, itm_rp_sword_khergit_4], 24, wp_melee(140), knows_common|knows_ironflesh_4|knows_power_strike_4),

  _m2_mk("rp_k4_deserter", "Federation Deserter", "Federation Deserters", _G_RNG, fac_kingdom_10,
         [itm_rp_cowboy_hat_lite, itm_rp_white_envosuit, itm_rp_enviro_boots, itm_rp_laser_pistol_a, itm_rp_cartridges, itm_rp_dagsord], 12, wp_melee(95)|wp_firearm(110), knows_common|knows_athletics_2),
  _m2_mk("rp_k4_messenger", "Federation Courier", "Federation Couriers", _G_CAV, fac_kingdom_10,
         [itm_rp_space_helm, itm_rp_red_envosuit, itm_rp_enviro_boots, itm_rp_enviro_gloves, itm_rp_hk_land_cruiser, itm_rp_laser_pistol_a, itm_rp_cartridges], 18, wp_melee(110)|wp_firearm(125), knows_common|knows_riding_5),
  _m2_mk("rp_k4_prison_guard", "Federation Prison Guard", "Federation Prison Guards", _G_RNGG, fac_kingdom_10,
         [itm_rp_trop_comhelm, itm_rp_trop_comsuit, itm_rp_enviro_boots, itm_rp_enviro_gloves, itm_rp_laser_pistol_a, itm_rp_cartridges, itm_rp_dagsord], 20, wp_melee(125)|wp_firearm(135), knows_common|knows_ironflesh_3|knows_power_strike_3),
  _m2_mk("rp_k4_castle_guard", "Federation Honor Guard", "Federation Honor Guards", _G_RNGG, fac_kingdom_10,
         [itm_rp_trop_comhelm_b, itm_rp_trop_comsuit, itm_rp_enviro_boots, itm_rp_enviro_gloves, itm_rp_henry_rifle, itm_rp_cartridges, itm_rp_dagsord], 24, wp_melee(140)|wp_firearm(150), knows_common|knows_ironflesh_4|knows_power_strike_4),

  _m2_mk("rp_k5_deserter", "Termite Deserter", "Termite Deserters", _G_INF, fac_kingdom_11,
         [itm_rp_termite_a, itm_rp_termite_arm, itm_rp_termite_feet, itm_rp_dagsord], 12, wp_melee(95), knows_common|knows_athletics_2),
  _m2_mk("rp_k5_messenger", "Termite Runner", "Termite Runners", _G_CAV, fac_kingdom_11,
         [itm_rp_termite_b, itm_rp_alien_brigand, itm_rp_termite_feet, itm_rp_termite_gauntlets, itm_rp_maggot, itm_rp_dagsord], 18, wp_melee(110), knows_common|knows_riding_5),
  _m2_mk("rp_k5_prison_guard", "Termite Hive Jailer", "Termite Hive Jailers", _G_INFG, fac_kingdom_11,
         [itm_rp_termite_b, itm_rp_termite_arm_hvy, itm_rp_termite_feet, itm_rp_termite_gauntlets, itm_rp_dagsord], 20, wp_melee(125), knows_common|knows_ironflesh_3|knows_power_strike_3),
  _m2_mk("rp_k5_castle_guard", "Termite Royal Guard", "Termite Royal Guards", _G_INFG, fac_kingdom_11,
         [itm_rp_termite_c, itm_rp_termite_arm_hvy, itm_rp_termite_feet, itm_rp_termite_gauntlets, itm_rp_stissue_lrifle, itm_rp_cartridges, itm_rp_dagsord], 24, wp_melee(140)|wp_firearm(135), knows_common|knows_ironflesh_4|knows_power_strike_4),

  # --- K12: The Venusian Dominion (Plan A: 9 mainline + 4 aux) ---
  _m2_mk("rp_k12_recruit", "Venusian Acolyte", "Venusian Acolytes", _G_INF, fac_kingdom_12,
         [itm_rp_venus_head, itm_rp_aquarin_tun, itm_rp_trans_legs, itm_rp_lui_lngsword], 5, wp_melee(75), knows_common|knows_athletics_2),
  _m2_mk("rp_k12_footman", "Venusian Spore-Guard", "Venusian Spore-Guards", _G_INFG, fac_kingdom_12,
         [itm_rp_venus_helm, itm_rp_vnsfly_body, itm_rp_trans_legs, itm_rp_alien_gauntlets, itm_rp_lui_lngsword, itm_rp_lui_sword_two_handed], 12, wp_melee(100), knows_common|knows_ironflesh_2|knows_power_strike_3|knows_athletics_3),
  _m2_mk("rp_k12_infantry", "Venusian Flytrap Warrior", "Venusian Flytrap Warriors", _G_INFG, fac_kingdom_12,
         [itm_rp_vns_flytrap, itm_rp_vnsfly_body, itm_rp_jellfish_armor, itm_rp_trans_legs, itm_rp_alien_gauntlets, itm_rp_lui_sword_two_handed_b, itm_rp_vns_dth_swrd], 19, wp_melee(125), knows_common|knows_ironflesh_4|knows_power_strike_4|knows_athletics_3),
  _m2_mk("rp_k12_elite_guard", "Venusian Crystal Paladin", "Venusian Crystal Paladins", _G_INFG, fac_kingdom_12,
         [itm_rp_hadesicehelm, itm_rp_spaladknit, itm_rp_hades_blue, itm_rp_jellfish_armor, itm_rp_trans_legs, itm_rp_alien_gauntlets, itm_rp_vns_guardian_swrd, itm_rp_lui_sword_two_handed_c], 26, wp_melee(155), knows_common|knows_ironflesh_5|knows_power_strike_5|knows_athletics_4),
  _m2_mk("rp_k12_skirmisher", "Venusian Aquarian Skirmisher", "Venusian Aquarian Skirmishers", _G_RNG, fac_kingdom_12,
         [itm_rp_fishhed, itm_rp_aquarin_tun, itm_rp_trans_legs, itm_rp_alien_rifle_a, itm_rp_cartridges, itm_rp_cartridges, itm_rp_lui_lngsword], 11, wp_melee(85)|wp_firearm(115), knows_common|knows_athletics_3|knows_ironflesh_2),
  _m2_mk("rp_k12_gunner", "Venusian Abyssal Gunner", "Venusian Abyssal Gunners", _G_RNGG, fac_kingdom_12,
         [itm_rp_jellyfish, itm_rp_jellfish_armor, itm_rp_trans_legs, itm_rp_alien_gauntlets, itm_rp_alien_rifle_a, itm_rp_cartridges, itm_rp_cartridges, itm_rp_vns_dth_swrd], 18, wp_melee(105)|wp_firearm(140), knows_common|knows_ironflesh_3|knows_athletics_3),
  _m2_mk("rp_k12_sharpshooter", "Venusian Crystal Marksman", "Venusian Crystal Marksmen", _G_RNGG, fac_kingdom_12,
         [itm_rp_venus_helm, itm_rp_hades_blue, itm_rp_jellfish_armor, itm_rp_trans_legs, itm_rp_alien_gauntlets, itm_rp_alien_rifle_a, itm_rp_cartridges, itm_rp_cartridges, itm_rp_vns_guardian_swrd], 24, wp_melee(120)|wp_firearm(165), knows_common|knows_ironflesh_4|knows_athletics_4),
  _m2_mk("rp_k12_rider", "Venusian Steed Lancer", "Venusian Steed Lancers", _G_CAV, fac_kingdom_12,
         [itm_rp_venus_helm, itm_rp_vnsfly_body, itm_rp_trans_legs, itm_rp_alien_gauntlets, itm_rp_alien_horse_b, itm_rp_lui_sword_two_handed], 20, wp_melee(130), knows_common|knows_riding_4|knows_ironflesh_4|knows_power_strike_4),
  _m2_mk("rp_k12_wing_knight", "Venusian Winged Archon", "Venusian Winged Archons", _G_CAV, fac_kingdom_12,
         [itm_rp_hadesicehelm, itm_rp_spaladknit, itm_rp_hades_blue, itm_rp_jellfish_armor, itm_rp_trans_legs, itm_rp_alien_gauntlets, itm_rp_alien_horse_wingd, itm_rp_vns_guardian_swrd, itm_rp_vns_dth_swrd], 27, wp_melee(160), knows_common|knows_riding_6|knows_ironflesh_5|knows_power_strike_5),
  _m2_mk("rp_k12_deserter", "Venusian Deserter", "Venusian Deserters", _G_INF, fac_kingdom_12,
         [itm_rp_venus_head, itm_rp_aquarin_tun, itm_rp_trans_legs, itm_rp_lui_lngsword], 12, wp_melee(95), knows_common|knows_athletics_2),
  _m2_mk("rp_k12_messenger", "Venusian Herald", "Venusian Heralds", _G_CAV, fac_kingdom_12,
         [itm_rp_venus_helm, itm_rp_aquarin_tun, itm_rp_trans_legs, itm_rp_alien_gauntlets, itm_rp_alien_horse_b, itm_rp_lui_lngsword], 18, wp_melee(110), knows_common|knows_riding_5),
  _m2_mk("rp_k12_prison_guard", "Venusian Prison Guard", "Venusian Prison Guards", _G_INFG, fac_kingdom_12,
         [itm_rp_vns_flytrap, itm_rp_vnsfly_body, itm_rp_trans_legs, itm_rp_alien_gauntlets, itm_rp_vns_dth_swrd], 20, wp_melee(125), knows_common|knows_ironflesh_3|knows_power_strike_3),
  _m2_mk("rp_k12_castle_guard", "Venusian Crystal Guard", "Venusian Crystal Guards", _G_INFG, fac_kingdom_12,
         [itm_rp_hadesicehelm, itm_rp_spaladknit, itm_rp_jellfish_armor, itm_rp_trans_legs, itm_rp_alien_gauntlets, itm_rp_vns_guardian_swrd], 24, wp_melee(145), knows_common|knows_ironflesh_4|knows_power_strike_4),

  # --- K13: The Martian Syndicate (Plan B: 9 mainline + 4 aux) ---
  _m2_mk("rp_k13_recruit", "Syndicate Drifter", "Syndicate Drifters", _G_INF, fac_kingdom_13,
         [itm_rp_cowboy_tall, itm_rp_wst_trnchcot, itm_rp_cowboy_boots, itm_rp_katana_samurai01], 5, wp_melee(75), knows_common|knows_athletics_2),
  _m2_mk("rp_k13_brawler", "Syndicate Trench-Enforcer", "Syndicate Trench-Enforcers", _G_INFG, fac_kingdom_13,
         [itm_rp_hat_n_cloak, itm_rp_cowboy_tall_b, itm_rp_villantrench, itm_rp_deadgang_outfit, itm_rp_cowboy_boots, itm_rp_ninja_gloves, itm_rp_katana_samurai02, itm_rp_no_dachi_samurai01], 12, wp_melee(105), knows_common|knows_ironflesh_3|knows_power_strike_3|knows_athletics_3),
  _m2_mk("rp_k13_ronin", "Syndicate Cyber-Ninja", "Syndicate Cyber-Ninjas", _G_INFG, fac_kingdom_13,
         [itm_rp_ninja_hood, itm_rp_ninja_outfit, itm_rp_ninja_shoe, itm_rp_ninja_gloves, itm_rp_katana_samurai03, itm_rp_katana_samurai04, itm_rp_no_dachi_samurai02, itm_rp_no_dachi_samurai03], 19, wp_melee(135), knows_common|knows_ironflesh_4|knows_power_strike_4|knows_athletics_5),
  _m2_mk("rp_k13_samurai", "Syndicate Robo-Samurai", "Syndicate Robo-Samurai", _G_INFG, fac_kingdom_13,
         [itm_rp_robosamurai, itm_rp_casque_samurai01, itm_rp_armure_samurai01, itm_rp_bottes_samurai01, itm_rp_gants_samurai01, itm_rp_katana_samurai05, itm_rp_no_dachi_samurai04, itm_rp_no_dachi_samurai05], 26, wp_melee(160), knows_common|knows_ironflesh_5|knows_power_strike_5|knows_athletics_4),
  _m2_mk("rp_k13_gunslinger", "Syndicate Pistolero", "Syndicate Pistoleros", _G_RNG, fac_kingdom_13,
         [itm_rp_cowboy_tall, itm_rp_hat_n_cloak_b, itm_rp_wst_trnchcot, itm_rp_cowboy_boots, itm_rp_flintlock_pistol, itm_rp_laser_pistol_a, itm_rp_cartridges, itm_rp_cartridges, itm_rp_katana_samurai01], 11, wp_melee(85)|wp_firearm(120), knows_common|knows_athletics_3|knows_ironflesh_2),
  _m2_mk("rp_k13_shotgunner", "Syndicate Trench-Shotgunner", "Syndicate Trench-Shotgunners", _G_RNGG, fac_kingdom_13,
         [itm_rp_skelecow_head, itm_rp_villantrench, itm_rp_cowboy_boots, itm_rp_ninja_gloves, itm_rp_shotgun, itm_rp_d_barel_shot, itm_rp_cartridges, itm_rp_cartridges, itm_rp_katana_samurai02], 18, wp_melee(105)|wp_firearm(145), knows_common|knows_ironflesh_3|knows_power_strike_3|knows_athletics_3),
  _m2_mk("rp_k13_sniper", "Syndicate Deadeye Sniper", "Syndicate Deadeye Snipers", _G_RNGG, fac_kingdom_13,
         [itm_rp_hat_n_cloak_b, itm_rp_deadgang_outfit, itm_rp_cowboy_boots, itm_rp_ninja_gloves, itm_rp_sniper_rifle, itm_rp_cartridges, itm_rp_cartridges, itm_rp_katana_samurai03], 24, wp_melee(115)|wp_firearm(170), knows_common|knows_ironflesh_4|knows_athletics_4),
  _m2_mk("rp_k13_outrider", "Syndicate Ghost-Rider", "Syndicate Ghost-Riders", _G_CAV, fac_kingdom_13,
         [itm_rp_skelecow_head, itm_rp_deadgang_outfit, itm_rp_cowboy_boots, itm_rp_ninja_gloves, itm_rp_ghost_horse, itm_rp_tarus, itm_rp_shotgun, itm_rp_cartridges, itm_rp_katana_samurai04], 20, wp_melee(130)|wp_firearm(135), knows_common|knows_riding_5|knows_ironflesh_4|knows_power_strike_4),
  _m2_mk("rp_k13_cruiser", "Syndicate Cruiser Lancer", "Syndicate Cruiser Lancers", _G_CAV, fac_kingdom_13,
         [itm_rp_robosamurai, itm_rp_armure_samurai01, itm_rp_bottes_samurai01, itm_rp_gants_samurai01, itm_rp_hk_land_cruiser, itm_rp_no_dachi_samurai05, itm_rp_laser_pistol_a, itm_rp_cartridges], 27, wp_melee(160)|wp_firearm(145), knows_common|knows_riding_6|knows_ironflesh_5|knows_power_strike_5),
  _m2_mk("rp_k13_deserter", "Syndicate Deserter", "Syndicate Deserters", _G_INF, fac_kingdom_13,
         [itm_rp_cowboy_tall, itm_rp_wst_trnchcot, itm_rp_cowboy_boots, itm_rp_katana_samurai01], 12, wp_melee(95), knows_common|knows_athletics_2),
  _m2_mk("rp_k13_messenger", "Syndicate Runner", "Syndicate Runners", _G_CAV, fac_kingdom_13,
         [itm_rp_hat_n_cloak, itm_rp_wst_trnchcot, itm_rp_cowboy_boots, itm_rp_ninja_gloves, itm_rp_ghost_horse, itm_rp_laser_pistol_a, itm_rp_cartridges], 18, wp_melee(110)|wp_firearm(125), knows_common|knows_riding_5),
  _m2_mk("rp_k13_prison_guard", "Syndicate Warden", "Syndicate Wardens", _G_INFG, fac_kingdom_13,
         [itm_rp_skelecow_head, itm_rp_villantrench, itm_rp_cowboy_boots, itm_rp_ninja_gloves, itm_rp_shotgun, itm_rp_cartridges, itm_rp_katana_samurai03], 20, wp_melee(125)|wp_firearm(135), knows_common|knows_ironflesh_3|knows_power_strike_3),
  _m2_mk("rp_k13_castle_guard", "Syndicate Shogun Guard", "Syndicate Shogun Guards", _G_INFG, fac_kingdom_13,
         [itm_rp_casque_samurai01, itm_rp_armure_samurai01, itm_rp_bottes_samurai01, itm_rp_gants_samurai01, itm_rp_no_dachi_samurai05], 24, wp_melee(145), knows_common|knows_ironflesh_4|knows_power_strike_4),

  # --- K14: The Iron Shogunate (Plan C: 9 mainline + 4 aux) ---
  _m2_mk("rp_k14_recruit", "Iron Automaton Recruit", "Iron Automaton Recruits", _G_INF, fac_kingdom_14,
         [itm_rp_box_robot_head, itm_rp_robotjerk, itm_rp_hly_droid_bts, itm_rp_robohand_wep], 5, wp_melee(75), knows_common|knows_athletics_2),
  _m2_mk("rp_k14_droid", "Iron Box-Droid", "Iron Box-Droids", _G_INFG|tf_guarantee_shield, fac_kingdom_14,
         [itm_rp_box_robot_head, itm_rp_blubox_body, itm_rp_hly_droid_bts, itm_rp_hly_droid_hands, itm_rp_robohand_wep, itm_rp_robohand_def], 12, wp_melee(105), knows_common|knows_ironflesh_3|knows_power_strike_3|knows_shield_3),
  _m2_mk("rp_k14_ruster", "Iron Ruster Vanguard", "Iron Ruster Vanguards", _G_INFG|tf_guarantee_shield, fac_kingdom_14,
         [itm_rp_ruster_a, itm_rp_ruster_b, itm_rp_ruster_c, itm_rp_hly_droid_bod, itm_rp_hly_droid_bts, itm_rp_hly_droid_hands, itm_rp_robohand_wep, itm_rp_robohand_def, itm_rp_drk_lrd_swrd], 19, wp_melee(130), knows_common|knows_ironflesh_4|knows_power_strike_4|knows_shield_4),
  _m2_mk("rp_k14_juggernaut", "Iron Elephant Juggernaut", "Iron Elephant Juggernauts", _G_INFG|tf_guarantee_shield, fac_kingdom_14,
         [itm_rp_eleph_helm_a, itm_rp_eleph_helm_b, itm_rp_evilrobo_helmet_hrn, itm_rp_hly_droid_bod, itm_rp_hly_droid_bts, itm_rp_hly_droid_hands, itm_rp_drk_lrd_swrd, itm_rp_robohand_def], 26, wp_melee(160), knows_common|knows_ironflesh_6|knows_power_strike_5|knows_shield_5),
  _m2_mk("rp_k14_skirmisher", "Grey Tech-Skirmisher", "Grey Tech-Skirmishers", _G_RNG, fac_kingdom_14,
         [itm_rp_greyalien, itm_rp_robotjerk, itm_rp_enviro_boots, itm_rp_drill_rifle, itm_rp_cartridges, itm_rp_cartridges, itm_rp_robohand_wep], 11, wp_melee(85)|wp_firearm(115), knows_common|knows_athletics_2|knows_ironflesh_2),
  _m2_mk("rp_k14_driller", "Iron Drill-Trooper", "Iron Drill-Troopers", _G_RNGG, fac_kingdom_14,
         [itm_rp_evilrobo_helmet, itm_rp_blubox_body, itm_rp_hly_droid_bts, itm_rp_hly_droid_hands, itm_rp_drill_rifle, itm_rp_cartridges, itm_rp_cartridges, itm_rp_robohand_wep], 18, wp_melee(105)|wp_firearm(140), knows_common|knows_ironflesh_3|knows_power_strike_3),
  _m2_mk("rp_k14_heavy_gunner", "Iron Siege-Driller", "Iron Siege-Drillers", _G_RNGG, fac_kingdom_14,
         [itm_rp_great_helmet, itm_rp_hly_droid_bod, itm_rp_hly_droid_bts, itm_rp_hly_droid_hands, itm_rp_drill_rifle, itm_rp_cartridges, itm_rp_cartridges, itm_rp_drk_lrd_swrd], 24, wp_melee(120)|wp_firearm(165), knows_common|knows_ironflesh_4|knows_power_strike_4),
  _m2_mk("rp_k14_cavalry", "Iron Robo-Courser", "Iron Robo-Coursers", _G_CAV, fac_kingdom_14,
         [itm_rp_evilrobo_helmet, itm_rp_hly_droid_bod, itm_rp_hly_droid_bts, itm_rp_hly_droid_hands, itm_rp_robo_courser, itm_rp_blob_mount, itm_rp_maggot, itm_rp_drk_lrd_swrd], 20, wp_melee(135), knows_common|knows_riding_5|knows_ironflesh_4|knows_power_strike_4),
  _m2_mk("rp_k14_rocket_knight", "Iron Rocket-Lancer", "Iron Rocket-Lancers", _G_CAV, fac_kingdom_14,
         [itm_rp_evilrobo_helmet_hrn, itm_rp_great_helmet, itm_rp_hly_droid_bod, itm_rp_hly_droid_bts, itm_rp_hly_droid_hands, itm_rp_rocket_mnt, itm_rp_drk_lrd_swrd, itm_rp_drill_rifle, itm_rp_cartridges], 27, wp_melee(165)|wp_firearm(145), knows_common|knows_riding_6|knows_ironflesh_6|knows_power_strike_5),
  _m2_mk("rp_k14_deserter", "Iron Automaton Deserter", "Iron Automaton Deserters", _G_INF, fac_kingdom_14,
         [itm_rp_box_robot_head, itm_rp_robotjerk, itm_rp_hly_droid_bts, itm_rp_robohand_wep], 12, wp_melee(95), knows_common|knows_athletics_2),
  _m2_mk("rp_k14_messenger", "Iron Courier Droid", "Iron Courier Droids", _G_CAV, fac_kingdom_14,
         [itm_rp_greyalien, itm_rp_blubox_body, itm_rp_hly_droid_bts, itm_rp_hly_droid_hands, itm_rp_robo_courser, itm_rp_robohand_wep], 18, wp_melee(110), knows_common|knows_riding_5),
  _m2_mk("rp_k14_prison_guard", "Iron Vault Jailer", "Iron Vault Jailers", _G_INFG, fac_kingdom_14,
         [itm_rp_evilrobo_helmet, itm_rp_hly_droid_bod, itm_rp_hly_droid_bts, itm_rp_hly_droid_hands, itm_rp_robohand_wep, itm_rp_robohand_def], 20, wp_melee(125), knows_common|knows_ironflesh_4|knows_power_strike_3),
  _m2_mk("rp_k14_castle_guard", "Iron Shogunate Sentinel", "Iron Shogunate Sentinels", _G_INFG, fac_kingdom_14,
         [itm_rp_great_helmet, itm_rp_hly_droid_bod, itm_rp_hly_droid_bts, itm_rp_hly_droid_hands, itm_rp_drk_lrd_swrd], 24, wp_melee(145), knows_common|knows_ironflesh_5|knows_power_strike_4),

  # --- 16 Alien Town/Village Walkers (K7..K14 male skin=2 + female skin=1 face 6..11) ---
  _m2_mk("rp_k7_townsman", "Dark Mech Citizen", "Dark Mech Citizens", _G_INF, fac_kingdom_7, [itm_rp_mech_hood, itm_rp_shad_arm, itm_rp_shadboots], 4, wp_melee(50), knows_common, female=False, seed=71),
  _m2_mk("rp_k7_townswoman", "Dark Mech Woman", "Dark Mech Women", _G_INF, fac_kingdom_7, [itm_rp_drkmchfem_a, itm_rp_drkmch_fem_arm, itm_rp_shinyshoes], 4, wp_melee(45), knows_common, female=True, seed=72),
  _m2_mk("rp_k8_townsman", "Funguian Citizen", "Funguian Citizens", _G_INF, fac_kingdom_8, [itm_rp_mushroom_one, itm_rp_rep_pad_coat, itm_rp_red_fungu_boots], 4, wp_melee(50), knows_common, female=False, seed=81),
  _m2_mk("rp_k8_townswoman", "Funguian Woman", "Funguian Women", _G_INF, fac_kingdom_8, [itm_rp_mushroom_green, itm_rp_brwn_gwn, itm_rp_snailshoes], 4, wp_melee(45), knows_common, female=True, seed=82),
  _m2_mk("rp_k9_townsman", "Ancestral Tribesperson", "Ancestral Tribespeople", _G_INF, fac_kingdom_9, [itm_rp_ancest_hd_a, itm_rp_ancest_war_fit, itm_rp_red_fungu_boots], 4, wp_melee(50), knows_common, female=False, seed=91),
  _m2_mk("rp_k9_townswoman", "Ancestral Woman", "Ancestral Women", _G_INF, fac_kingdom_9, [itm_rp_ancest_hd_c, itm_rp_westrn_dress_a, itm_rp_snailshoes], 4, wp_melee(45), knows_common, female=True, seed=92),
  _m2_mk("rp_k10_townsman", "Federation Colonist", "Federation Colonists", _G_INF, fac_kingdom_10, [itm_rp_cowboy_hat_lite, itm_rp_white_envosuit, itm_rp_enviro_boots], 4, wp_melee(50), knows_common, female=False, seed=101),
  _m2_mk("rp_k10_townswoman", "Federation Colonist Woman", "Federation Colonist Women", _G_INF, fac_kingdom_10, [itm_rp_cowboy_hat_lite_two, itm_rp_trop_comfem, itm_rp_space_leather_fem, itm_rp_enviro_boots], 4, wp_melee(45), knows_common, female=True, seed=102),
  _m2_mk("rp_k11_townsman", "Termite Worker", "Termite Workers", _G_INF, fac_kingdom_11, [itm_rp_termite_a, itm_rp_termite_arm, itm_rp_termite_feet], 4, wp_melee(50), knows_common, female=False, seed=111),
  _m2_mk("rp_k11_townswoman", "Termite Drone-Mother", "Termite Drone-Mothers", _G_INF, fac_kingdom_11, [itm_rp_termite_a, itm_rp_brwn_gwn, itm_rp_termite_feet], 4, wp_melee(45), knows_common, female=True, seed=112),
  _m2_mk("rp_k12_townsman", "Venusian Citizen", "Venusian Citizens", _G_INF, fac_kingdom_12, [itm_rp_venus_head, itm_rp_aquarin_tun, itm_rp_trans_legs], 4, wp_melee(50), knows_common, female=False, seed=121),
  _m2_mk("rp_k12_townswoman", "Venusian Noblewoman", "Venusian Noblewomen", _G_INF, fac_kingdom_12, [itm_rp_venus_head, itm_rp_westrn_dress_b, itm_rp_shinyshoes], 4, wp_melee(45), knows_common, female=True, seed=122),
  _m2_mk("rp_k13_townsman", "Syndicate Settler", "Syndicate Settlers", _G_INF, fac_kingdom_13, [itm_rp_cowboy_tall, itm_rp_wst_trnchcot, itm_rp_cowboy_boots], 4, wp_melee(50), knows_common, female=False, seed=131),
  _m2_mk("rp_k13_townswoman", "Syndicate Woman", "Syndicate Women", _G_INF, fac_kingdom_13, [itm_rp_hat_n_cloak, itm_rp_westrn_dress_c, itm_rp_cowboy_boots], 4, wp_melee(45), knows_common, female=True, seed=132),
  _m2_mk("rp_k14_townsman", "Iron Shogunate Drone", "Iron Shogunate Drones", _G_INF, fac_kingdom_14, [itm_rp_greyalien, itm_rp_robotjerk, itm_rp_hly_droid_bts], 4, wp_melee(50), knows_common, female=False, seed=141),
  _m2_mk("rp_k14_townswoman", "Iron Shogunate Acolyte", "Iron Shogunate Acolytes", _G_INF, fac_kingdom_14, [itm_rp_grey_with_hat, itm_rp_space_leather_fem, itm_rp_shinyshoes], 4, wp_melee(45), knows_common, female=True, seed=142),

  # --- 6 Named Catastrophe Roamer Boss Elites (skin=2 + top RP gear) ---
  _m2_mk("rp_boss_golem_king", "Obsidian Golem King", "Obsidian Golem Kings", _G_CAV, fac_rp_outlaw_golems,
         [itm_rp_golem_hed, itm_rp_golem_bod, itm_rp_golem_bts, itm_rp_golem_a_hnd, itm_rp_golem_def, itm_rp_golemstones, itm_rp_golem_mnt], 32, wp_melee(210), knows_common|knows_ironflesh_7|knows_power_strike_7|knows_riding_6),
  _m2_mk("rp_boss_cactus_warlord", "Cactus Warlord", "Cactus Warlords", _G_RNGG, fac_rp_outlaw_cactus,
         [itm_rp_cactus_bandit_b, itm_rp_cow_sombre, itm_rp_poncho_c, itm_rp_reptileskin_jac, itm_rp_cowboy_boots, itm_rp_enviro_gloves, itm_rp_henry_rifle, itm_rp_cartridges, itm_rp_cartridges, itm_rp_bastard_cimitar], 30, wp_melee(185)|wp_firearm(190), knows_common|knows_ironflesh_6|knows_power_strike_6|knows_athletics_5),
  _m2_mk("rp_boss_deadman_marshall", "Deadman Marshall", "Deadman Marshalls", _G_CAV|tf_guarantee_ranged, fac_rp_outlaw_deadmen,
         [itm_rp_skelecow_head, itm_rp_deadgang_bandit_a, itm_rp_deadgang_outfit, itm_rp_cowboy_boots, itm_rp_enviro_gloves, itm_rp_ghost_horse, itm_rp_d_barel_shot, itm_rp_cartridges, itm_rp_cartridges, itm_rp_sword_khergit_4], 31, wp_melee(190)|wp_firearm(195), knows_common|knows_ironflesh_6|knows_power_strike_6|knows_riding_6),
  _m2_mk("rp_boss_aquarian_lord", "Abyssal Aquarian Lord", "Abyssal Aquarian Lords", _G_INFG|tf_guarantee_ranged, fac_rp_outlaw_aquarians,
         [itm_rp_fishhed, itm_rp_hadesicehelm, itm_rp_aquarin_tun, itm_rp_jellfish_armor, itm_rp_trans_legs, itm_rp_alien_gauntlets, itm_rp_alien_rifle_a, itm_rp_cartridges, itm_rp_cartridges, itm_rp_vns_guardian_swrd], 31, wp_melee(195)|wp_firearm(185), knows_common|knows_ironflesh_6|knows_power_strike_6|knows_athletics_5),
  _m2_mk("rp_boss_bandito_boss", "Crimson Bandito Boss", "Crimson Bandito Bosses", _G_CAV|tf_guarantee_ranged, fac_rp_outlaw_banditos,
         [itm_rp_dark_cowboy, itm_rp_alien_bandit_c, itm_rp_villantrench, itm_rp_cowboy_boots, itm_rp_enviro_gloves, itm_rp_robo_courser, itm_rp_sniper_rifle, itm_rp_cartridges, itm_rp_cartridges, itm_rp_bastard_cimitar], 31, wp_melee(190)|wp_firearm(200), knows_common|knows_ironflesh_6|knows_power_strike_6|knows_riding_6),
  _m2_mk("rp_boss_alpha_werewolf", "Crimson Alpha Werewolf", "Crimson Alpha Werewolves", _G_CAV, fac_rp_outlaw_werewolves,
         [itm_rp_wermale, itm_rp_bufskin_jak, itm_rp_reptileskin_jac, itm_rp_cowboy_boots, itm_rp_enviro_gloves, itm_rp_ghost_horse, itm_rp_drk_lrd_swrd, itm_rp_bastard_cimitar], 33, wp_melee(215), knows_common|knows_ironflesh_7|knows_power_strike_7|knows_riding_6|knows_athletics_6),
]

# 8 Alien Kings (inserted after kingdom_6_lord) + 32 Alien Lords (inserted after knight_6_20)
_M2_KING_SPECS = [
  ("kingdom_7_lord",  "Arch-Mech Overlord Malakor", "Malakor", fac_kingdom_7,
   [itm_rp_drkmch_exohed, itm_rp_black_armor, itm_rp_chain_boots, itm_rp_mech_gloves, itm_rp_drkmch_charger, itm_rp_drk_lrd_swrd, itm_rp_alien_rifle_a, itm_rp_cartridges]),
  ("kingdom_8_lord",  "Spore-King Mycelion", "Mycelion", fac_kingdom_8,
   [itm_rp_mushroom_two_head_red, itm_rp_alien_brigand, itm_rp_red_fungu_boots, itm_rp_alien_gauntlets, itm_rp_hunter, itm_rp_strange_great_sword, itm_rp_henry_rifle, itm_rp_cartridges]),
  ("kingdom_9_lord",  "Great Chief Torgun", "Torgun", fac_kingdom_9,
   [itm_rp_ancest_chief_hd, itm_rp_chief_armor, itm_rp_red_fungu_boots, itm_rp_ancest_gauntlets, itm_rp_buffalo_charger, itm_rp_sword_khergit_4, itm_rp_henry_rifle, itm_rp_cartridges]),
  ("kingdom_10_lord", "High Admiral Vance", "Vance", fac_kingdom_10,
   [itm_rp_trop_comhelm, itm_rp_trop_comsuit, itm_rp_enviro_boots, itm_rp_enviro_gloves, itm_rp_hk_land_cruiser, itm_rp_henry_rifle, itm_rp_laser_pistol_a, itm_rp_cartridges, itm_rp_dagsord]),
  ("kingdom_11_lord", "Hive-Emperor Chitinax", "Chitinax", fac_kingdom_11,
   [itm_rp_termite_c, itm_rp_termite_arm_hvy, itm_rp_termite_feet, itm_rp_termite_gauntlets, itm_rp_maggot, itm_rp_stissue_lrifle, itm_rp_cartridges, itm_rp_drk_lrd_swrd]),
  ("kingdom_12_lord", "Archon Aurelius of Venus", "Aurelius", fac_kingdom_12,
   [itm_rp_hadesicehelm, itm_rp_spaladknit, itm_rp_hades_blue, itm_rp_jellfish_armor, itm_rp_trans_legs, itm_rp_alien_gauntlets, itm_rp_alien_horse_wingd, itm_rp_vns_guardian_swrd, itm_rp_alien_rifle_a, itm_rp_cartridges]),
  ("kingdom_13_lord", "Syndicate Boss Kurogane", "Kurogane", fac_kingdom_13,
   [itm_rp_robosamurai, itm_rp_armure_samurai01, itm_rp_bottes_samurai01, itm_rp_gants_samurai01, itm_rp_hk_land_cruiser, itm_rp_no_dachi_samurai05, itm_rp_sniper_rifle, itm_rp_cartridges]),
  ("kingdom_14_lord", "Iron Shogun Megatronus", "Megatronus", fac_kingdom_14,
   [itm_rp_evilrobo_helmet_hrn, itm_rp_hly_droid_bod, itm_rp_hly_droid_bts, itm_rp_hly_droid_hands, itm_rp_rocket_mnt, itm_rp_drk_lrd_swrd, itm_rp_drill_rifle, itm_rp_cartridges]),
]

_M2_LORD_NAMES = {
  7:  ["Vexor", "Kaelen", "Dreadnought", "Nyxar"],
  8:  ["Sporix", "Blightcap", "Mykor", "Fungalor"],
  9:  ["Batu-Kahn", "Orlok", "Tauron", "Khorg"],
  10: ["Stryker", "Reyes", "Kowalski", "O'Neill"],
  11: ["Mandiblox", "Krikkit", "Carapax", "Skitterax"],
  12: ["Zephyrus", "Thalassor", "Vespera", "Crystalis"],
  13: ["Vance-Red", "Kenshin", "Deadshot", "Kuroda"],
  14: ["Tetsuo", "Bolthead", "Rusteron", "Gearsoul"],
}

_M2_LORD_FACS = {
  7: fac_kingdom_7, 8: fac_kingdom_8, 9: fac_kingdom_9, 10: fac_kingdom_10,
  11: fac_kingdom_11, 12: fac_kingdom_12, 13: fac_kingdom_13, 14: fac_kingdom_14,
}


def _m2_build_kings_and_lords():
  kings = []
  for idx, (tid, nm, pl, fac, inv) in enumerate(_M2_KING_SPECS):
    t = [tid, nm, pl, tf_hero|2, 0, 0, fac, list(inv),
         def_attrib|str_24|agi_18|int_16|cha_20|level(36), wp(240)|wp_firearm(240),
         knows_common|knows_leadership_8|knows_trainer_6|knows_ironflesh_6|knows_power_strike_6|knows_riding_6|knows_tactics_6,
         _M2_ALIEN_MALE_F1, _M2_ALIEN_MALE_F2]
    _m2_lock_alien_male(t, seed=200 + idx, randomize=False)
    kings.append(t)

  lords = []
  for k_idx, k_num in enumerate(range(7, 15)):
    base_inv = _M2_KING_SPECS[k_idx][4]
    fac = _M2_LORD_FACS[k_num]
    for j, lname in enumerate(_M2_LORD_NAMES[k_num], start=1):
      tid = f"knight_{k_num}_{j}"
      t = [tid, lname, lname, tf_hero|2, 0, 0, fac, list(base_inv),
           def_attrib|str_18|agi_15|int_14|cha_16|level(28 + j), wp(190 + j*10)|wp_firearm(190 + j*10),
           knows_common|knows_leadership_6|knows_trainer_4|knows_ironflesh_5|knows_power_strike_5|knows_riding_5|knows_tactics_4,
           _M2_ALIEN_MALE_F1, _M2_ALIEN_MALE_F2]
      _m2_lock_alien_male(t, seed=300 + k_num * 10 + j, randomize=False)
      lords.append(t)
  return kings, lords


def apply_m2_alien_troops(troops):
  # 1. Insert 8 Alien Kings right after kingdom_6_lord
  kings, lords = _m2_build_kings_and_lords()
  k6_idx = next(i for i, t in enumerate(troops) if t[0] == "kingdom_6_lord")
  troops[k6_idx + 1:k6_idx + 1] = kings

  # 2. Insert 32 Alien Lords right after knight_6_20 (before kingdom_1_pretender)
  l6_idx = next(i for i, t in enumerate(troops) if t[0] == "knight_6_20")
  troops[l6_idx + 1:l6_idx + 1] = lords

  # 3. Insert M2 soldier troops, auxiliaries, walkers, and 6 roamer bosses before town_walker_1
  tw_idx = next(i for i, t in enumerate(troops) if t[0] == "town_walker_1")
  troops[tw_idx:tw_idx] = M2_SOLDIER_TROOPS

  # 4. Sanitize reused rp_k2..k5 troops & 6 RP roamers: assign proper faction, strip all non-itm_rp_* gear, enforce skin=2 / Space Sister skin=1(6..11)
  _reused_fac = {}
  _rp_fallbacks = {
    fac_kingdom_8: [itm_rp_mushroom_two, itm_rp_alien_brigand, itm_rp_red_fungu_boots, itm_rp_alien_gauntlets, itm_rp_strange_sword],
    fac_kingdom_9: [itm_rp_ancest_hd_a, itm_rp_ancest_war_fit, itm_rp_red_fungu_boots, itm_rp_ancest_gauntlets, itm_rp_dagsord],
    fac_kingdom_10: [itm_rp_space_helm, itm_rp_trop_comsuit, itm_rp_enviro_boots, itm_rp_enviro_gloves, itm_rp_laser_pistol_a, itm_rp_cartridges],
    fac_kingdom_11: [itm_rp_termite_a, itm_rp_termite_arm, itm_rp_termite_feet, itm_rp_termite_gauntlets, itm_rp_dagsord],
  }
  _roamer_fac_map = {
    "rp_rock_golem": fac_rp_outlaw_golems,
    "rp_cactus_bandit": fac_rp_outlaw_cactus,
    "rp_deadman_bandit": fac_rp_outlaw_deadmen,
    "rp_aquarian_raider": fac_rp_outlaw_aquarians,
    "rp_saddled_bandit": fac_rp_outlaw_banditos,
    "rp_werewolf_raider": fac_rp_outlaw_werewolves,
  }
  for idx, t in enumerate(troops):
    tid = t[0]
    target_fac = None
    if tid.startswith("rp_k2_"):
      target_fac = fac_kingdom_8
    elif tid.startswith("rp_k3_"):
      target_fac = fac_kingdom_9
    elif tid.startswith("rp_k4_"):
      target_fac = fac_kingdom_10
    elif tid.startswith("rp_k5_"):
      target_fac = fac_kingdom_11
    elif tid in _roamer_fac_map:
      target_fac = _roamer_fac_map[tid]
    else:
      continue

    t[6] = target_fac
    # Strip every non-itm_rp_* item so 0 medieval helmets/armors ever remain
    rp_only = [it for it in t[7] if it in _M2_ALL_RP_ITEM_IDS]
    if target_fac in _rp_fallbacks:
      for fb in _rp_fallbacks[target_fac]:
        if fb not in rp_only:
          rp_only.append(fb)
    if tid == "rp_k2_vaegir_archer" or tid == "rp_k2_vaegir_marksman" or tid == "rp_k2_vaegir_skirmisher":
      rp_only.extend([itm_rp_trans_bow, itm_rp_arrows])
    elif tid in ("rp_k3_khergit_tribesman", "rp_k3_khergit_skirmisher", "rp_k3_khergit_horse_archer", "rp_k3_khergit_veteran_horse_archer"):
      rp_only.extend([itm_rp_rogue_bow, itm_rp_khergit_arrows])
    elif tid in ("rp_k5_rhodok_crossbowman", "rp_k5_rhodok_trained_crossbowman", "rp_k5_rhodok_veteran_crossbowman", "rp_k5_rhodok_sharpshooter"):
      rp_only.extend([itm_rp_transparent_crsbw, itm_rp_steel_bolts])
    elif tid == "rp_k4_nord_huntsman":
      rp_only.extend([itm_rp_laser_pistol_a, itm_rp_cartridges])
    elif tid == "rp_aquarian_raider":
      rp_only.extend([itm_rp_aquarin_tun, itm_rp_trans_legs, itm_rp_lui_lngsword])
    elif tid == "rp_cactus_bandit":
      rp_only.extend([itm_rp_poncho_a, itm_rp_cowboy_boots, itm_rp_flintlock_pistol, itm_rp_cartridges, itm_rp_dagsord])
    elif tid == "rp_saddled_bandit":
      rp_only.extend([itm_rp_poncho_b, itm_rp_cowboy_boots, itm_rp_dagsord])
    elif tid == "rp_deadman_bandit":
      rp_only.extend([itm_rp_deadgang_outfit, itm_rp_cowboy_boots, itm_rp_dagsord])
    t[7] = rp_only

    if tid == "rp_k4_nord_champion":
      _m2_lock_alien_female(t, seed=idx, randomize=True)
    else:
      _m2_lock_alien_male(t, seed=idx, randomize=True)

  # 5. Wire K7..K14 upgrade trees
  # K7 Dark Mech
  upgrade2(troops, "rp_k1_recruit", "rp_k1_militia", "rp_k1_skirmisher")
  upgrade(troops, "rp_k1_militia", "rp_k1_footman")
  upgrade2(troops, "rp_k1_footman", "rp_k1_infantry", "rp_k1_man_at_arms")
  upgrade(troops, "rp_k1_infantry", "rp_k1_sergeant")
  upgrade(troops, "rp_k1_man_at_arms", "rp_k1_knight")
  upgrade(troops, "rp_k1_skirmisher", "rp_k1_crossbowman")
  upgrade(troops, "rp_k1_crossbowman", "rp_k1_sharpshooter")
  # K8 Funguian
  upgrade(troops, "rp_k2_vaegir_recruit", "rp_k2_vaegir_footman")
  upgrade2(troops, "rp_k2_vaegir_footman", "rp_k2_vaegir_veteran", "rp_k2_vaegir_skirmisher")
  upgrade2(troops, "rp_k2_vaegir_veteran", "rp_k2_vaegir_infantry", "rp_k2_vaegir_horseman")
  upgrade(troops, "rp_k2_vaegir_infantry", "rp_k2_vaegir_guard")
  upgrade(troops, "rp_k2_vaegir_horseman", "rp_k2_vaegir_knight")
  upgrade(troops, "rp_k2_vaegir_skirmisher", "rp_k2_vaegir_archer")
  upgrade(troops, "rp_k2_vaegir_archer", "rp_k2_vaegir_marksman")
  # K9 Ancestral
  upgrade(troops, "rp_k3_khergit_tribesman", "rp_k3_khergit_skirmisher")
  upgrade(troops, "rp_k3_khergit_skirmisher", "rp_k3_khergit_horseman")
  upgrade2(troops, "rp_k3_khergit_horseman", "rp_k3_khergit_lancer", "rp_k3_khergit_horse_archer")
  upgrade(troops, "rp_k3_khergit_horse_archer", "rp_k3_khergit_veteran_horse_archer")
  # K10 Space Federation
  upgrade2(troops, "rp_k4_nord_recruit", "rp_k4_nord_footman", "rp_k4_nord_huntsman")
  upgrade(troops, "rp_k4_nord_footman", "rp_k4_nord_trained_footman")
  upgrade(troops, "rp_k4_nord_trained_footman", "rp_k4_nord_warrior")
  upgrade(troops, "rp_k4_nord_warrior", "rp_k4_nord_veteran")
  upgrade(troops, "rp_k4_nord_veteran", "rp_k4_nord_champion")
  upgrade(troops, "rp_k4_nord_huntsman", "rp_k4_nord_archer")
  upgrade(troops, "rp_k4_nord_archer", "rp_k4_nord_veteran_archer")
  # K11 Termite Colony
  upgrade2(troops, "rp_k5_rhodok_tribesman", "rp_k5_rhodok_spearman", "rp_k5_rhodok_crossbowman")
  upgrade(troops, "rp_k5_rhodok_spearman", "rp_k5_rhodok_trained_spearman")
  upgrade(troops, "rp_k5_rhodok_trained_spearman", "rp_k5_rhodok_veteran_spearman")
  upgrade(troops, "rp_k5_rhodok_veteran_spearman", "rp_k5_rhodok_sergeant")
  upgrade(troops, "rp_k5_rhodok_crossbowman", "rp_k5_rhodok_trained_crossbowman")
  upgrade(troops, "rp_k5_rhodok_trained_crossbowman", "rp_k5_rhodok_veteran_crossbowman")
  upgrade(troops, "rp_k5_rhodok_veteran_crossbowman", "rp_k5_rhodok_sharpshooter")
  # K12 Venusian Dominion
  upgrade2(troops, "rp_k12_recruit", "rp_k12_footman", "rp_k12_skirmisher")
  upgrade2(troops, "rp_k12_footman", "rp_k12_infantry", "rp_k12_rider")
  upgrade(troops, "rp_k12_infantry", "rp_k12_elite_guard")
  upgrade(troops, "rp_k12_rider", "rp_k12_wing_knight")
  upgrade(troops, "rp_k12_skirmisher", "rp_k12_gunner")
  upgrade(troops, "rp_k12_gunner", "rp_k12_sharpshooter")
  # K13 Martian Syndicate
  upgrade2(troops, "rp_k13_recruit", "rp_k13_brawler", "rp_k13_gunslinger")
  upgrade2(troops, "rp_k13_brawler", "rp_k13_ronin", "rp_k13_outrider")
  upgrade(troops, "rp_k13_ronin", "rp_k13_samurai")
  upgrade(troops, "rp_k13_outrider", "rp_k13_cruiser")
  upgrade(troops, "rp_k13_gunslinger", "rp_k13_shotgunner")
  upgrade(troops, "rp_k13_shotgunner", "rp_k13_sniper")
  # K14 Iron Shogunate
  upgrade2(troops, "rp_k14_recruit", "rp_k14_droid", "rp_k14_skirmisher")
  upgrade2(troops, "rp_k14_droid", "rp_k14_ruster", "rp_k14_cavalry")
  upgrade(troops, "rp_k14_ruster", "rp_k14_juggernaut")
  upgrade(troops, "rp_k14_cavalry", "rp_k14_rocket_knight")
  upgrade(troops, "rp_k14_skirmisher", "rp_k14_driller")
  upgrade(troops, "rp_k14_driller", "rp_k14_heavy_gunner")
'''
        hook = "  apply_k6_pale_sands_overhaul(troops)"
        ext_txt = _replace_once(
            ext_txt,
            hook,
            hook + "\n  # 5. Apply M2 alien kingdoms K7..K14 & 6 catastrophe roamer bosses\n  apply_m2_alien_troops(troops)",
            "merged_ext_troops apply_m2_alien_troops hook",
        )
        ext_txt = ext_txt.rstrip() + "\n" + m2_code
        _write(ext_path, ext_txt)


def _m2_patch_party_templates(ms_dir):
    path = os.path.join(ms_dir, "module_party_templates.py")
    txt = _read(path)
    if '"kingdom_7_reinforcements_a"' not in txt:
        anchor = '  ("kingdom_6_reinforcements_c", "{!}kingdom_6_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_sarranid_horseman,2,4),(trp_k6_plague_doctor,1,2),(trp_k6_crimson_lion_sister,1,2),(trp_k6_mail_sister,1,2)]),'
        k7_14_reinf = '''
  ("kingdom_7_reinforcements_a", "{!}kingdom_7_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k1_recruit,5,10),(trp_rp_k1_militia,2,4)]),
  ("kingdom_7_reinforcements_b", "{!}kingdom_7_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k1_footman,3,6),(trp_rp_k1_crossbowman,2,4)]),
  ("kingdom_7_reinforcements_c", "{!}kingdom_7_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k1_infantry,2,4),(trp_rp_k1_man_at_arms,2,3),(trp_rp_k1_knight,1,2)]),

  ("kingdom_8_reinforcements_a", "{!}kingdom_8_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k2_vaegir_recruit,5,10),(trp_rp_k2_vaegir_footman,2,4)]),
  ("kingdom_8_reinforcements_b", "{!}kingdom_8_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k2_vaegir_veteran,3,6),(trp_rp_k2_vaegir_archer,2,4)]),
  ("kingdom_8_reinforcements_c", "{!}kingdom_8_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k2_vaegir_infantry,2,4),(trp_rp_k2_vaegir_horseman,2,3),(trp_rp_k2_vaegir_knight,1,2)]),

  ("kingdom_9_reinforcements_a", "{!}kingdom_9_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k3_khergit_tribesman,5,10),(trp_rp_k3_khergit_skirmisher,2,4)]),
  ("kingdom_9_reinforcements_b", "{!}kingdom_9_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k3_khergit_horseman,3,6),(trp_rp_k3_khergit_horse_archer,2,4)]),
  ("kingdom_9_reinforcements_c", "{!}kingdom_9_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k3_khergit_lancer,2,4),(trp_rp_k3_khergit_veteran_horse_archer,2,3)]),

  ("kingdom_10_reinforcements_a", "{!}kingdom_10_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k4_nord_recruit,5,10),(trp_rp_k4_nord_footman,2,4)]),
  ("kingdom_10_reinforcements_b", "{!}kingdom_10_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k4_nord_trained_footman,3,6),(trp_rp_k4_nord_archer,2,4)]),
  ("kingdom_10_reinforcements_c", "{!}kingdom_10_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k4_nord_warrior,2,4),(trp_rp_k4_nord_veteran,1,3),(trp_rp_k4_nord_champion,1,2)]),

  ("kingdom_11_reinforcements_a", "{!}kingdom_11_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k5_rhodok_tribesman,5,10),(trp_rp_k5_rhodok_spearman,2,4)]),
  ("kingdom_11_reinforcements_b", "{!}kingdom_11_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k5_rhodok_trained_spearman,3,6),(trp_rp_k5_rhodok_crossbowman,2,4)]),
  ("kingdom_11_reinforcements_c", "{!}kingdom_11_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k5_rhodok_veteran_spearman,2,4),(trp_rp_k5_rhodok_sharpshooter,1,3),(trp_rp_k5_rhodok_sergeant,1,2)]),

  ("kingdom_12_reinforcements_a", "{!}kingdom_12_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k12_recruit,5,10),(trp_rp_k12_footman,2,4)]),
  ("kingdom_12_reinforcements_b", "{!}kingdom_12_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k12_infantry,3,5),(trp_rp_k12_gunner,2,4)]),
  ("kingdom_12_reinforcements_c", "{!}kingdom_12_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k12_rider,2,4),(trp_rp_k12_elite_guard,1,3),(trp_rp_k12_wing_knight,1,2)]),

  ("kingdom_13_reinforcements_a", "{!}kingdom_13_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k13_recruit,5,10),(trp_rp_k13_brawler,2,4)]),
  ("kingdom_13_reinforcements_b", "{!}kingdom_13_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k13_ronin,3,5),(trp_rp_k13_shotgunner,2,4)]),
  ("kingdom_13_reinforcements_c", "{!}kingdom_13_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k13_outrider,2,4),(trp_rp_k13_samurai,1,3),(trp_rp_k13_cruiser,1,2)]),

  ("kingdom_14_reinforcements_a", "{!}kingdom_14_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k14_recruit,5,10),(trp_rp_k14_droid,2,4)]),
  ("kingdom_14_reinforcements_b", "{!}kingdom_14_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k14_ruster,3,5),(trp_rp_k14_driller,2,4)]),
  ("kingdom_14_reinforcements_c", "{!}kingdom_14_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k14_cavalry,2,4),(trp_rp_k14_juggernaut,1,3),(trp_rp_k14_rocket_knight,1,2)]),'''
        txt = _replace_once(txt, anchor, anchor + k7_14_reinf, "party_templates kingdom_7..14_reinforcements")

    if '"rp_rock_golems"' not in txt:
        roamer_pts = '''
  # Milestone M2: 6 independent RP catastrophe roamer party templates (0 spawns at game start)
  ("rp_rock_golems", "Obsidian Golem Brood", icon_axeman|carries_goods(2), 0, fac_rp_outlaw_golems, bandit_personality, [(trp_rp_boss_golem_king,1,1),(trp_rp_rock_golem,8,20)]),
  ("rp_cactus_bandits", "Cactus Wastelanders", icon_axeman|carries_goods(2), 0, fac_rp_outlaw_cactus, bandit_personality, [(trp_rp_boss_cactus_warlord,1,1),(trp_rp_cactus_bandit,10,24)]),
  ("rp_deadman_bandits", "Deadman Outlaws", icon_khergit_horseman_b|carries_goods(2), 0, fac_rp_outlaw_deadmen, bandit_personality, [(trp_rp_boss_deadman_marshall,1,1),(trp_rp_deadman_bandit,10,22)]),
  ("rp_aquarian_raiders", "Abyssal Aquarians", icon_axeman|carries_goods(2), 0, fac_rp_outlaw_aquarians, bandit_personality, [(trp_rp_boss_aquarian_lord,1,1),(trp_rp_aquarian_raider,10,24)]),
  ("rp_saddled_bandits", "Crimson Banditos", icon_khergit_horseman_b|carries_goods(2), 0, fac_rp_outlaw_banditos, bandit_personality, [(trp_rp_boss_bandito_boss,1,1),(trp_rp_saddled_bandit,10,24)]),
  ("rp_werewolf_pack", "Crimson Werewolf Pack", icon_khergit_horseman_b|carries_goods(2), 0, fac_rp_outlaw_werewolves, bandit_personality, [(trp_rp_boss_alpha_werewolf,1,1),(trp_rp_werewolf_raider,8,18)]),
]
'''
        idx = txt.rfind("]")
        assert idx != -1
        txt = txt[:idx] + roamer_pts
    _write(path, txt)


def _m2_patch_scripts(ms_dir):
    sp = os.path.join(ms_dir, "module_scripts.py")
    txt = _read(sp)

    # 1. Mark fac_kingdom_7..14 dormant (sfs_inactive + slot_faction_is_invader=1) at very top of game_start
    gs_anchor = '      (faction_set_slot, "fac_player_supporters_faction", slot_faction_state, sfs_inactive),'
    gs_dormant = gs_anchor + '''
      # Milestone M2: K7..K14 alien kingdoms start dormant (sfs_inactive, 0 fiefs, 0 parties)
      (try_for_range, ":inv_fac", "fac_kingdom_7", "fac_kingdoms_end"),
        (faction_set_slot, ":inv_fac", slot_faction_state, sfs_inactive),
        (faction_set_slot, ":inv_fac", slot_faction_is_invader, 1),
        (faction_set_slot, ":inv_fac", slot_faction_cataclysm_active, 0),
      (try_end),'''
    txt = _replace_once(txt, gs_anchor, gs_dormant, "game_start K7..K14 dormant init")

    # 2. Cultures 7..14 tier_1..5_troop & walkers
    c6_tier_anchor = '      (faction_set_slot, "fac_culture_6", slot_faction_tier_5_troop, "trp_sarranid_mamluke"),'
    c7_14_tiers = '''
      (faction_set_slot, "fac_culture_7", slot_faction_tier_1_troop, "trp_rp_k1_recruit"),
      (faction_set_slot, "fac_culture_7", slot_faction_tier_2_troop, "trp_rp_k1_militia"),
      (faction_set_slot, "fac_culture_7", slot_faction_tier_3_troop, "trp_rp_k1_footman"),
      (faction_set_slot, "fac_culture_7", slot_faction_tier_4_troop, "trp_rp_k1_infantry"),
      (faction_set_slot, "fac_culture_7", slot_faction_tier_5_troop, "trp_rp_k1_knight"),

      (faction_set_slot, "fac_culture_8", slot_faction_tier_1_troop, "trp_rp_k2_vaegir_recruit"),
      (faction_set_slot, "fac_culture_8", slot_faction_tier_2_troop, "trp_rp_k2_vaegir_footman"),
      (faction_set_slot, "fac_culture_8", slot_faction_tier_3_troop, "trp_rp_k2_vaegir_veteran"),
      (faction_set_slot, "fac_culture_8", slot_faction_tier_4_troop, "trp_rp_k2_vaegir_infantry"),
      (faction_set_slot, "fac_culture_8", slot_faction_tier_5_troop, "trp_rp_k2_vaegir_knight"),

      (faction_set_slot, "fac_culture_9", slot_faction_tier_1_troop, "trp_rp_k3_khergit_tribesman"),
      (faction_set_slot, "fac_culture_9", slot_faction_tier_2_troop, "trp_rp_k3_khergit_skirmisher"),
      (faction_set_slot, "fac_culture_9", slot_faction_tier_3_troop, "trp_rp_k3_khergit_horseman"),
      (faction_set_slot, "fac_culture_9", slot_faction_tier_4_troop, "trp_rp_k3_khergit_horse_archer"),
      (faction_set_slot, "fac_culture_9", slot_faction_tier_5_troop, "trp_rp_k3_khergit_lancer"),

      (faction_set_slot, "fac_culture_10", slot_faction_tier_1_troop, "trp_rp_k4_nord_recruit"),
      (faction_set_slot, "fac_culture_10", slot_faction_tier_2_troop, "trp_rp_k4_nord_footman"),
      (faction_set_slot, "fac_culture_10", slot_faction_tier_3_troop, "trp_rp_k4_nord_trained_footman"),
      (faction_set_slot, "fac_culture_10", slot_faction_tier_4_troop, "trp_rp_k4_nord_warrior"),
      (faction_set_slot, "fac_culture_10", slot_faction_tier_5_troop, "trp_rp_k4_nord_champion"),

      (faction_set_slot, "fac_culture_11", slot_faction_tier_1_troop, "trp_rp_k5_rhodok_tribesman"),
      (faction_set_slot, "fac_culture_11", slot_faction_tier_2_troop, "trp_rp_k5_rhodok_spearman"),
      (faction_set_slot, "fac_culture_11", slot_faction_tier_3_troop, "trp_rp_k5_rhodok_trained_spearman"),
      (faction_set_slot, "fac_culture_11", slot_faction_tier_4_troop, "trp_rp_k5_rhodok_veteran_spearman"),
      (faction_set_slot, "fac_culture_11", slot_faction_tier_5_troop, "trp_rp_k5_rhodok_sergeant"),

      (faction_set_slot, "fac_culture_12", slot_faction_tier_1_troop, "trp_rp_k12_recruit"),
      (faction_set_slot, "fac_culture_12", slot_faction_tier_2_troop, "trp_rp_k12_footman"),
      (faction_set_slot, "fac_culture_12", slot_faction_tier_3_troop, "trp_rp_k12_infantry"),
      (faction_set_slot, "fac_culture_12", slot_faction_tier_4_troop, "trp_rp_k12_rider"),
      (faction_set_slot, "fac_culture_12", slot_faction_tier_5_troop, "trp_rp_k12_wing_knight"),

      (faction_set_slot, "fac_culture_13", slot_faction_tier_1_troop, "trp_rp_k13_recruit"),
      (faction_set_slot, "fac_culture_13", slot_faction_tier_2_troop, "trp_rp_k13_brawler"),
      (faction_set_slot, "fac_culture_13", slot_faction_tier_3_troop, "trp_rp_k13_ronin"),
      (faction_set_slot, "fac_culture_13", slot_faction_tier_4_troop, "trp_rp_k13_outrider"),
      (faction_set_slot, "fac_culture_13", slot_faction_tier_5_troop, "trp_rp_k13_samurai"),

      (faction_set_slot, "fac_culture_14", slot_faction_tier_1_troop, "trp_rp_k14_recruit"),
      (faction_set_slot, "fac_culture_14", slot_faction_tier_2_troop, "trp_rp_k14_droid"),
      (faction_set_slot, "fac_culture_14", slot_faction_tier_3_troop, "trp_rp_k14_ruster"),
      (faction_set_slot, "fac_culture_14", slot_faction_tier_4_troop, "trp_rp_k14_cavalry"),
      (faction_set_slot, "fac_culture_14", slot_faction_tier_5_troop, "trp_rp_k14_rocket_knight"),'''
    txt = _replace_once(txt, c6_tier_anchor, c6_tier_anchor + c7_14_tiers, "game_start culture_7..14 tiers")

    c6_walk_anchor = '      (faction_set_slot, "fac_culture_6", slot_faction_town_spy_female_troop, "trp_spy_walker_2"),'
    c7_14_walkers = "\n" + "\n".join(
        f'      (faction_set_slot, "fac_culture_{k}", slot_faction_town_walker_male_troop, "trp_rp_k{k}_townsman"),\n'
        f'      (faction_set_slot, "fac_culture_{k}", slot_faction_town_walker_female_troop, "trp_rp_k{k}_townswoman"),\n'
        f'      (faction_set_slot, "fac_culture_{k}", slot_faction_village_walker_male_troop, "trp_rp_k{k}_townsman"),\n'
        f'      (faction_set_slot, "fac_culture_{k}", slot_faction_village_walker_female_troop, "trp_rp_k{k}_townswoman"),\n'
        f'      (faction_set_slot, "fac_culture_{k}", slot_faction_town_spy_male_troop, "trp_rp_k{k}_townsman"),\n'
        f'      (faction_set_slot, "fac_culture_{k}", slot_faction_town_spy_female_troop, "trp_rp_k{k}_townswoman"),'
        for k in range(7, 15)
    )
    txt = _replace_once(txt, c6_walk_anchor, c6_walk_anchor + c7_14_walkers, "game_start culture_7..14 walkers")

    # 3. Factions 7..14 culture & leader
    k6_fac_anchor = (
        '      (faction_set_slot, "fac_kingdom_6",  slot_faction_culture, "fac_culture_6"),\n'
        '      (faction_set_slot, "fac_kingdom_6",  slot_faction_leader, "trp_kingdom_6_lord"),\n'
        '\t  (troop_set_slot, "trp_kingdom_6_lord", slot_troop_renown, 1200),'
    )
    k7_14_fac_lines = "\n" + "\n".join(
        f'      (faction_set_slot, "fac_kingdom_{k}",  slot_faction_culture, "fac_culture_{k}"),\n'
        f'      (faction_set_slot, "fac_kingdom_{k}",  slot_faction_leader, "trp_kingdom_{k}_lord"),\n'
        f'      (troop_set_slot, "trp_kingdom_{k}_lord", slot_troop_renown, 1200),'
        for k in range(7, 15)
    )
    txt = _replace_once(txt, k6_fac_anchor, k6_fac_anchor + k7_14_fac_lines, "game_start kingdom_7..14 culture/leader")

    # 4. P0 Banner protection: 8 king banners + 32 alien lords reuse king banner (0 pool consumed)
    k_banners_block = (
        '\n      (faction_set_slot, "fac_kingdom_7", slot_faction_banner, "mesh_banner_g07"),\n'
        '      (faction_set_slot, "fac_kingdom_8", slot_faction_banner, "mesh_banner_g08"),\n'
        '      (faction_set_slot, "fac_kingdom_9", slot_faction_banner, "mesh_banner_g09"),\n'
        '      (faction_set_slot, "fac_kingdom_10", slot_faction_banner, "mesh_banner_g10"),\n'
        '      (faction_set_slot, "fac_kingdom_11", slot_faction_banner, "mesh_banner_f18"),\n'
        '      (faction_set_slot, "fac_kingdom_12", slot_faction_banner, "mesh_banner_f19"),\n'
        '      (faction_set_slot, "fac_kingdom_13", slot_faction_banner, "mesh_banner_f20"),\n'
        '      (faction_set_slot, "fac_kingdom_14", slot_faction_banner, "mesh_banner_f21"),'
    )
    b6_anchor = '      (faction_set_slot, "fac_kingdom_6", slot_faction_banner, "mesh_banner_kingdom_e"),'
    assert txt.count(b6_anchor) >= 2, "Expected 2 occurrences of fac_kingdom_6 slot_faction_banner"
    txt = txt.replace(b6_anchor, b6_anchor + k_banners_block)

    lord_banner_anchor = (
        '        (else_try),\n'
        '          (eq, ":kingdom_hero_faction", "fac_kingdom_6"), #Sarranid Sultanate\n'
        '          (store_add, ":kingdom_6_banners_begin", banner_scene_props_begin, sarranid_banners_begin_offset),\n'
        '          (store_add, ":banner_id", ":kingdom_6_banners_begin", ":num_sarranid_lords_assigned"),\n'
        '          (troop_set_slot, ":kingdom_hero", slot_troop_banner_scene_prop, ":banner_id"),\n'
        '          (val_add, ":num_sarranid_lords_assigned", 1),'
    )
    alien_lord_banner = lord_banner_anchor + '''
        (else_try),
          (is_between, ":kingdom_hero_faction", "fac_kingdom_7", "fac_kingdoms_end"), #Alien lords reuse king banner (0 pool consumed)
          (faction_get_slot, ":banner_id", ":kingdom_hero_faction", slot_faction_banner),
          (val_sub, ":banner_id", banner_meshes_begin),
          (val_add, ":banner_id", banner_scene_props_begin),
          (troop_set_slot, ":kingdom_hero", slot_troop_banner_scene_prop, ":banner_id"),'''
    txt = _replace_once(txt, lord_banner_anchor, alien_lord_banner, "game_start alien lords banner reuse")

    # 5. Guard evaluate_realm_stability, love interests, notes, adjectives, and 6-roamer diplomacy in game_start
    txt = _replace_once(
        txt,
        '\t  (try_for_range, ":kingdom", kingdoms_begin, kingdoms_end),\n\t\t(call_script, "script_evaluate_realm_stability", ":kingdom"),',
        '\t  (try_for_range, ":kingdom", kingdoms_begin, kingdoms_end),\n\t\t(faction_slot_eq, ":kingdom", slot_faction_state, sfs_active),\n\t\t(call_script, "script_evaluate_realm_stability", ":kingdom"),',
        "game_start evaluate_realm_stability active check",
    )
    txt = _replace_once(
        txt,
        '\t  (try_for_range, ":cur_troop", lords_begin, lords_end),\n\t    (troop_slot_eq, ":cur_troop", slot_troop_spouse, -1),',
        '\t  (try_for_range, ":cur_troop", lords_begin, lords_end),\n\t    (store_troop_faction, ":cur_lord_fac", ":cur_troop"),\n\t    (neg|faction_slot_eq, ":cur_lord_fac", slot_faction_is_invader, 1),\n\t    (troop_slot_eq, ":cur_troop", slot_troop_spouse, -1),',
        "game_start skip alien love interests",
    )

    adj6_anchor = '\t  (faction_set_slot, "fac_kingdom_6", slot_faction_adjective, "str_kingdom_6_adjective"),'
    adj7_14 = "\n" + "\n".join(
        f'\t  (faction_set_slot, "fac_kingdom_{k}", slot_faction_adjective, "str_kingdom_{k}_adjective"),'
        for k in range(7, 15)
    )
    roamer_diplo = '''
      # Milestone M2: Fixed diplomacy matrix for 6 independent RP catastrophe roamers
      (try_for_range, ":r_fac", "fac_rp_outlaw_golems", "fac_rp_outlaws_end"),
        (try_for_range, ":a_fac", "fac_kingdom_7", "fac_kingdoms_end"),
          (call_script, "script_set_relation", ":r_fac", ":a_fac", 50),
        (try_end),
        (try_for_range, ":r_fac2", "fac_rp_outlaw_golems", "fac_rp_outlaws_end"),
          (neq, ":r_fac", ":r_fac2"),
          (call_script, "script_set_relation", ":r_fac", ":r_fac2", 30),
        (try_end),
        (try_for_range, ":h_fac", "fac_kingdom_1", "fac_kingdom_7"),
          (call_script, "script_set_relation", ":r_fac", ":h_fac", -100),
        (try_end),
        (call_script, "script_set_relation", ":r_fac", "fac_player_faction", -100),
        (call_script, "script_set_relation", ":r_fac", "fac_player_supporters_faction", -100),
        (call_script, "script_set_relation", ":r_fac", "fac_commoners", -100),
        (call_script, "script_set_relation", ":r_fac", "fac_merchants", -100),
        (call_script, "script_set_relation", ":r_fac", "fac_manhunters", -100),
      (try_end),'''
    # Use direct (set_relation, ...) since script_set_relation does not exist in native!
    roamer_diplo = roamer_diplo.replace('(call_script, "script_set_relation",', '(set_relation,')
    txt = _replace_once(txt, adj6_anchor, adj6_anchor + adj7_14 + roamer_diplo, "game_start adjectives & roamer diplomacy")

    # Hide dormant K7..K14 faction notes & king/lord notes at game start
    note_anchor = (
        '      (try_for_range, ":faction_no", npc_kingdoms_begin, npc_kingdoms_end),\n'
        '        (faction_set_note_available, ":faction_no", 1),\n'
        '      (try_end),'
    )
    note_new = (
        '      (try_for_range, ":faction_no", npc_kingdoms_begin, npc_kingdoms_end),\n'
        '        (try_begin),\n'
        '          (faction_slot_eq, ":faction_no", slot_faction_state, sfs_inactive),\n'
        '          (faction_set_note_available, ":faction_no", 0),\n'
        '        (else_try),\n'
        '          (faction_set_note_available, ":faction_no", 1),\n'
        '        (try_end),\n'
        '      (try_end),'
    )
    txt = _replace_once(txt, note_anchor, note_new, "game_start hide dormant K7..K14 faction notes")

    # 6. P0 Lady overflow protection in initialize_aristocracy
    aristo_anchor = (
        '\t  (try_for_range, ":cur_troop", lords_begin, lords_end),  \n'
        '\t\t(troop_set_slot, ":cur_troop", slot_troop_occupation, slto_kingdom_hero),'
    )
    aristo_new = (
        '\t  (try_for_range, ":cur_troop", lords_begin, lords_end),  \n'
        '\t\t(troop_set_slot, ":cur_troop", slot_troop_occupation, slto_kingdom_hero),\n'
        '\t\t(store_troop_faction, ":aristo_fac", ":cur_troop"),\n'
        '\t\t(try_begin),\n'
        '\t\t\t(is_between, ":aristo_fac", "fac_kingdom_7", "fac_kingdoms_end"),\n'
        '\t\t\t(store_random_in_range, ":age", 34, 52),\n'
        '\t\t\t(store_random_in_range, ":reputation", 1, 8),\n'
        '\t\t\t(troop_set_slot, ":cur_troop", slot_lord_reputation_type, ":reputation"),\n'
        '\t\t\t(call_script, "script_init_troop_age", ":cur_troop", ":age"),\n'
        '\t\t(else_try),'
    )
    txt = _replace_once(txt, aristo_anchor, aristo_new, "initialize_aristocracy alien skip start")

    aristo_end_anchor = (
        '        (troop_set_slot, ":cur_troop", slot_lord_reputation_type, ":reputation"),\n\n'
        '\t\t(call_script, "script_init_troop_age", ":cur_troop", ":age"),\n'
        '\t  (try_end),'
    )
    aristo_end_new = (
        '        (troop_set_slot, ":cur_troop", slot_lord_reputation_type, ":reputation"),\n\n'
        '\t\t(call_script, "script_init_troop_age", ":cur_troop", ":age"),\n'
        '\t\t(try_end),\n'
        '\t  (try_end),'
    )
    txt = _replace_once(txt, aristo_end_anchor, aristo_end_new, "initialize_aristocracy alien skip end")

    # 7. initialize_faction_troop_types for fac_culture_7..14
    ift_anchor = (
        '          (faction_set_slot, ":faction_no",  slot_faction_reinforcements_c, "pt_kingdom_6_reinforcements_c"),\n'
        '        (try_end),'
    )
    ift_k7_14_specs = [
        (7, "rp_k1_deserter", "rp_k1_sergeant", "rp_k1_messenger", "rp_k1_prison_guard", "rp_k1_castle_guard"),
        (8, "rp_k2_deserter", "rp_k2_vaegir_guard", "rp_k2_messenger", "rp_k2_prison_guard", "rp_k2_castle_guard"),
        (9, "rp_k3_deserter", "rp_k3_khergit_lancer", "rp_k3_messenger", "rp_k3_prison_guard", "rp_k3_castle_guard"),
        (10, "rp_k4_deserter", "rp_k4_nord_veteran", "rp_k4_messenger", "rp_k4_prison_guard", "rp_k4_castle_guard"),
        (11, "rp_k5_deserter", "rp_k5_rhodok_sergeant", "rp_k5_messenger", "rp_k5_prison_guard", "rp_k5_castle_guard"),
        (12, "rp_k12_deserter", "rp_k12_elite_guard", "rp_k12_messenger", "rp_k12_prison_guard", "rp_k12_castle_guard"),
        (13, "rp_k13_deserter", "rp_k13_samurai", "rp_k13_messenger", "rp_k13_prison_guard", "rp_k13_castle_guard"),
        (14, "rp_k14_deserter", "rp_k14_juggernaut", "rp_k14_messenger", "rp_k14_prison_guard", "rp_k14_castle_guard"),
    ]
    ift_add = "\n".join(
        f'        (else_try),\n'
        f'          (faction_slot_eq, ":faction_no", slot_faction_culture, "fac_culture_{k}"),\n'
        f'          (faction_set_slot, ":faction_no", slot_faction_deserter_troop, "trp_{des}"),\n'
        f'          (faction_set_slot, ":faction_no", slot_faction_guard_troop, "trp_{grd}"),\n'
        f'          (faction_set_slot, ":faction_no", slot_faction_messenger_troop, "trp_{msg}"),\n'
        f'          (faction_set_slot, ":faction_no", slot_faction_prison_guard_troop, "trp_{pg}"),\n'
        f'          (faction_set_slot, ":faction_no", slot_faction_castle_guard_troop, "trp_{cg}"),\n'
        f'          (faction_set_slot, ":faction_no", slot_faction_reinforcements_a, "pt_kingdom_{k}_reinforcements_a"),\n'
        f'          (faction_set_slot, ":faction_no", slot_faction_reinforcements_b, "pt_kingdom_{k}_reinforcements_b"),\n'
        f'          (faction_set_slot, ":faction_no", slot_faction_reinforcements_c, "pt_kingdom_{k}_reinforcements_c"),'
        for k, des, grd, msg, pg, cg in ift_k7_14_specs
    )
    ift_new = (
        '          (faction_set_slot, ":faction_no",  slot_faction_reinforcements_c, "pt_kingdom_6_reinforcements_c"),\n'
        + ift_add
        + '\n        (try_end),'
    )
    txt = _replace_once(txt, ift_anchor, ift_new, "initialize_faction_troop_types K7..K14")

    # 8. game_quick_start: K7..K14 custom battle troop tiers
    qb6_anchor = '      (faction_set_slot, "fac_kingdom_6", slot_faction_quick_battle_tier_2_cavalry, "trp_sarranid_mamluke"),'
    qb_k7_14 = [
        (7, "rp_k1_footman", "rp_k1_sergeant", "rp_k1_crossbowman", "rp_k1_sharpshooter", "rp_k1_man_at_arms", "rp_k1_knight"),
        (8, "rp_k2_vaegir_infantry", "rp_k2_vaegir_guard", "rp_k2_vaegir_archer", "rp_k2_vaegir_marksman", "rp_k2_vaegir_horseman", "rp_k2_vaegir_knight"),
        (9, "rp_k3_khergit_skirmisher", "rp_k3_khergit_horseman", "rp_k3_khergit_horse_archer", "rp_k3_khergit_veteran_horse_archer", "rp_k3_khergit_horseman", "rp_k3_khergit_lancer"),
        (10, "rp_k4_nord_warrior", "rp_k4_nord_champion", "rp_k4_nord_archer", "rp_k4_nord_veteran_archer", "rp_k4_nord_trained_footman", "rp_k4_nord_veteran"),
        (11, "rp_k5_rhodok_veteran_spearman", "rp_k5_rhodok_sergeant", "rp_k5_rhodok_veteran_crossbowman", "rp_k5_rhodok_sharpshooter", "rp_k5_rhodok_trained_spearman", "rp_k5_rhodok_sergeant"),
        (12, "rp_k12_infantry", "rp_k12_elite_guard", "rp_k12_gunner", "rp_k12_sharpshooter", "rp_k12_rider", "rp_k12_wing_knight"),
        (13, "rp_k13_ronin", "rp_k13_samurai", "rp_k13_shotgunner", "rp_k13_sniper", "rp_k13_outrider", "rp_k13_cruiser"),
        (14, "rp_k14_ruster", "rp_k14_juggernaut", "rp_k14_driller", "rp_k14_heavy_gunner", "rp_k14_cavalry", "rp_k14_rocket_knight"),
    ]
    qb_add = "\n" + "\n".join(
        f'      (faction_set_slot, "fac_kingdom_{k}", slot_faction_quick_battle_tier_1_infantry, "trp_{i1}"),\n'
        f'      (faction_set_slot, "fac_kingdom_{k}", slot_faction_quick_battle_tier_2_infantry, "trp_{i2}"),\n'
        f'      (faction_set_slot, "fac_kingdom_{k}", slot_faction_quick_battle_tier_1_archer, "trp_{a1}"),\n'
        f'      (faction_set_slot, "fac_kingdom_{k}", slot_faction_quick_battle_tier_2_archer, "trp_{a2}"),\n'
        f'      (faction_set_slot, "fac_kingdom_{k}", slot_faction_quick_battle_tier_1_cavalry, "trp_{c1}"),\n'
        f'      (faction_set_slot, "fac_kingdom_{k}", slot_faction_quick_battle_tier_2_cavalry, "trp_{c2}"),'
        for k, i1, i2, a1, a2, c1, c2 in qb_k7_14
    )
    txt = _replace_once(txt, qb6_anchor, qb6_anchor + qb_add, "game_quick_start K7..K14 troops")

    _write(sp, txt)


def _m2_patch_presentations(ms_dir):
    pp = os.path.join(ms_dir, "module_presentations.py")
    txt = _read(pp)

    # 1. Custom Battle Designer enemy preview for K7..K14
    cb_anchor = (
        '      (else_try),\n'
        '        (eq, "$g_quick_battle_team_2_faction", "fac_kingdom_6"),\n'
        '        (assign, ":cur_troop", "trp_sarranid_mamluke"),'
    )
    cb_k7_14 = [
        (7, "trp_rp_k1_knight"),
        (8, "trp_rp_k2_vaegir_knight"),
        (9, "trp_rp_k3_khergit_lancer"),
        (10, "trp_rp_k4_nord_champion"),
        (11, "trp_rp_k5_rhodok_sergeant"),
        (12, "trp_rp_k12_wing_knight"),
        (13, "trp_rp_k13_samurai"),
        (14, "trp_rp_k14_rocket_knight"),
    ]
    cb_add = "\n" + "\n".join(
        f'      (else_try),\n'
        f'        (eq, "$g_quick_battle_team_2_faction", "fac_kingdom_{k}"),\n'
        f'        (assign, ":cur_troop", "{trp}"),'
        for k, trp in cb_k7_14
    )
    txt = _replace_once(txt, cb_anchor, cb_anchor + cb_add, "game_custom_battle_designer K7..K14 preview")

    # 2. Expand multiplayer_show_factions_list scrollable container height for 14 kingdoms
    old_fl = (
        '      (position_set_x, pos1, 285),\n'
        '      (position_set_y, pos1, 125),\n'
        '      (overlay_set_position, "$g_presentation_obj_show_factions_list_menu_container", pos1),\n'
        '      (position_set_x, pos1, 405),\n'
        '      (position_set_y, pos1, 500),\n'
        '      (overlay_set_area_size, "$g_presentation_obj_show_factions_list_menu_container", pos1),'
    )
    new_fl = (
        '      (position_set_x, pos1, 285),\n'
        '      (position_set_y, pos1, 85),\n'
        '      (overlay_set_position, "$g_presentation_obj_show_factions_list_menu_container", pos1),\n'
        '      (position_set_x, pos1, 405),\n'
        '      (position_set_y, pos1, 600),\n'
        '      (overlay_set_area_size, "$g_presentation_obj_show_factions_list_menu_container", pos1),'
    )
    if old_fl in txt:
        txt = _replace_once(txt, old_fl, new_fl, "multiplayer_show_factions_list height for 14 kingdoms")

    # 3. Add scrollable 14-kingdom faction_relations_report presentation with dynamic row layout height
    if '"faction_relations_report"' not in txt:
        fr_prsnt = '''
  # Milestone M2: 14-kingdom dynamic scrollable Faction Relations Report presentation
  ("faction_relations_report", 0, mesh_load_window, [
    (ti_on_presentation_load,
     [(set_fixed_point_multiplier, 1000),
      (create_text_overlay, reg0, "@Faction Relations Report", tf_center_justify),
      (position_set_x, pos1, 500),
      (position_set_y, pos1, 680),
      (overlay_set_position, reg0, pos1),

      (str_clear, s0),
      (create_text_overlay, "$g_presentation_obj_show_factions_list_menu_container", s0, tf_scrollable),
      (position_set_x, pos1, 120),
      (position_set_y, pos1, 90),
      (overlay_set_position, "$g_presentation_obj_show_factions_list_menu_container", pos1),
      (position_set_x, pos1, 760),
      (position_set_y, pos1, 560),
      (overlay_set_area_size, "$g_presentation_obj_show_factions_list_menu_container", pos1),
      (set_container_overlay, "$g_presentation_obj_show_factions_list_menu_container"),

      (assign, ":num_rows", 0),
      (try_for_range, ":cur_k", npc_kingdoms_begin, npc_kingdoms_end),
        (faction_slot_eq, ":cur_k", slot_faction_state, sfs_active),
        (val_add, ":num_rows", 1),
      (try_end),
      (store_mul, ":cur_y", ":num_rows", 42),
      (val_add, ":cur_y", 40),
      (val_max, ":cur_y", 520),

      (try_for_range, ":cur_k", npc_kingdoms_begin, npc_kingdoms_end),
        (faction_slot_eq, ":cur_k", slot_faction_state, sfs_active),
        (str_store_faction_name, s1, ":cur_k"),
        (store_relation, reg1, "fac_player_supporters_faction", ":cur_k"),
        (create_text_overlay, reg0, "@{s1}: {reg1}", 0),
        (position_set_x, pos1, 20),
        (position_set_y, pos1, ":cur_y"),
        (overlay_set_position, reg0, pos1),
        (val_sub, ":cur_y", 42),
      (try_end),

      (set_container_overlay, -1),
      (create_game_button_overlay, "$g_presentation_obj_1", "@Done"),
      (position_set_x, pos1, 500),
      (position_set_y, pos1, 30),
      (overlay_set_position, "$g_presentation_obj_1", pos1),
      (presentation_set_duration, 999999),
     ]),
    (ti_on_presentation_event_state_change,
     [(store_trigger_param_1, ":object"),
      (try_begin),
        (eq, ":object", "$g_presentation_obj_1"),
        (presentation_set_duration, 0),
      (try_end),
     ]),
  ]),
]
'''
        idx = txt.rfind("]")
        assert idx != -1
        txt = txt[:idx] + fr_prsnt

    _write(pp, txt)


def apply_m2_alien_kingdoms_and_roamers(ms_dir, troops_1010=None, troops_rp=None, rp_idx_map=None):
    """Milestone M2: K7..K14 alien kingdoms, 6 independent catastrophe roamers, custom battle 14-kingdom sync & faction relations panel."""
    _m2_patch_constants(ms_dir)
    _m2_patch_factions(ms_dir)
    _m2_patch_meshes_and_strings(ms_dir)
    _m2_patch_items(ms_dir)
    _m2_patch_troops(ms_dir)
    _m2_patch_party_templates(ms_dir)
    _m2_patch_scripts(ms_dir)
    _m2_patch_presentations(ms_dir)


def apply_14_kingdoms(ms_dir, troops_1010=None, troops_dd=None, troops_rp=None, idx_maps=None):
    import cataclysm_m3_m4
    patch_constants(ms_dir)
    patch_k6_pale_sands_troops(ms_dir)
    patch_party_templates_and_cloud_cap(ms_dir)
    patch_village_sister_recruitment(ms_dir)
    patch_audit_fixes(ms_dir)
    apply_m2_alien_kingdoms_and_roamers(
        ms_dir,
        troops_1010=troops_1010,
        troops_rp=troops_rp,
        rp_idx_map=(idx_maps or {}).get("rp"),
    )
    cataclysm_m3_m4.apply_m3_m4_cataclysm(ms_dir)
    _pregenerate_ids(ms_dir)
    print(
        "[6d/7] Applied V2.1 M1-M4 expansion (expand_14_kingdoms.py + cataclysm_m3_m4.py): "
        "22 towns / 6 human kingdoms + 8 dormant alien invasion kingdoms + 6 independent RP roamer factions + "
        "4-wave cataclysm + dynamic Rift terrain/atmosphere"
    )
