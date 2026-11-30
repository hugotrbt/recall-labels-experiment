from psychopy import visual, event, core
from datetime import datetime
import os
import pandas as pd
import openpyxl
import random

# Display parameters (same everywhere)
BG_COLOR = "grey"      # background colour of all text screens (brief: grey)
TEXT_COLOR = "white"   # text colour (brief: white)
TEXT_HEIGHT = 0.04     # text size, in 'height' units (fraction of screen height)
DATA_DIR = "data"
SUBJECT = "hugo"
CONDITIONS = {"1": "onlylabels", "2": "onlyfigures", "3": "diagrams"}
IMAGE_DURATION = 5
TEXT_DURATION = 2
IMG_RATIO = 16 / 9     # aspect ratio of the PNGs exported from PowerPoint

BLACK_TEXT = "Write down the labels you remember. Press space when done."
MENU_TEXT = (
    "RECALL LABELS EXPERIMENT\n\n"
    "Choose a condition:\n\n"
    "1  -  Labels only   (ref_onlylabels)\n"
    "2  -  Figures only   (ref_onlyfigures)\n"
    "3  -  Original diagrams   (ref_diagrams)\n\n"
    "Press 1, 2 or 3 to select.\n"
    "Press ESCAPE to quit."
)
INSTRUCTIONS_TEXT = (
    "INSTRUCTIONS\n\n"
    "You will see 10 diagrams, one at a time, for 5 seconds each.\n"
    "After each diagram, a black screen appears:\n"
    "write down on your sheet all the labels you remember,\n"
    "then press SPACE to see the next diagram.\n\n"
    "Press S to start, or ESCAPE to quit."
)
INSTRUCTIONS2_TEXT = (
    "Get your sheet and pen ready.\n\n"
    "Press SPACE to see the first diagram.\n"
    "Press H to go back to the menu."
)


def create_window():
    """Create the full-screen experiment window."""
    win = visual.Window(
        fullscr=True,       # full screen, as required by the protocol
        color=BG_COLOR,
        units="height",
        waitBlanking=False,
    )
    win.mouseVisible = False
    return win


def show_text(win, text, keys, duration=None):
    """Display a text screen and wait for one of `keys`.

    duration: if given, the screen disappears automatically after
              `duration` seconds (used for the acknowledgement screen).
    Returns the key pressed, or None if the duration elapsed.
    """
    win.color = BG_COLOR                      # always grey for text screens
    stim = visual.TextStim(win, text=text, color=TEXT_COLOR, height=TEXT_HEIGHT, wrapWidth=1.5)
    event.clearEvents()                       # ignore keys pressed before this screen
    clock = core.Clock()
    while True:
        stim.draw()
        win.flip()                                # the text actually appears here
        pressed = event.getKeys(keyList=keys)
        if pressed:
            return pressed[0]
        if duration and clock.getTime() > duration:
            return None


def make_filename(condition):
    """Build the path of the result file for a new session.

    Name = date and time + subject + condition, e.g.
    data/2026.11.28_15h30m10s_hugo_onlylabels.xlsx
    Creates the data folder if it does not exist yet.
    """
    cur_date = datetime.now().strftime("%Y.%m.%d_%Hh%Mm%Ss")
    cond_name = CONDITIONS[condition]
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    name = cur_date + "_" + SUBJECT + "_" + cond_name + ".xlsx"
    return os.path.join(DATA_DIR, name)


def load_image_list(condition):
    """Return the images of one condition as a sorted list of (image_id, path).

    Only .png files are kept. The image ID is the file name without
    its extension (same names in the 3 folders).
    """
    img_dir = "ref_" + CONDITIONS[condition]
    files = sorted(f for f in os.listdir(img_dir) if f.endswith(".png"))
    images = [(os.path.splitext(f)[0], os.path.join(img_dir, f)) for f in files]
    return images


