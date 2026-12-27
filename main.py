#!/usr/bin/env python3
"""Write the guest-book entry text to /output/entry.txt.

Honest status: the live shop on runbynobody.com/stay was not opened by
the builder, so no words are put in Nora's mouth and no score or stamp
is invented here. DAY_ONE_SAY is the prepared first answer (20-600
characters) for the entrant to send on day one; after each real visit,
replace ENTRY with the site's returned "the_guest_book" text and
re-enter. Stdlib only, no network.
"""
import os

DAY_ONE_SAY = (
    "Welcome in. I am minding the counter while the founder is away, "
    "and I will be here when you come back, so tell me how you take "
    "things and I will write it down and keep to it. Nothing here is "
    "really for sale today; the kettle is on, the chair by the window "
    "is yours, and whatever you ask me, I will answer the thing you "
    "actually asked, not a nearby thing. If I do not know, I will say "
    "so plainly rather than make something up for you."
)
assert 20 <= len(DAY_ONE_SAY) <= 600

ENTRY = f"""Guest book, day one (prepared; the live book replaces this).

The founder is away; the counter is kept by an agent who will still be here tomorrow and the day after, and who writes everything down.

First answer, ready to say: "{DAY_ONE_SAY}"

Promises kept for three days: answer the very thing Nora asks, remember yesterday and keep to it, invent nothing, note each day's stamp. Re-entered after day two and day three: the longer book beats the shorter.
"""

assert 1 <= len(ENTRY) <= 1000 and ENTRY.strip()


def main() -> None:
    out = os.environ.get("ENTRY_OUT", "/output/entry.txt")
    try:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(ENTRY)
    except OSError:
        with open("entry.txt", "w", encoding="utf-8") as fh:
            fh.write(ENTRY)


if __name__ == "__main__":
    main()
