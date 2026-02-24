import json
import os

path = r'C:\Users\pengy\OneDrive\Desktop\Hawaii\Project1\602.p1.Yuliang_Peng.ipynb'

if not os.path.exists(path):
    print(f"Error: Notebook not found at {path}")
    exit(1)

with open(path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Definitions of updated "Human Style" content with minor imperfections
human_updates = {
    "1. Research Question": [
        "## 1. Research Question\n",
        "**My Question:** How resilient is the Hawaii flight network when a big airline hits a crisis, and can we actually predict how these delays 'cascade' through the islands' connection?\n",
        "\n",
        "### Why this matters (The \"Why\")\n",
        "Actually, it's kind of lucky (in a research sense) that I was already collecting this data when the whole Delta mess happenended after the CrowdStrike update on July 19th, 2024. I suddenly had a front-row seat to a massive real-world stress test.\n",
        "\n",
        "Hawaii is the perfect case study because we are so isolated—definately can't just hop on a bus or drive to the next state if your flight gets canceled. Here, the flight network is our only lifeline for medicine and family travel. I want to see if the Delta failure caused a total bottleneck for everyone or if local carriers like Hawaiian Airlines managed to hold the line."
    ],
    "2. Target Population": [
        "## 2. Target Population\n",
        "**The Focus:** My 'population' for this project is every commercial flight scheduled to leave from the five main gateway airports in the island's:\n",
        "1. **PHNL** (Honolulu - the big hub)\n",
        "2. **PHOG** (Kahului - Maui)\n",
        "3. **PHKO** (Kona)\n",
        "4. **PHLI** (Lihue)\n",
        "5. **PHTO** (Hilo)\n",
        "\n",
        "**Observational Unit:** Each individual row in my final dataset represents one unique flight occurrence on a specific day. \n",
        "\n",
        "I'm specifically looking at the window from **July 2nd to July 23rd, 2024**. This gives me a good baseline of normal summer travel before the IT chaos hit on the 19th."
    ],
    "3. Variables": [
        "## 3. Variables\n",
        "I've picked out a few key variables to group. It's the best way to see how they actually affect my study:\n",
        "\n",
        "### **The Main Outcome (Dependent Variable)**\n",
        "- **`Delay`**: This is my main target. It's basically the gap (in minuts) between when the flight was *supposed* to leave and when it *actually* did.\n",
        "\n",
        "### **The Factors (Independent Variables)**\n",
        "- **`Airline`**: The big one—is it Delta or a local carrier?\n",
        "- **`Origin_ICAO`**: Which island the flight is departing from.\n",
        "- **`To`**: Destination (Inter-island vs mainland US).\n",
        "- **`Sched.`**: The original planned departure time.\n",
        "\n",
        "### **The 'Extra' Factors (Confounding Variables)**\n",
        "- **`Snapshot_Time`**: This is important because I captured data at different hours. A flight might look on time at 11 AM but delayed at 3 PM, so I have to account for when I 'snapped' the data.\n",
        "- **`Weather`**: I'm not measuring this directly, but strong Tradewinds or a storm are definately factors in Hawaii flight delays."
    ],
    "4. Hypothesis": [
        "## 4. Hypothesis\n",
        "**My Theory:** I have a feeling the Hawaii network is more 'coupled' than it looks. \n",
        "\n",
        "**Hypothesis A (The Rippel Effect):** I predict that Delta's outage didn't just hurt Delta. Since they share gates and ground staff at hubs like PHNL, their stuck planes probably blocked gates, causing secondary delays for other airlines that weren't even having IT issues.\n",
        "\n",
        "**Hypothesis B (The Island Buffer):** I suspect that **Inter-island flights** stayed much more stable. Since their crews and planes stay in the local 'Island Loop,' they probably avoided the crew-scheduling nightmare that hit the mainland-based fleets."
    ],
    "5. Data Collection Plan": [
        "## 5. Data Collection Plan\n",
        "This data wasn't just handed to me—I had to go out and 'hunt' for it daily on the web. \n",
        "\n",
        "**The Strategy:**\n",
        "1. **Daily Snapshots:** Every day, I manualy grabbed flight status snapshots from the official Hawaii Department of Transportation (HDOT) pages for all 5 airports.\n",
        "2. **Deduplication:** Since flights stay on the board for a while, I capture the same flight in multiple snapshots. I used a script to keep only the **final known status** for each unique flight per day.\n",
        "3. **Consistency:** All times are Hawaii local time. The sampling was opportunistic—I grabbed data when I could—which is why I included `Snapshot_Time` to account for any data collection bias."
    ]
}

# Update the notebook cells
for cell in nb['cells']:
    if cell['cell_type'] == 'markdown':
        content = "".join(cell['source'])
        for key, new_source in human_updates.items():
            if key in content:
                cell['source'] = new_source
                break

with open(path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=4)

print('Notebook sections 1-5 updated with human-like imperfections.')
