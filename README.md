# Recall Labels Experiment

A small behavioural experiment, built with **PsychoPy**, that measures how well the labels of anatomy and physiology diagrams are recalled under three conditions. This is my M2 Biomedical Engineering assignment for the course _Mesures électrophysiologiques et comportementales_.

## The experiment

Each diagram is shown for **5 s** in one of three conditions:

| Key | Condition     | What is shown                                           |
| --- | ------------- | ------------------------------------------------------- |
| 1   | `onlylabels`  | the labels only (no figure), at their original position |
| 2   | `onlyfigures` | the figure only (labels masked)                         |
| 3   | `diagrams`    | the original diagram (figure + labels)                  |

After each image, a black screen appears. The participant writes down on paper all the labels they remember, then presses **space**. The time spent on the black screen is the **reaction time (RT)**. The 10 diagrams are shown in a random order in each session.

Scoring (done by hand after each session, in the Excel file):

- **x**: labels recalled with correct spelling
- **y**: misspelled labels
- **z**: wrong or missing labels (x + y + z = number of labels of the diagram)

## Repository structure

```
├── recall_labels_HT.py      # the experiment (PsychoPy)
├── analysis_HT.py           # analysis: figures, tables, correlations
├── requirements.txt         # Python packages for the analysis
├── ref_ID.xlsx              # diagram IDs, titles and number of labels
├── ref_diagrams/            # stimuli: original diagrams
├── ref_onlylabels/          # stimuli: labels only
├── ref_onlyfigures/         # stimuli: figures only
├── data/                    # one Excel file per session (15 sessions)
├── figure1_accuracy.png     # Fig. 1: recall accuracy (x, y, z in %)
├── figure2_rt.png           # Fig. 2: reaction time (mean ± SD)
├── figure3_learning_curve.png  # Fig. 3: learning curve over the 5 attempts
└── manuscript/              # 2-page manuscript (LaTeX source + PDF)
```

Diagram IDs follow the pattern `L1_S29_F1` = Lecture 1, Slide 29, Figure 1. The file names are identical in the three stimulus folders.

## How to run the experiment

1. Install **PsychoPy** (the experiment only uses the standard `visual`, `event` and `core` modules).
2. Open PsychoPy → **Coder** → open `recall_labels_HT.py` → **Run**.
3. Keys:
   - Menu: `1`, `2` or `3` to choose the condition, `escape` to quit
   - Instructions: `s` to start, then `space` for the first image
   - During the session: `space` when you have finished writing, `h` to go back to the menu, `escape` to quit (the progress is saved)

> **My setup (MacBook Air M1 2020, macOS 13).** This is what worked for me; it may not be needed on other computers.
> - Installing PsychoPy with `pip` failed (Python 3.14 too recent, packages not compiling), so I used the **PsychoPy Standalone 2025.1.1** app.
> - PsychoPy 2026.2.5 froze in full screen on my Mac (`win.flip()` blocked); downgrading to 2025.1.1 fixed it.
> - The app crashed at launch with a `wxAssertionError ... language` error (French system language). Creating `~/.psychopy3/userPrefs.cfg` with the lines below fixed it:
>   ```
>   [app]
>   locale = en_US
>   ```

Each session creates an Excel file in `data/`, named with the date, time and condition, e.g. `2026.11.28_16h04m15s_hugo_diagrams.xlsx`. It contains `Image_ID` and `Reaction_Time` (s), plus empty `x`, `y`, `z` columns for the manual scoring. Sessions stopped before the end are excluded from the analysis.

## How to run the analysis

```bash
pip install -r requirements.txt
python analysis_HT.py
```

The script reads all the complete sessions in `data/` and prints:

- the Pearson correlations (RT vs x, RT vs y + z)
- the summary tables
- the learning curve

It also saves the 3 figures. (It also runs in PsychoPy Coder, which already includes these packages.)

## Main results

One participant (me), 5 sessions per condition (15 sessions over 3 days, interleaved order `3-1-2-1-2-3-2-3-1-3-1-2-1-2-3`):

- **Accuracy:** `onlylabels` (48.9 %) and `diagrams` (47.4 %) gave similar recall, while `onlyfigures` was about 10 points lower (37.9 %).
- **Reaction time:** RT was strongly correlated with the number of correct labels (r = 0.76), so it mainly reflects the **writing time**.
- **Learning:** scores rose from about 10 % to 80 % across the 5 attempts, a much bigger effect than the condition.

See the manuscript in `manuscript/` for the full methods, results and discussion.

## Author

Hugo Trebert, M2 Biomedical Engineering (Institut Polytechnique de Paris).

An AI assistant (Claude) was used for coding support and language editing, as stated in the manuscript.
