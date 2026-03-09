# app/services/section_detector/splitter.py

import re
from typing import Dict, List


def split_on_headings(
    block: Dict,
    headings_by_page: Dict[int, List[Dict]]
) -> List[Dict]:
   
    text = block["text"]
    page = block["page"]

    if page not in headings_by_page:
        return [{**block, "type": "body"}]

    anchors = []
    for h in headings_by_page[page]:
        pattern = re.compile(
            rf"\b{re.escape(h['heading_id'])}\.\s+"
            rf"{re.escape(h['title'])}\.?\b"
        )
        anchors.append((pattern, h))

    matches = []
    for pattern, heading in anchors:
        m = pattern.search(text)
        if m:
            matches.append((m.start(), m, heading))

    if not matches:
        return [{**block, "type": "body"}]

    matches.sort(key=lambda x: x[0])

    results = []
    cursor = 0

    for _, match, heading in matches:
        before = text[cursor:match.start()].strip()
        if before:
            results.append({
                **block,
                "text": before,
                "type": "body"
            })

        # Heading includes trailing dot now
        results.append({
            **block,
            "type": "heading",
            "heading_id": heading["heading_id"],
            "title": heading["title"],
            "text": match.group()
        })

        cursor = match.end()

    after = text[cursor:].strip()
    if after:
        results.append({
            **block,
            "text": after,
            "type": "body"
        })

    return results
