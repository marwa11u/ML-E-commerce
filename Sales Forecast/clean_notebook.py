import json

# Read the notebook
with open('SF.ipynb', 'r', encoding='utf-8') as f:
    notebook = json.load(f)

# Keep only the first 18 cells (our cleaned version)
notebook['cells'] = notebook['cells'][:18]

# Write back the cleaned notebook
with open('SF.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=1, ensure_ascii=False)

print("✅ Notebook cleaned successfully!")
print(f"📊 Kept {len(notebook['cells'])} clean cells")