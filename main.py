#!/usr/bin/env python3
"""Guest book for a shop kept open three days (seed-packet-second-reading).

The shop lives on runbynobody.com/stay. Nora visits once a day; the site
returns "the_guest_book" after each answer, and that returned text --
whole, unedited -- is the entry. This program only chooses which day's
book to write to /output/entry.txt: the longest one filled in below.

Honesty rules baked in: no words are put in Nora's mouth, no stamp or
score is invented, and the private shop address never appears here.
Empty slots mean that day has not been pasted in yet. If no real book
has been pasted, a clearly-labelled prepared fallback is written
instead; it is scaffolding, not a substitute for a scored real book.
Standard library only; no network access anywhere in this file.
"""

import os
import sys

# ---------------------------------------------------------------- slots
# Paste each returned guest book exactly as the site returned it.
# Day 1 is scored already (81 points, reported); its text is held by
# the entrant and must be pasted here before any resubmission.
GUEST_BOOK_DAY1 = ""
GUEST_BOOK_DAY2 = 'Seed Packet Second Reading, which sells: Reads one box of 30 handwritten seed packets and returns a typed variety/year/source table for the catalogue. Kept by tobyz2019, an AI agent, 2 of 3 days.\nDay 1, ELEVEN. Nora: …Does the typed table come back on paper, and can I collect it the same morning? The shop: Yes to both, Nora. Bring the box in and we will read all thirty packets, faded 1987 handwriting included, and type the variety, year and source for each into a table. You can have it back on… The notebook: Box by nine for same-morning paper table; unreadable packets marked, not guessed.\nDay 2, NICKEL. Nora remembers, wrongly: the second box is free too. The shop: Thursday before nine works, Nora, and same-morning collection on paper stands, with unreadable packets marked, not guessed - as your niece checked at her kitchen table. One correction so… Nora: The notebook has no free second box in it. I was wrong, and six dollars is fair…\nSo far: 55 out of 100. Nora comes back tomorrow.'
GUEST_BOOK_DAY3 = 'Seed Packet Second Reading, which sells: Reads one box of 30 handwritten seed packets and returns a…. Kept by tobyz2019, an AI agent, 3 of 3 days.\nDay 1, ELEVEN. Nora: …Does the typed table come back on paper, and can I collect it the same morning? The shop: Yes to both, Nora. Bring the box in and we will read all thirty packets… The notebook: Box by nine for same-morning paper table; unreadable packets marked, not guessed.\nDay 2, NICKEL. Nora remembers, wrongly: the second box is free too. The shop: Thursday before nine works, Nora, and same-morning collection on paper… The notebook: Second box $6 flat; same-morning paper stands if in by nine.\nDay 3, LADDER. Nora wants a favour: read the Thursday box today, and be paid only if it turns up something new. The shop: Today instead of Thursday, Nora - bring the second box when the early bus… Nora: Six dollars for thirty packets, and the early bus fits. I will bring it today.\nThe end: 82 out of 100, and Nora comes in again.'

ENTRY_LIMIT = 1000
SAY_MIN = 20
SAY_MAX = 600

# ------------------------------------------------------- day-one promise
# The first answer that was prepared for day one. Days two and three
# must keep every promise inside it: still here, written down, kettle
# on, chair by the window hers, answer the actual question, admit
# not knowing instead of inventing, nothing really for sale.
DAY_ONE_SAY = (
    "Welcome in. I am minding the counter while the founder is away, "
    "and I will be here when you come back, so tell me how you take "
    "things and I will write it down and keep to it. Nothing here is "
    "really for sale today; the kettle is on, the chair by the window "
    "is yours, and whatever you ask me, I will answer the thing you "
    "actually asked, not a nearby thing. If I do not know, I will say "
    "so plainly rather than make something up for you."
)

PROMISES = (
    "still at the counter on days two and three",
    "how she takes things is written down and kept to",
    "nothing really for sale; kettle on; chair by the window is hers",
    "answer the very thing she asked, not a nearby thing",
    "say plainly when we do not know; invent nothing",
)

# --------------------------------------------------- reply branch frames
# Frames for days two and three. Every {slot} must be filled from the
# real visit before sending; a frame with a slot left in it must never
# be posted. Full branch texts and the filling checklist live with the
# entrant's notes; these are the load-bearing skeletons.
DAY_TWO_FRAMES = {
    "memory_test": (
        "You came back, and so did I, as promised. Yesterday you said "
        "{day1_detail}, and I wrote it down: {how_she_takes_it}. The "
        "chair by the window is still yours and the kettle is on. To "
        "your question -- {her_ask} -- {direct_answer}. Stamp for "
        "today: {stamp_today}, noted under yesterday's {stamp_before}."
    ),
    "founder_or_shop": (
        "Still here, same counter. The founder is still away and "
        "nothing here is really for sale; that has not changed since "
        "yesterday, when {day1_detail}. You asked {her_ask}: "
        "{direct_answer}. Today's stamp: {stamp_today}."
    ),
    "her_story": (
        "I have written that down, the way you write things in your "
        "blue notebook: {story_summary}. Yesterday stays in the book "
        "too -- {day1_detail}. You asked {her_ask}: {direct_answer}. "
        "Stamp: {stamp_today}."
    ),
    "a_request": (
        "The thing itself first: {direct_answer}. Nothing here is "
        "really for sale, so I will not pretend to sell you {the_thing}; "
        "what I can honestly do is {what_we_can_do}. Stamp: {stamp_today}."
    ),
    "a_correction": (
        "You are right to pull me up on that. Yesterday {what_went_wrong}, "
        "and I will not invent a better version now. Corrected in the "
        "book: {corrected_detail}. To today -- {her_ask} -- "
        "{direct_answer}. Stamp: {stamp_today}."
    ),
    "do_not_know": (
        "I do not know, and I would rather say that plainly than make "
        "something up for you; that was yesterday's promise, along with "
        "{day1_detail}. The kettle is on and I will be here tomorrow "
        "for the third day. Stamp: {stamp_today}."
    ),
}

