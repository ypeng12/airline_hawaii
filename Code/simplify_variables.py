import json
import os

path = r'C:\Users\pengy\OneDrive\Desktop\Hawaii\Project1\602.p1.Yuliang_Peng.ipynb'

if not os.path.exists(path):
    print(f"Error: Notebook not found at {path}")
    exit(1)

with open(path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# The new, simpler version of Section 3
simple_variables = [
    "## 3. Variables\n",
    "To make sense of the network, I've picked out a few key variables. I've tried to group them by how they actually affect my research:\n",
    "\n",
    "### **The Main Outcome (Dependent Variable)**\n",
    "- **`Delay`**: This is my target. It's basically the gap (in minutes) between when the flight was *supposed* to leave and when it *actually* did.\n",
    "\n",
    "### **The Factors (Independent Variables)**\n",
    "- **`Airline`**: This is the big one—is it Delta or someone else?\n",
    "- **`Origin_ICAO`**: Which island the flight is departing from (like Honolulu or Maui).\n",
    "- **`To`**: The destination (inter-island vs. mainland US).\n",
    "- **`Sched.`**: The original planned departure time.\n",
    "\n",
    "### **The 'Extra' Factors (Confounding Variables)**\n",
    "- **`Snapshot_Time`**: This is important because I collected data at different hours. A flight might look on time at 10 AM but delayed at 2 PM, so I have to account for when I 'snapped' the data.\n",
    "- **`Weather`**: I'm not measuring this directly, but strong trade winds are always a factor in Hawaii flights."
]

# Find and update Section 3
for cell in nb['cells']:
    if cell['cell_type'] == 'markdown':
        content = "".join(cell['source'])
        if "## 3. Variables" in content:
            cell['source'] = simple_variables
            break

with open(path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=4)

print('Notebook Section 3 simplified successfully.')
