# Project Static Structure Analysis & Optimization Report

## 1. Project Overview
This repository contains a migration/merge of two classic Mount & Blade (1.011) horror-themed mods into a Warband 1.174 compatible format:
- **Calradia_Dark_Alleys (CDA)**: Used as the base module
- **Death_and_Disease_1003_Mod (DD)**: Unique items, props, and troops merged with `dd_` prefix

The combined result is stored in `Merged_Mod/`.

## 2. Static Structure Audit Results

### 2.1 BRF Mesh Variation Audit (Warband 1.174 Limit: Max 4 variations per base mesh)
- **Scan Result**: Ran `scan_mesh_variations.py` across 142 loaded BRF files (3,040 total meshes loaded).
- **Violation Status**: **0 violation groups remaining**.
- **Verification**: `verify_no_variations.py` confirmed clean status across the entire load order.

### 2.2 File Format & Version Headers (Warband 1.174 Compatibility)
- `item_kinds1.txt`: `itemsfile version 3` (587 items parsed)
- `troops.txt`: `troopsfile version 2` (619 troops parsed, banner_scene 0 inserted)
- `conversation.txt`: `dialogsfile version 2` (1670 dialog entries)
- `sounds.txt`: `soundsfile version 3` (366 sound entries)
- `info_pages.txt` & `postfx.txt`: Present from Warband 1.174 Native

### 2.3 Module Configuration (`module.ini`)
- `module_version = 1174`
- `works_with_version_min = 1000` / `works_with_version_max = 1174`
- `can_create_player_party = 1`
- `disable_subtitles = 0`
- `show_party_ids_in_menu = 0`
- `show_quest_notes = 1`
- `compatible_savegame_module_version = 0`

## 3. Structural Constraints & Considerations
- **Flat `Resource/` Structure**: Mount & Blade engine's `load_mod_resource` directive requires BRF files to remain directly under `Merged_Mod/Resource/` (flat hierarchy). Subdirectories cannot be used for BRFs without breaking engine loading.
- **Prefix Consistency**: All merged DD-specific entries use `dd_` prefix (`dd_itm_*`, `dd_spr_*`, `dd_trp_*`) to prevent namespace collisions with base CDA content.

## 4. Verification Commands
To re-verify the project structure and compatibility at any time:
```bash
# Verify no BRF mesh variation limit violations
python verify_no_variations.py

# Verify Warband 1.174 headers and parameters
python migrate_to_warband1174.py
```
