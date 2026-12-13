"""Read English Orca speech records from the disposable desktop probe."""
import re


def speech(log, offset=0):
    with log.open("rb") as stream:
        stream.seek(offset)
        lines = stream.read().decode(errors="replace").splitlines()
    # Ignore voice dictionaries. An unrecognized speech record still breaks
    # adjacency between a control label and its role.
    output = []
    for line in lines:
        _, marker, record = line.partition("SPEECH OUTPUT: ")
        if marker:
            match = re.fullmatch(r"'(.*?)'(?: \{.*\})?", record)
            output.append(" ".join(match[1].split()) if match else "")
    return output


BUTTONS = {"◐ Theme F6": "Theme", "Cancel": "Cancel", "Simulate →": "Simulate",
           "← Prev": "Prev", "Next →": "Next"}


def announced_controls(output):
    """Match control roles within one focus change, never across key presses."""
    found = set()
    previous = ""
    for line in output:
        # Orca 46 can speak name and role together. Orca 50 can switch
        # voices between them and emit two consecutive speech records.
        text = line.removesuffix(".")
        for role in ("push button", "button"):
            if text == role:
                label = previous
            elif text.endswith(" " + role):
                label = text.removesuffix(" " + role)
            else:
                continue
            if label in BUTTONS:
                found.add(BUTTONS[label])
        if (text == "Reply entry" or text.startswith("Reply entry ") or
                (previous == "Reply" and text == "entry")):
            found.add("Reply")
        previous = text
    return found
