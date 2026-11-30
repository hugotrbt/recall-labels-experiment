"""Analysis of the recall labels experiment.

Reads the 15 session files in data/, puts them in one table and makes
Figure 1 (accuracy), Figure 2 (reaction time), the Pearson correlations
and the learning curve.
"""

import pandas as pd
import os
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import pearsonr


DATA_DIR = "data/"

# ---------- Read all the session files and put them in one table ----------
dfs = []
for f in sorted(os.listdir(DATA_DIR)):
    if f.endswith(".xlsx") and not f.startswith("~$"):    # ~$ = temporary files when Excel is open
        df = pd.read_excel(os.path.join(DATA_DIR, f))
        if len(df) == 10:  # Keep only complete sessions
            parts = f[:-5].split('_')                     # name without .xlsx: date_time_subject_condition
            df["condition"] = parts[-1]
            df["session"] = parts[0] + '_' + parts[1]
            dfs.append(df)

data = pd.concat(dfs, ignore_index=True)

# ---------- Add the number of labels and keep the ref_ID order ----------
ref = pd.read_excel("ref_ID.xlsx")
id_order = ref["Image_ID"].tolist()

data = data.merge(ref[["Image_ID", "Total_labels"]], on="Image_ID")

data["Image_ID"] = pd.Categorical(data["Image_ID"], categories=id_order, ordered=True)  # Image_ID now follows the ref_ID order everywhere

# ---------- Scores in % of the number of labels ----------
data["x%"] = data["x"]/data["Total_labels"] * 100
data["y%"] = data["y"]/data["Total_labels"] * 100
data["z%"] = data["z"]/data["Total_labels"] * 100

acc = data.groupby(["condition", "Image_ID"])[["x%", "y%", "z%"]].mean() # needed for figure 1
rt_mean = data.groupby(["condition", "Image_ID"])["Reaction_Time"].mean() # needed for figure 2
rt_std = data.groupby(["condition", "Image_ID"])["Reaction_Time"].std() # needed for error bars

data["attempt"] = data.groupby("condition")["session"].rank(method="dense").astype(int) # that's useful to have the number of the attempt for each type of session

CONDS = ["onlylabels", "onlyfigures", "diagrams"]
names = ref["Title"].tolist()          # names of the diagrams for the x-axis, in ref_ID order
pos = np.arange(len(id_order))         # positions 0..9 on the x-axis

# ---------- Pearson correlations: RT vs x and RT vs (y+z) ----------
data["yz"] = data["y"] + data["z"] # raw counts: misspelled + wrong/omitted

print(f"{'condition':12s} | {'RT vs x':22s} | {'RT vs (y+z)':22s} | n")
for cond in ["all"] + CONDS:
    d = data if cond == "all" else data[data["condition"] == cond]
    r1, p1 = pearsonr(d["Reaction_Time"], d["x"])
    r2, p2 = pearsonr(d["Reaction_Time"], d["yz"])
    print(f"{cond:12s} | r = {r1:+.2f}, p = {p1:.3f}   | r = {r2:+.2f}, p = {p2:.3f}   | {len(d)}")


# ---------- Figure 1: recall accuracy (grouped bars, one panel per condition) ----------
SCORE_COLORS = {"x%": "#257de0", "y%": "#f47230", "z%": "#00b894"}
SCORE_LABELS = {"x%": "x: correct", "y%": "y: misspelled", "z%": "z: wrong / omitted"}
width = 0.25

fig, axes = plt.subplots(3, 1, figsize=(10, 9), sharex=True, sharey=True)
for ax, cond in zip(axes, CONDS):
    sub = acc.loc[cond].reindex(id_order)                 # the 10 diagrams of this condition
    for k, col in enumerate(["x%", "y%", "z%"]):          # x, y and z bars side by side
        ax.bar(pos + (k - 1) * width, sub[col], width, color=SCORE_COLORS[col], label=SCORE_LABELS[col])
    ax.set_title(cond)
    ax.set_ylabel("Labels (%)")
    ax.set_ylim(0, 100)
axes[0].legend(ncol=3, loc="upper right")
axes[-1].set_xticks(pos)
axes[-1].set_xticklabels(names, rotation=45, ha="right")
fig.suptitle("Figure 1 - Recall accuracy per diagram (mean of 5 sessions)")
fig.tight_layout()
fig.savefig("figure1_accuracy.png", dpi=300)

# In order to have more details and to see real differences between onlylabels and onlyfigures on the fig 1, I did these tables
summary = data.groupby("condition")[["x%", "y%", "z%"]].agg(["mean", "std"]).round(1)
print(summary)

table = acc["x%"].unstack("condition").reindex(id_order).round(1)
table.insert(0, "Total_labels", ref.set_index("Image_ID").loc[id_order, "Total_labels"].values)  # number of labels next to the scores
print(table)

# ---------- Figure 2: reaction time (mean ± SD, one line per condition) ----------
COND_COLORS = {"onlylabels": "#f2a600", "onlyfigures": "#ee7fac", "diagrams": "#008a17"}

fig, ax = plt.subplots(figsize=(10, 5))
for k, cond in enumerate(CONDS):
    m = rt_mean.loc[cond].reindex(id_order)
    s = rt_std.loc[cond].reindex(id_order)
    ax.errorbar(pos + (k - 1) * 0.1, m, yerr=s, marker="o", capsize=3, linewidth=2,
                color=COND_COLORS[cond], label=cond)   # small shift so the error bars don't overlap
ax.set_xticks(pos)
ax.set_xticklabels(names, rotation=45, ha="right")
ax.set_ylabel("Reaction time (s)")
ax.set_title("Figure 2 - Reaction time per diagram (mean ± SD, 5 sessions)")
ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1))
fig.tight_layout()
fig.savefig("figure2_rt.png", dpi=300)

# ---------- Learning curve: score and RT for each attempt (1 to 5) ----------
curve = data.groupby(["condition", "attempt"])[["x%", "Reaction_Time"]].mean()
print(curve["x%"].unstack("condition").round(1))

fig, axes = plt.subplots(1, 2, figsize=(10, 4))
for cond in CONDS:
    c = curve.loc[cond]
    axes[0].plot(c.index, c["x%"], marker="o", linewidth=2, color=COND_COLORS[cond], label=cond)
    axes[1].plot(c.index, c["Reaction_Time"], marker="o", linewidth=2, color=COND_COLORS[cond], label=cond)
axes[0].set_ylabel("Correct labels x (%)")
axes[1].set_ylabel("Reaction time (s)")
for ax in axes:
    ax.set_xlabel("Attempt")
    ax.set_xticks([1, 2, 3, 4, 5])
axes[0].legend()
fig.suptitle("Learning curve - mean over the 10 diagrams per session")
fig.tight_layout()
fig.savefig("figure3_learning_curve.png", dpi=300)