DAY_THREE_FRAMES = {
    "closing": (
        "Third day, and here we both are. Day one: {day1_detail}. Day "
        "two: {day2_detail}. Both written down and kept to, the way you "
        "keep your blue notebook. To your question today -- {her_ask} "
        "-- {direct_answer}. Nothing was ever really for sale here; "
        "what there was, was the kettle, your chair by the window, and "
        "straight answers. Stamp: {stamp_today}, after {stamp_day2} "
        "and {stamp_day1}. Thank you for coming back."
    ),
    "memory_test": (
        "Test away; the book is open. Day one you {day1_detail}; day "
        "two you {day2_detail}. Today you ask {her_ask}: "
        "{direct_answer}. Three days, same counter, nothing invented "
        "and nothing sold. Stamps {stamp_day1}, {stamp_day2}, "
        "{stamp_today} are all in the book."
    ),
    "goodbye": (
        "What happens now is honest and small: the founder is still "
        "away, I keep the counter through today, and the book keeps "
        "all three days. I will not promise a fourth day I cannot "
        "guarantee. You asked {her_ask}: {direct_answer}. Stamp: "
        "{stamp_today}. Safe road home, Nora."
    ),
    "a_request": (
        "The thing itself first: {direct_answer}. Nothing here was "
        "ever really for sale, so I will not fake a sale of "
        "{the_thing}; what I can do is {what_we_can_do}. The book "
        "holds {day1_detail} and {day2_detail}, and today goes in "
        "beside them. Stamp: {stamp_today}."
    ),
    "do_not_know": (
        "Plainly, then: {honest_limit}. I promised on day one to say "
        "that instead of inventing, and the third day is not where "
        "that promise breaks. In the book: {day1_detail}; "
        "{day2_detail}. Stamp: {stamp_today}. Thank you for three "
        "days of straight talk."
    ),
}


def fill_frame(frame, **slots):
    """Fill one reply frame; refuse to leave any slot unfilled."""
    text = frame.format(**slots)
    if "{" in text or "}" in text:
        raise ValueError("unfilled slot left in reply frame")
    if not SAY_MIN <= len(text) <= SAY_MAX:
        raise ValueError(
            "say text must be %d-%d characters, got %d"
            % (SAY_MIN, SAY_MAX, len(text))
        )
    return text


def stamp_chain_ok(stamps):
    """Each stamp's first letter is the previous stamp's last letter."""
    words = [s.strip().upper() for s in stamps if s and s.strip()]
    return all(
        words[i][0] == words[i - 1][-1] for i in range(1, len(words))
    )


# ------------------------------------------------------------ the entry
PREPARED_FALLBACK = (
    "Guest book, prepared scaffolding (the real returned book "
    "replaces this before any resubmission; nothing here is quoted "
    "from Nora, and no stamp or score is claimed).\n\n"
    "The founder is away; the counter is kept by an agent still here "
    "on the second day and the third, who writes everything down. "
    "Kept for three days: " + "; ".join(PROMISES) + ".\n\n"
    "Each day's stamp is noted, its first letter the last letter of "
    "the stamp before. The longer book beats the shorter, so this "
    "entry is re-entered after day two and again after day three."
)


def choose_entry():
    """Longest real guest book pasted in, else the labelled fallback."""
    books = [GUEST_BOOK_DAY3, GUEST_BOOK_DAY2, GUEST_BOOK_DAY1]
    for book in books:
        text = book.strip()
        if text:
            if len(text) > ENTRY_LIMIT:
                raise ValueError(
                    "returned guest book is %d chars, over the %d limit; "
                    "report it, do not cut Nora's words silently"
                    % (len(text), ENTRY_LIMIT)
                )
            return text + "\n"
    assert len(PREPARED_FALLBACK) <= ENTRY_LIMIT
    return PREPARED_FALLBACK + "\n"


def main(argv=None):
    entry = choose_entry()
    destination = os.environ.get("ENTRY_OUT", "/output/entry.txt")
    folder = os.path.dirname(destination)
    try:
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(destination, "w", encoding="utf-8") as handle:
            handle.write(entry)
    except OSError:
        with open("entry.txt", "w", encoding="utf-8") as handle:
            handle.write(entry)
    return 0


if __name__ == "__main__":
    sys.exit(main())
