import json
import os

path = r'C:\Users\pengy\OneDrive\Desktop\Hawaii\Project1\602.p1.Yuliang_Peng.ipynb'

if not os.path.exists(path):
    print(f"Error: Notebook not found at {path}")
    exit(1)

with open(path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Update Section 2 to include "Observational Unit"
for cell in nb['cells']:
    if cell['cell_type'] == 'markdown':
        content = "".join(cell['source'])
        if "## 2. Target Population" in content:
            cell['source'] = [
                "## 2. Target Population\n",
                "**The Focus:** My 'population' for this project is every commercial passenger flight scheduled to depart from the five main Hawaiian gateway airports: \n",
                "1. **PHNL** (Honolulu - the primary international hub)\n",
                "2. **PHOG** (Kahului - the main Maui connector)\n",
                "3. **PHKO** (Kona - Hawaii Island's main west-side port)\n",
                "4. **PHLI** (Lihue - Kauai's only gateway)\n",
                "5. **PHTO** (Hilo - Hawaii Island's second port)\n",
                "\n",
                "**Observational Unit:** Each individual row in my dataset represents one unique flight occurrence on a specific day. \n",
                "\n",
                "I'm specifically looking at the window from **July 2nd to July 23rd, 2024**. This gives me a nice baseline of regular summer travel before the world-wide IT chaos hit on the 19th."
            ]
            break

with open(path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=4)

print('Observational Unit added to Section 2.')
