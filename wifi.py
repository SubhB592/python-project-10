from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


with tempfile.TemporaryDirectory() as tmp_dir:
    subprocess.run(
        ["netsh", "wlan", "export", "profile", f"folder={tmp_dir}", "key=clear"],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
    )

    profiles = []
    for xml_file in sorted(Path(tmp_dir).glob("*.xml")):
        root = ET.parse(xml_file).getroot()
        profile_name = xml_file.stem
        key_val = "Not found / Open network"

        for elem in root.iter():
            local = _local_name(elem.tag)
            if local == "name" and elem.text:
                profile_name = elem.text
            elif local == "keyMaterial" and elem.text:
                key_val = elem.text

        profiles.append((profile_name, key_val))

if not profiles:
    print("No saved Wi-Fi profiles found.")
    raise SystemExit(0)

for i, (name, _) in enumerate(profiles, 1):
    print(f"[{i}] {name!r}")

try:
    ch = int(input("\nChoose Wifi number: "))
    if not 1 <= ch <= len(profiles):
        raise ValueError
except ValueError:
    print("Invalid selection.")
    raise SystemExit(1)

selected_name, selected_key = profiles[ch - 1]
print(f"\nProfile: {selected_name!r}")
print(f"Key Content: {selected_key}")
