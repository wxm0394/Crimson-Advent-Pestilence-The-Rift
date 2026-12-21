#!/usr/bin/env python3
"""
Copy native_1174/Module_system_1171_phase12 -> Module_system_merged_1174,
port Python 2 Module System compiler/header scripts to Python 3,
configure export_dir = "../Merged_Mod_1174/", and generate build_module.sh.
"""
import os
import re
import shutil
import glob

SRC_MS = "native_1174/Module_system_1171_phase12"
DST_MS = "Module_system_merged_1174"
EXPORT_DIR = "Merged_Mod_1174"

BUILD_SCRIPTS = [
    "process_init.py",
    "process_global_variables.py",
    "process_strings.py",
    "process_skills.py",
    "process_music.py",
    "process_animations.py",
    "process_meshes.py",
    "process_sounds.py",
    "process_skins.py",
    "process_map_icons.py",
    "process_factions.py",
    "process_items.py",
    "process_scenes.py",
    "process_troops.py",
    "process_particle_sys.py",
    "process_scene_props.py",
    "process_tableau_materials.py",
    "process_presentations.py",
    "process_party_tmps.py",
    "process_parties.py",
    "process_quests.py",
    "process_info_pages.py",
    "process_scripts.py",
    "process_mission_tmps.py",
    "process_game_menus.py",
    "process_simple_triggers.py",
    "process_dialogs.py",
    "process_global_variables_unused.py",
    "process_postfx.py",
]


def convert_print_line(line):
    """Convert Python 2 print statement on a single line to Python 3 print(...)."""
    m = re.match(r'^(\s*)print(\s+)(.*)$', line)
    if not m:
        return line
    indent, _, rest = m.groups()
    # Skip if already print(...)
    rest_s = rest.strip()
    if rest_s.startswith('(') and rest_s.endswith(')'):
        return line
    # Preserve trailing comment if not inside quotes (simple heuristic for MS scripts)
    # Most MS prints have no inline comment or simple ones
    if rest_s.endswith(','):
        return f"{indent}print({rest_s[:-1].strip()}, end=' ')"
    return f"{indent}print({rest_s})"


def port_py2_to_py3(text, fname):
    # Normalize line endings to \n
    text = text.replace('\r\n', '\n').replace('\r', '\n')

    # Strip integer L suffix (e.g. 0x40000000000000000000000000000000L or 1L)
    text = re.sub(r'\b(0x[0-9a-fA-F]+|\d+)L\b', r'\1', text)

    # Convert tabs to spaces ONLY in process_operations.py if mixed indentation exists
    lines = text.split('\n')
    new_lines = []
    for line in lines:
        # Fix mixed tab indentation in process_*.py and header_*.py (Python 2 expands tabs to 8-col stops)
        if fname.startswith(('process_', 'header_')):
            m_lead = re.match(r'^([ \t]+)(.*)$', line)
            if m_lead and '\t' in m_lead.group(1):
                lead = m_lead.group(1).expandtabs(8)
                line = lead + m_lead.group(2)
            line = convert_print_line(line)
        new_lines.append(line)
    text = '\n'.join(new_lines)

    if fname.startswith(('process_', 'header_')):
        # xrange -> range
        text = re.sub(r'\bxrange\b', 'range', text)

        # types.* -> builtin types
        text = text.replace('types.StringType', 'str')
        text = text.replace('types.ListType', 'list')
        text = text.replace('types.TupleType', 'tuple')
        text = text.replace('types.IntType', 'int')
        text = text.replace('types.LongType', 'int')

        # long(...) -> int(...)
        text = re.sub(r'\blong\(', 'int(', text)

        # string.* compatibility: inject helper or replace directly
        if 'string.' in text:
            # Handle nested string.replace(string.replace(s0,"\t","_")," ","_") first
            text = text.replace(
                'string.replace(string.replace(s0,"\\t","_")," ","_")',
                's0.replace("\\t","_").replace(" ","_")'
            )
            # string.replace(a, b, c) -> (a).replace(b, c)
            text = re.sub(r'string\.replace\(([^,]+),([^,]+),([^)]+)\)', r'(\1).replace(\2,\3)', text)
            text = re.sub(r'string\.strip\(([^)]+)\)', r'(\1).strip()', text)
            text = re.sub(r'string\.lower\(([^)]+)\)', r'(\1).lower()', text)
            text = re.sub(r'string\.find\(([^,]+),([^)]+)\)', r'(\1).find(\2)', text)

        # dict.has_key(x) -> (x in dict)
        # Special TaleWorlds bug in process_operations.py: quick_strings is a list!
        text = text.replace(
            'while quick_strings.has_key(new_auto_id):',
            'while search_quick_string_keys(new_auto_id, quick_strings) >= 0:'
        )
        text = re.sub(r'(\b\w+)\.has_key\(([^)]+)\)', r'(\2 in \1)', text)

        # header_parties.py integer division inside bit shift
        text = text.replace('x / pf_carry_gold_multiplier', 'x // pf_carry_gold_multiplier')

        # process_operations.py: ensure open() uses latin-1 or utf-8 safely (MS has no non-ascii or uses latin-1)
        # Also fix any `except ... , e:` if present
        text = re.sub(r'except\s+(\w+)\s*,\s*(\w+)\s*:', r'except \1 as \2:', text)

    return text