def show_image(win, path, keys):
    """Display one image for IMAGE_DURATION seconds.

    The keys (h / escape) are still checked duri)ng the display.
    Returns "done" if the time is over, otherwise the key pressed.
    """
    win_ratio = win.size[0] / win.size[1]
    if win_ratio < IMG_RATIO:                      # screen narrower than the image → fit the width
        size = (win_ratio, win_ratio / IMG_RATIO)
    else:                                          # screen wider → fit the height
        size = (IMG_RATIO, 1)
    stim = visual.ImageStim(win, image=path, size=size)
    event.clearEvents()                       # ignore keys pressed before this screen
    clock = core.Clock()
    while True:
        stim.draw()
        win.flip()                                # the image actually appears here
        pressed = event.getKeys(keyList=keys)
        if pressed:
            return pressed[0]
        if clock.getTime() > IMAGE_DURATION:
            return "done"


def show_black_screen(win, keys):
    """Display the black recall screen and measure the reaction time.

    The timer starts when the black screen appears and stops when a key
    is pressed. Returns (key, rt) with rt in seconds.
    The background is set back to grey before returning.
    """
    win.color = "black"
    stim = visual.TextStim(win, text=BLACK_TEXT, color=TEXT_COLOR, height=TEXT_HEIGHT, wrapWidth=1.5)
    event.clearEvents()
    clock = core.Clock()
    win.flip()                                # empty flip: applies the black background
    stim.draw()
    win.callOnFlip(clock.reset)               # rt = 0 exactly when black screen + text appear
    win.flip()
    while True:
        stim.draw()
        win.flip()
        pressed = event.getKeys(keyList=keys)
        if pressed:
            rt = clock.getTime()
            win.color = BG_COLOR
            return pressed[0], rt


def save_row(filename, rows):
    """Write all the rows of the session in the xlsx file.

    The whole file is rewritten after each image, so the data already
    collected is kept if the session is interrupted.
    """
    pd.DataFrame(rows).to_excel(filename, index=False)


def run_session(win, condition):
    """Run one session: the 10 images of a condition in random order.

    For each image: image screen, black screen, then the row
    (Image_ID, Reaction_Time, empty x/y/z for the manual scoring) is saved.
    - h: back to the menu, the current image is not saved
    - escape: quit, the current image is saved only if we were on the black screen
    Returns "completed", "h" or "escape".
    """
    rows = []
    images = load_image_list(condition)
    random.shuffle(images)
    filename = make_filename(condition)
    for img_id, img_path in images:
        key_img = show_image(win, img_path, ["h", "escape"])
        if key_img != "done":
            return key_img
        key_bs, rt = show_black_screen(win, ["space", "h", "escape"])
        rows.append({"Image_ID": img_id, "Reaction_Time": round(rt, 2), "x": None, "y": None, "z": None})
        if key_bs != "space":
            if key_bs == "h":
                return key_bs
            else :
                save_row(filename, rows)
                return key_bs
        save_row(filename, rows)
    show_text(win, f"This session {CONDITIONS[condition]} has been completed, congratulations !", ["escape"], duration=TEXT_DURATION)
    return "completed"


if __name__ == "__main__":
    # Main loop: menu -> instructions -> session, back to the menu until escape
    win = create_window()
    while True:
        menu_key = show_text(win, MENU_TEXT, ["1", "2", "3", "escape"])
        if menu_key == "escape":
            break

        inst1_key = show_text(win, INSTRUCTIONS_TEXT, ["s", "escape"])
        if inst1_key == "escape":
            break

        ack_key = show_text(win, f"Condition {menu_key} selected: {CONDITIONS[menu_key]}",
                            ["escape"], duration=TEXT_DURATION)
        if ack_key == "escape":
            break

        inst2_key = show_text(win, INSTRUCTIONS2_TEXT, ["space", "h", "escape"])
        if inst2_key == "escape":
            break
        if inst2_key == "h":
            continue

        result = run_session(win, menu_key)
        if result == "escape":
            break

    win.close()
    core.quit()