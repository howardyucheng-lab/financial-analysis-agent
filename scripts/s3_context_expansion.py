"""BC-58: add the narrative passages that follow a causal lead-in ("due to the following:").

A lead-in such as "Operating income decreased ... due to the following:" is often followed by
a bridge table and then the explaining paragraphs, which do not repeat the metric name and so
rank poorly on their own. When a retrieved candidate ends with a closed-list causal lead-in,
the next passages of the same section, in document order, are appended after the Top 15.

The metadata only helps the models read the passages together. It is never evidence of
causation and plays no part in scope authorization.
"""
import re

from s3_scope import LOCAL_SCOPE_TERM

MAX_FOLLOWING = 3
LEAD_IN = re.compile(
    r"\b(?:(?:primarily |mainly |largely )?(?:due to|driven by|as a result of|attributable to|resulting from)"
    r"|reflect(?:s|ed|ing)?) the following\s*:\s*$",
    re.I,
)
CHANGE = re.compile(r"\b(?:increased|decreased|declined|rose|fell|improved|deteriorated|grew)\b", re.I)
FOOTNOTE = re.compile(r"^\s*\(\d+\)")
# A new topic starts with a short title and a dash, e.g. "Income Taxes - Our 2025 effective tax rate ...".
TOPIC_HEADER = re.compile(r"^[A-Z][A-Za-z,&'/ ]{2,60}\s[–—-]\s")


def is_trigger(passage):
    text = passage["text"].strip()
    return bool(LEAD_IN.search(text) and CHANGE.search(text))


def following(docs, index):
    """Yield (passage, None) for each passage governed by the lead-in at docs[index], then (passage, reason) at a stop.

    Shared by context expansion and BC-62 metric alignment so both use one definition of the governed range.
    """
    trigger = docs[index]
    position, seen = index + 1, 0
    while position < len(docs) and seen < MAX_FOLLOWING:
        doc = docs[position]
        position += 1
        if doc.get("section_path") != trigger.get("section_path"):
            stop = "new_section"
        elif FOOTNOTE.match(doc["text"]):
            continue  # Footnotes are skipped and do not count toward the window.
        elif TOPIC_HEADER.match(doc["text"]):
            stop = "new_topic"
        elif LOCAL_SCOPE_TERM.search(doc["text"][:60]):
            stop = "local_scope"
        else:
            stop = None
        if stop:
            yield doc, stop
            return
        seen += 1
        yield doc, None


def expand(candidates, docs):
    """Return the candidates plus context passages, and the audit records of what was added."""
    order = {doc["id"]: i for i, doc in enumerate(docs)}
    present = {c["id"] for c in candidates}
    added, audit = [], []
    for trigger in candidates:
        if trigger["id"] not in order or not is_trigger(trigger):
            continue
        for doc, stop in following(docs, order[trigger["id"]]):
            if stop:
                audit.append({"trigger_passage_id": trigger["id"], "stopped_at": doc["id"], "reason": stop})
                break
            if doc["id"] in present:
                continue
            present.add(doc["id"])
            added.append({**doc, "retrieval_method": "context_expansion", "trigger_passage_id": trigger["id"],
                          "relationship": "follows_causal_lead_in", "document_order": order[doc["id"]] + 1})
            audit.append({"trigger_passage_id": trigger["id"], "added": doc["id"], "document_order": order[doc["id"]] + 1})
    return candidates + added, audit
