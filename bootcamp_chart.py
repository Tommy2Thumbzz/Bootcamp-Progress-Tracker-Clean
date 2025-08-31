import os
import sqlite3
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import matplotlib.patches as mpatches

# --- Always use the DB that sits next to this .py file ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(SCRIPT_DIR, "bootcamp.db")
print("USING DB:", DB_PATH)

# --- Query the data ---
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
cur.execute("""
SELECT w.week_id, w.theme, ROUND(AVG(p.completion_percentage), 1) AS avg_progress_percent
FROM weeks w
LEFT JOIN milestones m ON m.week_id = w.week_id
LEFT JOIN progress p ON p.milestone_id = m.milestone_id
GROUP BY w.week_id, w.theme
ORDER BY w.week_id;
""")
rows = cur.fetchall()
conn.close()

# --- Prepare lists for plotting ---
weeks = [row[0] for row in rows]
themes = [row[1] for row in rows]
progress = [row[2] if row[2] is not None else 0 for row in rows]

# --- Build conditional colors (green=complete, orange=50%+, red=<50%) ---
colors = []
for val in progress:
    if val == 100:
        colors.append("green")
    elif val >= 50:
        colors.append("orange")
    else:
        colors.append("red")

# --- Figure & Axes ---
fig, ax = plt.subplots()

# Reserve space at the top for title/subtitle
fig.subplots_adjust(top=0.88)

# Bars
bars = ax.bar(weeks, progress, tick_label=themes, color=colors)

# Main title & subtitle (figure-level so we can control spacing)
fig.text(
    0.5, 0.98, "Average Progress % per Week",
    ha="center", va="top", fontsize=12, fontweight="bold"
)
fig.text(
    0.5, 0.94, "Tracking weekly bootcamp progress from SQL → Python → Visualization",
    ha="center", va="top", fontsize=9, color="gray"
)

# Y-axis in percent
ax.set_ylim(0, 100)
ax.yaxis.set_major_formatter(mtick.PercentFormatter(100))

# Axis labels
ax.set_xlabel("Week / Theme")
ax.set_ylabel("Avg Progress %")

# Percent labels above each bar
for bar, value in zip(bars, progress):
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, h + 2, f"{value:.0f}%",
            ha="center", va="bottom", fontsize=10)

# Legend (styled)
legend_patches = [
    mpatches.Patch(color="green", label="Complete (100%)"),
    mpatches.Patch(color="orange", label="In Progress (50%+)"),
    mpatches.Patch(color="red",   label="Needs Work (<50%)")
]
ax.legend(
    handles=legend_patches,
    loc="upper right",
    fontsize=8,
    frameon=True,
    framealpha=0.8,
    facecolor="white",
    edgecolor="lightgray"
)

# Save outputs + show
fig.savefig("progress_report.png", dpi=150, bbox_inches="tight")
fig.savefig("progress_report.pdf", dpi=150, bbox_inches="tight")
plt.show()
