# Crimson Advent: Pestilence & The Rift

A dark-medieval meets sci-fi **Cataclysm Invasion** total conversion overhaul for **Mount & Blade: Warband (1.174)**, unifying classic Mount & Blade mods (**Calradia Dark Alleys**, **Death and Disease**, and **Red Planet 1.65**) into a single 14-kingdom sandbox with dynamic alien invasions and reversible Rift terrain corruption.

## Lore & Setting

At campaign start, Calradia retains its classic 22-town / 48-castle / 110-village human geography—fractured by the **Pale Pestilence** into **6 Human Kingdoms**:

- **The Plague-Stricken North (K1–K5):** Struck by urban decay, cultism, and black-powder gang warfare, the northern realms splintered into five dark-medieval syndicates.
- **The Quarantined South (K6 — Order of the Pale Sands):** Replacing the fallen Sarranid Sultanate across the southern desert oases, a fanatical religious quarantine order enforces absolute isolation using plague doctors, flagellants, silver-bolt witch hunters, bone-armored inquisitors, and Quarantine Sisters.
- **The Crimson Rift Cataclysm (K7–K14, Waves 1–4):** Starting on **Day 45 / 75 / 105 / 135** (or triggered/paused/shifted anytime via Camp Menu), **8 Alien Invasion Kingdoms** tear open crimson rifts across Calradia—seizing border castles from the 6 human realms, spawning full-strength expeditionary armies, and unleashing **6 independent off-world catastrophe roamer factions** across human hinterlands.

## The 14 Kingdoms

| ID | Kingdom | Status at Start | Theme |
|----|---------|-----------------|-------|
| `kingdom_1` | The Calradia Guard | Active (Human) | Dark-medieval enforcers & heavy iron |
| `kingdom_2` | Noble Deceivers | Active (Human) | Corrupt aristocracy, covert blades & black-powder pistols |
| `kingdom_3` | The Rowdies | Active (Human) | Brutal alley brawlers & skirmishers |
| `kingdom_4` | The Cleaver Clan | Active (Human) | Berserkers & heavy cleaving infantry |
| `kingdom_5` | The Unholy Circle | Active (Human) | Cultists & shadow mercenaries |
| `kingdom_6` | Order of the Pale Sands | Active (Human) | Plague doctors, flagellants, silver-bolt witch hunters, bone cavalry & Quarantine Sisters |
| `kingdom_7` | The Dark Mech Dominion | Wave 1 (Day 45) | Cybernetic exo-armored overlords & shock troops |
| `kingdom_8` | Kingdom of The Funguian | Wave 1 (Day 45) | Fungal alien infantry & marksmen |
| `kingdom_9` | The Ancestral Khanate | Wave 2 (Day 75) | Off-world mounted raiders & lancers |
| `kingdom_10` | The Space Federation | Wave 2 (Day 75) | Armored marine shock infantry & energy rifles |
| `kingdom_11` | The Termite Colony | Wave 3 (Day 105) | Hive-mind spearmen & sharpshooters |
| `kingdom_12` | The Venusian Dominion | Wave 3 (Day 105) | Crystalline & jellyfish laser-armed riders |
| `kingdom_13` | The Martian Syndicate | Wave 4 (Day 135) | Sci-fi outlaw gunslingers, cyber-samurai & dinosaur cavalry |
| `kingdom_14` | The Iron Shogunate | Wave 4 (Day 135) | Mecha-samurai, automaton infantry & rocket mounts |

## 6 Independent Cataclysm Roamer Factions

Unlocked across Waves 1–4 in invaded human hinterlands, permanently allied with alien invaders (`+50`) and permanently hostile to humans and the player (`-100`):

- **Obsidian Golem Brood** (`rp_outlaw_golems`)
- **Cactus Wastelanders** (`rp_outlaw_cactus`)
- **Deadman Outlaws** (`rp_outlaw_deadmen`)
- **Abyssal Aquarians** (`rp_outlaw_aquarians`)
- **Crimson Banditos** (`rp_outlaw_banditos`)
- **Crimson Werewolf Pack** (`rp_outlaw_werewolves`)

## Key Features (V2.1)

- **14 Playable Kingdoms + Custom Battle Sync:** 6 active human realms (including K6 **Order of the Pale Sands** utilizing 48/48 Death & Disease items + 3-channel Quarantine Sister recruitment) and 8 dormant alien invasion kingdoms utilizing 406/406 Red Planet items, all synchronized in Custom Battle.
- **4-Wave Cataclysm Invasion Engine & Anti-Zombie Elimination:** Atomic border-castle seizure with expeditionary armies, cross-race lord defection isolation (humans never defect to aliens and vice versa), and zero-center invader respawn lockout (`slot_troop_no_respawn`, adapted from *Land & War 0.62.016*) so defeated alien realms cleanly die out instead of endlessly respawning.
- **Dynamic Economy & Culture Conversion:** Conquered towns/castles/villages switch culture to their conqueror and immediately flush & restock all 4 town merchants—keeping human towns 100% medieval (`itm_cda_*` / `itm_dd_*` / Native) until occupied by an alien realm (`itm_rp_*`), and reverting cleanly upon liberation.
- **3-Layer Reversible Dynamic Rift Terrain (Zero WSE2):**
  1. **World Map:** Alien-held centers switch to corrupted Rift icons and sprout 3 non-interactive visual alien spore-spire markers; human recapture restores original icons and clears markers.
  2. **Battlefield Flora & Props:** Alien/Rift battles hijack random scenes onto an isolated `rt_desert_forest` biome containing 22 Martian tree/rock meshes and dynamically spawn perimeter alien flora props.
  3. **Atmosphere & Skybox:** Exclusive `sf_clouds_3` blood-moon skyboxes + crimson fog (`0xFF5A1612`) trigger 100% in Rift/Alien battles and 0% in normal human lands.
- **Camp Cataclysm Control & Lightweight QoL Menu:** Manually trigger the next wave or all remaining waves, pause/resume or shift the Cataclysm clock (`±15` days), toggle **Auto-Buy Food** on friendly town entry, and **Auto-Sell Low-Tier Loot** (300 / 800 / 1500 denar threshold).
- **Clean Python 3 Warband 1.174 Build Pipeline:** Zero legacy 1.010 numeric trigger leaks, verified BRF/shader/skybox/flora/skins integrity, and Linux case-sensitivity compliance.

## Installation (Warband 1.174)

1. Copy the `Merged_Mod_1174/` folder into your Mount & Blade: Warband `Modules/` directory.
2. Launch Warband and select **`Crimson Advent: Pestilence & The Rift`** from the module dropdown.
3. Start a **New Game** (recommended for the 14-kingdom V2.1 map/slot layout). Open **Camp → Cataclysm & Logistics Options...** anytime to customize or immediately test the invasion waves.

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
- **Land & War 0.62.016** (anti-zombie invader elimination architecture reference)
- **Mount & Blade: Warband** by *TaleWorlds Entertainment*

All original mod assets and concepts remain credited to their respective creators.
