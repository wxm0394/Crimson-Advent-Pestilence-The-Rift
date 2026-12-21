#!/usr/bin/env python3
"""
Extended patcher: scans CommonRes BRFs loaded by module.ini (via load_resource),
copies any with >4 mesh variations into Merged_Mod/Resource/, patches them,
and changes load_resource to load_mod_resource in module.ini.

Does NOT modify CommonRes/ - only reads from it and writes to Merged_Mod/.
"""
import sys
import os
import re
import shutil

sys.path.insert(0, '/home/wxm/Downloads')
from patch_brf_variations import patch_brf_file

COMMONRES = "/home/wxm/GOG Games/Mount Blade Warband/game/CommonRes"
MODULE_DIR = "Merged_Mod"
MODULE_INI = os.path.join(MODULE_DIR, "module.ini")
MODULE_RESOURCE = os.path.join(MODULE_DIR, "Resource")


def main():
    os.makedirs(MODULE_RESOURCE, exist_ok=True)

    with open(MODULE_INI, 'r', encoding='utf-8', errors='replace') as f:
        lines = f.readlines()

    modified_brfs = []
    new_lines = []

    for line in lines:
        stripped = line.strip()

        # Match "load_resource = name" or bare "name" lines
        m = re.match(r'^(load_resource)\s*=\s*(\S+)', stripped)
        bare = None
        if not m:
            if re.match(r'^[a-zA-Z0-9_]+$', stripped) and '=' not in stripped:
                bare = stripped

        if m or bare:
            res_name = m.group(2) if m else bare

            # First check if Merged_Mod/Resource already has this BRF
            module_brf = os.path.join(MODULE_RESOURCE, res_name + ".brf")
            if os.path.exists(module_brf):
                # Already in module - patch in place
                source_path = module_brf
            else:
                # Check CommonRes
                commonres_brf = os.path.join(COMMONRES, res_name + ".brf")
                if not os.path.exists(commonres_brf):
                    # Case-insensitive search
                    for f in os.listdir(COMMONRES):
                        if f.lower() == (res_name + ".brf").lower():
                            commonres_brf = os.path.join(COMMONRES, f)
                            break
                if not os.path.exists(commonres_brf):
                    new_lines.append(line)
                    continue
                source_path = commonres_brf

            # Patch the BRF
            temp_output = os.path.join(MODULE_RESOURCE, f"_temp_{res_name}.brf")

            try:
                result = patch_brf_file(source_path, temp_output, keep_count=4)
                if result is None:
                    new_lines.append(line)
                    if os.path.exists(temp_output):
                        os.remove(temp_output)
                    continue

                total, kept, removed = result
                if removed > 0:
                    print(f"[FOUND PROBLEM] {res_name}.brf: {total} meshes -> {kept} kept (removed {removed})")

                    # Change to load_mod_resource
                    if m:
                        indent = line[:line.find('load_resource')]
                        new_line = indent + f"load_mod_resource = {res_name}\n"
                    else:
                        new_line = f"load_mod_resource = {res_name}\n"
                    new_lines.append(new_line)
                    modified_brfs.append(res_name)

                    # Move patched file to final location
                    final_path = os.path.join(MODULE_RESOURCE, res_name + ".brf")
                    shutil.move(temp_output, final_path)
                    continue
                else:
                    if os.path.exists(temp_output):
                        os.remove(temp_output)
                    new_lines.append(line)
                    continue
            except Exception as e:
                print(f"[ERROR] {res_name}: {e}")
                new_lines.append(line)
                continue

        new_lines.append(line)

    with open(MODULE_INI, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)

    print(f"\n=== Summary ===")
    print(f"Patched {len(modified_brfs)} BRF entries:")
    for name in modified_brfs:
        print(f"  - {name}.brf -> load_mod_resource")
    print(f"All patched BRFs in: {MODULE_RESOURCE}/")
    print(f"Note: No changes made to CommonRes/ or other mods!")


if __name__ == '__main__':
    main()
