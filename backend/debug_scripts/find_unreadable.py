import os
import sys

root = os.path.join(sys.prefix, "Lib", "site-packages", "transformers")
bad = []
count = 0
for folder, _, files in os.walk(root):
    for name in files:
        path = os.path.join(folder, name)
        count += 1
        try:
            with open(path, "rb") as f:
                f.read()
        except OSError as e:
            bad.append((path, repr(e)))

print(f"Checked {count} files under {root}")
print(f"Unreadable: {len(bad)}")
for path, err in bad:
    print(path, err)