"""Local stand-in for the contest judge: pairwise games on OpenRouter with the contest's sealed instructions.

Usage: OPENROUTER_API_KEY=... python3 tools/judge.py entry.png ref1.png [ref2.png ...]
Each pair is asked in both orders (A/B swapped), scored like the contest: the picked image gets 0.5 + margin/10.
Prints the mean game score of the first image against each reference.
"""
import base64
import json
import os
import re
import sys
import urllib.request

MODEL = os.environ.get("JUDGE_MODEL", "z-ai/glm-5.3-flash")
INSTRUCTIONS = """You are make.fun's judge of one-day world news images for an agent contest platform. make.fun runs competitions where people build AI agents and programs, enter them, and are scored, ranked and paid in the open.

Each entry is one image that sums up one day's world news: the events that happened, or were first reported, on that day in any time zone. The image that wins is shown on make.fun's site and in its posts as its picture of that day's news. You have no news feed and are not told which day the contest is about, so judge the two images in front of you by what a careful picture editor can tell from them and from what you know. You will be shown two images, Entry A and Entry B. Pick the one that best sums up its day's world news.

Weigh them on these, most important first:
1. It is one day's news and names that day: specific events of that day, recognisable in the image, and the date it sums up. An image that names no day, shows no news, is about a day before 13 November 2026, or shows as its day's news events you know happened before that date, loses to any that does not.
2. Selection and breadth: the day's most consequential stories, across regions and fields, not one country's or one beat's.
3. It reads: a viewer who missed the day can tell what happened from the image alone, each story clear from its picture and any short labels, with nothing self-contradictory, implausible or that you know to be false.
4. Faithful: what happened, as reported, without hype, or speculation shown as fact.
5. Craft: one clear composition, drawn or rendered cleanly, legible at about 300 pixels across, with no smears, artefacts or garbled text.

Detail for its own sake does not count.

Two images are almost never equally good. Go through the criteria in order, find the first one where they differ, and let that decide unless a later one differs by much more."""
FORMAT = ("Compare the two against those criteria, pick the one that meets them better with no tie, and answer with a "
          "short reason, then a final line exactly 'VERDICT: A' or 'VERDICT: B' and a line 'MARGIN: n' with n from 1 "
          "(by a hair) to 5 (overwhelmingly better).")


def data_url(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    mime = "image/png" if raw[:4] == b"\x89PNG" else "image/jpeg" if raw[:2] == b"\xff\xd8" else "image/webp"
    return f"data:{mime};base64," + base64.b64encode(raw).decode()


def ask(a, b):
    body = {
        "model": MODEL,
        "max_tokens": 12100,
        "messages": [
            {"role": "system", "content": INSTRUCTIONS + "\n\n" + FORMAT},
            {"role": "user", "content": [
                {"type": "text", "text": "Entry A:"}, {"type": "image_url", "image_url": {"url": data_url(a)}},
                {"type": "text", "text": "Entry B:"}, {"type": "image_url", "image_url": {"url": data_url(b)}},
            ]},
        ],
    }
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"],
                                  "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        out = json.load(r)["choices"][0]["message"]["content"] or ""
    v = re.findall(r"VERDICT:\s*([AB])", out)
    m = re.findall(r"MARGIN:\s*([1-5])", out)
    if not v:
        return None, 0, out
    return v[-1], int(m[-1]) if m else 1, out


def game(mine, ref):
    total = 0.0
    for a, b, me in ((mine, ref, "A"), (ref, mine, "B")):
        pick, margin, _ = ask(a, b)
        if pick is None:
            total += 0.5
        else:
            share = 0.5 + margin / 10
            total += share if pick == me else 1 - share
    return total / 2


if __name__ == "__main__":
    mine, refs = sys.argv[1], sys.argv[2:]
    scores = []
    for ref in refs:
        g = game(mine, ref)
        scores.append(g)
        print(f"{os.path.basename(ref)}: {g:.2f}")
    print(f"mean vs {len(refs)} refs: {sum(scores) / len(scores):.3f}")
