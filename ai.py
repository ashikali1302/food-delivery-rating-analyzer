import json
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL = "openai/gpt-oss-120b"
CATEGORIES = ["Food", "Delivery", "Packaging", "Price", "Other"]

def load_prompt(name):
    return (Path(__file__).parent / "prompts" / f"{name}.txt").read_text(encoding="utf-8").strip()


CLASSIFY_PROMPT = load_prompt("classify")
ADVICE_PROMPT = load_prompt("advice")
REPLY_PROMPT = load_prompt("reply")


def ask(system, user, as_json=False):
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY not found. Check your .env file.")
    extra = {"response_format": {"type": "json_object"}} if as_json else {}
    res = Groq(api_key=key, max_retries=4).chat.completions.create(
        model=MODEL, temperature=0.2, reasoning_effort="low",
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": user}], **extra)
    return res.choices[0].message.content


def classify(low):
    """Return one category per low-rated order. Identical cases are sent only once."""
    keys = [(c.strip(), bool(f <= 2), bool(d <= 2)) for c, f, d in
            zip(low["comment"], low["food_rating"], low["delivery_rating"])]
    unique = sorted({k for k in keys if k[0]})
    found = {}
    for start in range(0, len(unique), 40):
        batch = unique[start:start + 40]
        items = [{"id": i, "comment": c, "low_food_rating": f, "low_delivery_rating": d}
                 for i, (c, f, d) in enumerate(batch)]
        data = json.loads(ask(CLASSIFY_PROMPT, json.dumps(items), as_json=True))
        for x in data.get("labels", []):
            i, cat = x.get("id"), x.get("category")
            # Accept only valid ids and our 5 categories
            if type(i) is int and 0 <= i < len(batch) and cat in CATEGORIES:
                found[batch[i]] = cat
    return ["No comment" if not k[0] else found.get(k, "Unclassified") for k in keys]


def advice(labelled):
    counts = labelled["category"].value_counts().to_dict()
    samples = (labelled[labelled["comment"].str.strip() != ""]
               .drop_duplicates("comment").groupby("category")["comment"]
               .apply(lambda s: s.head(4).tolist()).to_dict())
    return ask(ADVICE_PROMPT, json.dumps({"counts": counts, "samples": samples}))


def replies(low):
    worst = low[low["comment"].str.strip() != ""].copy()
    worst["score"] = worst["food_rating"] + worst["delivery_rating"]
    worst = worst.sort_values("score").drop_duplicates("comment").head(5).reset_index(drop=True)
    if worst.empty:
        return worst
    items = [{"id": i, "comment": c} for i, c in enumerate(worst["comment"])]
    data = json.loads(ask(REPLY_PROMPT, json.dumps(items), as_json=True))
    got = {x.get("id"): x.get("reply") for x in data.get("replies", [])}
    worst["reply"] = [got.get(i) or "No reply generated. Try again." for i in range(len(worst))]
    return worst[["order_id", "comment", "reply"]]
