import os
import shutil
import re

MERGED_DIR = 'Merged_Mod'
NATIVE_1174_DIR = 'Native'
NATIVE_1010_DIR = 'native_1010/Native'

print("=== Starting Warband 1.174 Migration ===")

# 1. Update item_kinds1.txt header
print("\n[1/7] Updating item_kinds1.txt to version 3...")
item_path = os.path.join(MERGED_DIR, 'item_kinds1.txt')
with open(item_path, 'r') as f:
    content = f.read()

lines = content.splitlines()
if lines[0].strip() == 'itemsfile version 2':
    lines[0] = 'itemsfile version 3'
    with open(item_path, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print("  Header updated: itemsfile version 3")
else:
    print(f"  Current header: {lines[0]}")

# 2. Update troops.txt to version 2 (add banner_scene 0 at index 3)
print("\n[2/7] Updating troops.txt to version 2...")
troop_path = os.path.join(MERGED_DIR, 'troops.txt')
with open(troop_path, 'r') as f:
    t_lines = f.read().splitlines()

if t_lines[0].strip() == 'troopsfile version 1':
    new_lines = ['troopsfile version 2']
    new_lines.append(t_lines[1]) # troop count
    
    i = 2
    converted = 0
    while i < len(t_lines):
        line = t_lines[i]
        if line.strip().startswith('trp_'):
            # Convert 1.011 header to 1.174 header by inserting '0' as 4th element (index 3)
            # 1.011: trp_id name plural flags scene reserved faction face1 face2
            # 1.174: trp_id name plural 0 flags scene reserved faction face1 face2
            parts = line.strip().split()
            if len(parts) >= 9:
                # trp_id name plural
                id_part = parts[0]
                name_part = parts[1]
                plural_part = parts[2]
                rest_parts = parts[3:]
                
                # Insert 0 for banner_scene
                new_header = f"{id_part} {name_part} {plural_part} 0 " + " ".join(rest_parts)
                new_lines.append(new_header)
                converted += 1
            else:
                new_lines.append(line)
        else:
            new_lines.append(line)
        i += 1
    
    with open(troop_path, 'w') as f:
        f.write('\n'.join(new_lines) + '\n')
    print(f"  Converted {converted} troops to 1.174 format (troopsfile version 2)")
else:
    print(f"  Current header: {t_lines[0]}")

# 3. Update conversation.txt header to version 2
print("\n[3/7] Updating conversation.txt to version 2...")
conv_path = os.path.join(MERGED_DIR, 'conversation.txt')
with open(conv_path, 'r') as f:
    c_lines = f.read().splitlines()

if c_lines[0].strip() == 'dialogsfile version 1':
    c_lines[0] = 'dialogsfile version 2'
    with open(conv_path, 'w') as f:
        f.write('\n'.join(c_lines) + '\n')
    print("  Header updated: dialogsfile version 2")
else:
    print(f"  Current header: {c_lines[0]}")

# 4. Update sounds.txt header to version 3
print("\n[4/7] Updating sounds.txt to version 3...")
sound_path = os.path.join(MERGED_DIR, 'sounds.txt')
with open(sound_path, 'r') as f:
    s_lines = f.read().splitlines()

if s_lines[0].strip() == 'soundsfile version 2':
    s_lines[0] = 'soundsfile version 3'
    with open(sound_path, 'w') as f:
        f.write('\n'.join(s_lines) + '\n')
    print("  Header updated: soundsfile version 3")
else:
    print(f"  Current header: {s_lines[0]}")

# 5. Copy 1.174-only files (info_pages.txt, postfx.txt)
print("\n[5/7] Copying 1.174-only files...")
for fname in ['info_pages.txt', 'postfx.txt']:
    src = os.path.join(NATIVE_1174_DIR, fname)
    dst = os.path.join(MERGED_DIR, fname)
    if os.path.exists(src):
        shutil.copy2(src, dst)
        print(f"  Copied {fname} from Native 1.174")

# 6. Copy Data directory if present in Native
print("\n[6/7] Ensuring Data directory is present...")
src_data = os.path.join(NATIVE_1174_DIR, 'Data')
dst_data = os.path.join(MERGED_DIR, 'Data')
if os.path.exists(src_data) and not os.path.exists(dst_data):
    shutil.copytree(src_data, dst_data)
    print("  Copied Data/ directory from Native 1.174")
elif os.path.exists(dst_data):
    print("  Data/ directory already present")

# 7. Ensure module.ini has Warband-specific settings
print("\n[7/7] Updating module.ini for Warband 1.174...")
ini_path = os.path.join(MERGED_DIR, 'module.ini')
with open(ini_path, 'r') as f:
    ini_content = f.read()

# Add Warband specific parameters if not present
wb_params = [
    ("module_version", "1174"),
    ("compatible_savegame_module_version", "0"),
    ("works_with_version_min", "1000"),
    ("works_with_version_max", "1174"),
    ("can_create_player_party", "1"),
    ("disable_subtitles", "0"),
    ("show_party_ids_in_menu", "0"),
    ("show_quest_notes", "1"),
]

for key, val in wb_params:
    pattern = rf'^\s*{key}\s*='
    if not re.search(pattern, ini_content, re.M):
        ini_content += f"\n{key} = {val}"

with open(ini_path, 'w') as f:
    f.write(ini_content)
print("  module.ini updated with Warband parameters")

print("\n=== Warband 1.174 Migration Complete ===")