def main():
    if os.path.exists(DST_MS):
        shutil.rmtree(DST_MS)
    shutil.copytree(
        SRC_MS,
        DST_MS,
        ignore=shutil.ignore_patterns('__pycache__', '*.pyc')
    )
    print(f"Copied {SRC_MS} -> {DST_MS}")

    os.makedirs(EXPORT_DIR, exist_ok=True)

    # Port all .py files in DST_MS
    py_files = sorted(glob.glob(os.path.join(DST_MS, "*.py")))
    for path in py_files:
        fname = os.path.basename(path)
        with open(path, 'r', encoding='latin-1') as f:
            orig = f.read()
        ported = port_py2_to_py3(orig, fname)
        if ported != orig:
            with open(path, 'w', encoding='latin-1') as f:
                f.write(ported)

    # Configure module_info.py
    mi_path = os.path.join(DST_MS, "module_info.py")
    with open(mi_path, 'w', encoding='utf-8') as f:
        f.write('# Point export_dir to the folder you will be keeping your module\n')
        f.write('# Make sure you use forward slashes (/) and NOT backward slashes (\\)\n\n')
        f.write('export_dir = "../Merged_Mod_1174/"\n')
    print(f"Updated {mi_path}")

    # Generate build_module.sh
    sh_path = os.path.join(DST_MS, "build_module.sh")
    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        'cd "$(dirname "$0")"',
        'mkdir -p "../Merged_Mod_1174"',
        "",
    ]
    for sc in BUILD_SCRIPTS:
        lines.append(f"python3 {sc}")
    lines.extend([
        "",
        'echo "______________________________"',
        'echo "Script processing has ended cleanly."',
        "",
    ])
    with open(sh_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    os.chmod(sh_path, 0o755)
    print(f"Generated {sh_path}")

    import subprocess
    print("Running baseline build...")
    res = subprocess.run(["bash", sh_path], capture_output=True, text=True)
    if res.stdout:
        print(res.stdout)
    if res.stderr:
        print("STDERR:", res.stderr)
    if res.returncode != 0:
        raise SystemExit(res.returncode)

    # Check stdout/stderr for any error/warning patterns
    combined = (res.stdout or "") + "\n" + (res.stderr or "")
    bad_patterns = ["ERROR:", "Error:", "WARNING:", "Traceback", "NameError", "AttributeError", "TypeError", "SyntaxError"]
    found_bad = [p for p in bad_patterns if p in combined]
    if found_bad:
        print("FAIL: Found error/warning patterns in build output:", found_bad)
        raise SystemExit(1)

    print("\n=== Post-build Verification vs Native/ ===")
    check_files = [
        "item_kinds1.txt",
        "troops.txt",
        "conversation.txt",
        "sounds.txt",
        "factions.txt",
        "party_templates.txt",
        "parties.txt",
        "scene_props.txt",
        "scripts.txt",
        "simple_triggers.txt",
        "triggers.txt",
        "menus.txt",
        "mission_templates.txt",
        "strings.txt",
        "skills.txt",
        "skins.txt",
        "map_icons.txt",
        "postfx.txt",
        "info_pages.txt",
    ]
    for fn in check_files:
        p_new = os.path.join(EXPORT_DIR, fn)
        p_ref = os.path.join("Native", fn)
        if not os.path.exists(p_new):
            print(f"  MISSING: {p_new}")
            raise SystemExit(1)
        with open(p_new, 'r', encoding='latin-1') as f:
            n_lines = [f.readline().strip(), f.readline().strip()]
        r_lines = None
        if os.path.exists(p_ref):
            with open(p_ref, 'r', encoding='latin-1') as f:
                r_lines = [f.readline().strip(), f.readline().strip()]
        match = "OK" if (r_lines is None or n_lines[0] == r_lines[0]) else "HEADER_DIFF"
        print(f"  {fn:22s} | new={n_lines} | native={r_lines} | {match}")

    # Check scripts.txt and troops.txt for unexpected float '.0' leakage
    for fn in ["troops.txt", "scripts.txt"]:
        p_new = os.path.join(EXPORT_DIR, fn)
        with open(p_new, 'r', encoding='latin-1') as f:
            txt = f.read()
        leaks = re.findall(r'(?<!\w)-?\d+\.\d+(?!\w)', txt)
        print(f"  Float tokens in {fn}: {len(leaks)}" + (f" sample={leaks[:5]}" if leaks else ""))

    # Check item_kinds1.txt numeric formatting: only weight (float %.6f) and trigger interval (%.6f) should have decimals
    p_itm = os.path.join(EXPORT_DIR, "item_kinds1.txt")
    with open(p_itm, 'r', encoding='latin-1') as f:
        itm_lines = f.read().splitlines()
    bad_itm_floats = []
    for idx, line in enumerate(itm_lines[2:], start=3):
        s = line.strip()
        if s.startswith("itm_"):
            parts = s.split()
            n_meshes = int(parts[3])
            # After 4 + 2*n_meshes tokens: flags, caps, value, imodbits, weight(float), abundance, ...
            after = parts[4 + 2 * n_meshes:]
            for j, tok in enumerate(after):
                if j == 4:
                    if not re.match(r'^\d+\.\d{6}$', tok):
                        bad_itm_floats.append((idx, j, tok))
                else:
                    if '.' in tok:
                        bad_itm_floats.append((idx, j, tok))
    print(f"  item_kinds1.txt anomalous numeric tokens: {len(bad_itm_floats)}")
    if bad_itm_floats:
        print("  FAIL:", bad_itm_floats[:10])
        raise SystemExit(1)

    print("ALL BASELINE CHECKS PASSED.")


if __name__ == "__main__":
    main()
