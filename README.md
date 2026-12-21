# Crimson Advent: Pestilence & The Rift

A dark-medieval meets sci-fi total conversion overhaul for **Mount & Blade: Warband (1.174)**, unifying classic Mount & Blade 1.010 mods into a single stable, 10-kingdom sandbox.

## Lore & Setting

When a crimson meteor shattered the sky and struck **Mars Citadel** in the deep south, Calradia was cleaved into two incompatible worlds:

- **The Plague-Stricken North (K1–K5):** Struck by the Black Pestilence and urban decay, the old crowns collapsed into five dark-medieval syndicates fighting with steel, crossbows, and forbidden rites.
- **The Crimson Rift South (K6–K10):** From the impact crater around Mars Citadel, five alien and off-world empires emerged—armed with exo-armor, biological mounts, and advanced firearms.

## The 10 Kingdoms

| ID | Kingdom | Region | Theme |
|----|---------|--------|-------|
| `kingdom_1` | The Calradia Guard | North | Dark medieval enforcers & heavy iron |
| `kingdom_2` | Noble Deceivers | North | Corrupt aristocracy & covert blades |
| `kingdom_3` | The Rowdies | North | Brutal alley brawlers & skirmishers |
| `kingdom_4` | The Cleaver Clan | North | Berserkers & heavy cleaving infantry |
| `kingdom_5` | The Unholy Circle | North | Cultists, plague doctors & crossbowmen |
| `kingdom_6` | The Dark Mech Dominion | South | Cybernetic desert overlords & shock troops |
| `kingdom_7` | Kingdom of The Funguian | South | Fungal alien infantry & marksmen |
| `kingdom_8` | The Ancestral Khanate | South | Off-world mounted raiders & lancers |
| `kingdom_9` | The Space Federation | South | Armored marine shock infantry |
| `kingdom_10` | The Termite Colony | South | Hive-mind spearmen & sharpshooters |

## Key Features

- **10 Full Playable Kingdoms** with dedicated kings, lords, ladies, town walkers, recruitment trees, Mars Citadel (`p_town_23`) economy/trade routes, and Custom Battle synchronization.
- **Strict Regional Economy Separation:** Northern K1–K5 towns stock dark-medieval, plague-era, and Native medieval gear (`itm_cda_*` / `itm_dd_*` / Native medieval equipment), while Southern K6–K10 towns (including `Mars Citadel`) exclusively stock off-world equipment (`itm_rp_*`), with universal trade goods and firearms/ammunition stocked across weaponsmiths.
- **Custom Battle Sync:** All 10 kingdoms can be freely selected in Custom Battle with synchronized tier-1/tier-2 infantry, archer, and cavalry rosters.
- **Clean Python 3 Warband 1.174 Build Pipeline:** Zero legacy 1.010 numeric trigger leaks, verified BRF/shader/skybox/flora/skins integrity, and Linux case-sensitivity compliance.

## Installation (Warband 1.174)

1. Copy the `Merged_Mod_1174/` folder into your Mount & Blade: Warband `Modules/` directory.
2. Launch Warband and select **`Crimson Advent: Pestilence & The Rift`** from the module dropdown.

## Building from Source

### 1. Recompiling Module System Changes (Standalone)

Requires **Python 3** only (no external packages or source mods required):

```bash
cd Module_system_merged_1174 && ./build_module.sh
```

This compiles all 29 Module System scripts in `Module_system_merged_1174/` directly into `Merged_Mod_1174/`.

### 2. Full Three-Way Asset & Source Rebuild (Maintainers)

To regenerate `Module_system_merged_1174/` and `Merged_Mod_1174/` from the original upstream mod archives (requires local `native_1010/Native`, `Native`, `Calradia_Dark_Alleys_extracted`, `Death_and_Disease_1003_Mod`, `Red_Planet_1.65_Mod`, and Warband's `CommonRes/`):

```bash
COMMONRES="/path/to/Mount Blade Warband/CommonRes" \
  python3 rebuild_merged_1174.py && \
COMMONRES="/path/to/Mount Blade Warband/CommonRes" \
  python3 assemble_merged_1174_assets.py
```

Legacy v1/v2/v3 migration scripts are archived under `archive/legacy_scripts/`.

## Credits & Acknowledgments

This project builds upon and pays tribute to the original authors of the classic Mount & Blade community mods:

- **Calradia Dark Alleys**
- **Polished Buildings** by *Michal "gutekfiutek" Gutowski*
- **Death and Disease**
- **Talak's Unique Armory**
- **Red Planet 1.65**
- **Mount & Blade: Warband** by *TaleWorlds Entertainment*

All original mod assets and concepts remain credited to their respective creators.
