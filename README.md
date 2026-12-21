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

- **10 Full Playable Kingdoms** with dedicated lords, ladies, town walkers, recruitment trees, and Custom Battle synchronization.
- **Regional Economy Separation:** Northern K1–K5 towns strictly stock dark-medieval and plague-era gear (`itm_cda_*` / `itm_dd_*`), while Southern K6–K10 towns (including `Mars Citadel`) exclusively stock off-world equipment (`itm_rp_*`).
- **Custom Battle Sync:** All 10 kingdoms can be freely selected in Custom Battle with synchronized tier-1/tier-2 infantry, archer, and cavalry rosters.
- **Clean Python 3 Warband 1.174 Build Pipeline:** Zero legacy 1.010 numeric trigger leaks, verified BRF/shader/skybox/flora/skins integrity.

## Installation (Warband 1.174)

1. Copy the `Merged_Mod_1174/` folder into your Mount & Blade: Warband `Modules/` directory.
2. Launch Warband and select **`Crimson Advent: Pestilence & The Rift`** from the module dropdown.

## Rebuilding from Source

Requires **Python 3** (no external packages needed):

```bash
python3 rebuild_merged_1174.py && python3 assemble_merged_1174_assets.py
```

The build pipeline compiles the 29 Module System scripts in `Module_system_merged_1174/`, patches the 10-kingdom expansion (`expand_10_kingdoms.py`), assembles `Merged_Mod_1174/`, and writes verification metrics to `verify_merged_1174_report.json`.

## Credits & Acknowledgments

This project builds upon and pays tribute to the original authors of the classic Mount & Blade community mods:

- **Calradia Dark Alleys**
- **Polished Buildings** by *Michal "gutekfiutek" Gutowski*
- **Death and Disease**
- **Talak's Unique Armory**
- **Red Planet 1.65**
- **Mount & Blade: Warband** by *TaleWorlds Entertainment*

All original mod assets and concepts remain credited to their respective creators.
