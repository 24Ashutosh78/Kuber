import re
from .quantity_parser import WORDS, UNIT_LOOKUP, parse_quantity

CORRECTION_RE = re.compile(r"\b(?:nahi|nahin|matlab|actually|no)\b|नहीं|नहि", re.I)

def _quantity_matches(transcript: str):
    number = (
        r"(?<![A-Za-z0-9_])(?:"
        + "|".join(re.escape(w) for w in sorted(WORDS, key=len, reverse=True))
        + r"|\d+(?:[.,]\d+)?)(?![A-Za-z0-9_])"
    )
    unit = "|".join(re.escape(x) for x in sorted(UNIT_LOOKUP, key=len, reverse=True))
    pattern = re.compile(number + r"(?:\s+(?:" + unit + r"))?", re.I)
    return list(pattern.finditer(transcript))

def _aliases(product):
    values = [product.name]
    raw = product.aliases or ""
    values.extend(x.strip() for x in re.split(r"[,;|]", raw) if x.strip())
    return [x.lower() for x in values if x]

def _match_product(text, products):
    lowered = text.lower()
    matches = []
    for product in products:
        for alias in _aliases(product):
            if re.search(r"(?<!\w)" + re.escape(alias) + r"(?!\w)", lowered):
                matches.append((len(alias), product))
    if not matches:
        return None, False
    matches.sort(key=lambda x: x[0], reverse=True)
    best_len = matches[0][0]
    best_products = {m[1].id: m[1] for m in matches if m[0] == best_len}
    if len(best_products) != 1:
        return None, True
    return next(iter(best_products.values())), False

def interpret_transcript(transcript: str, products, action: str = "stock_out"):
    if action not in {"stock_out", "stock_in", "unmet_demand"}:
        raise ValueError("Unsupported action. Use stock_out, stock_in, or unmet_demand.")

    matches = _quantity_matches(transcript)
    if not matches:
        return [], False

    candidates = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(transcript)
        chunk = transcript[match.start():end].strip(" ,.")
        parsed = parse_quantity(chunk)
        if not parsed:
            continue

        product_phrase = chunk[len(parsed.source_text):].strip(" ,.")
        product, ambiguous = _match_product(product_phrase, products)

        if ambiguous:
            item = {
                "product_id": None, "product_name": None,
                "quantity": parsed.normalized_value, "unit": parsed.normalized_unit,
                "action": action, "status": "needs_verification",
                "source_text": chunk,
                "message": "More than one product matches this name. Please choose the exact product."
            }
        elif product is None:
            item = {
                "product_id": None, "product_name": None,
                "quantity": parsed.normalized_value, "unit": parsed.normalized_unit,
                "action": action, "status": "needs_verification",
                "source_text": chunk,
                "message": "Product not found in catalogue. Add an alias or select a product."
            }
        else:
            item = {
                "product_id": product.id, "product_name": product.name,
                "quantity": parsed.normalized_value, "unit": parsed.normalized_unit,
                "action": action, "status": "ready",
                "source_text": chunk,
                "message": "Product and quantity matched. Review before confirming."
            }

        # Store the text between this quantity and the next one. A correction
        # marker here links the next quantity to the previous mention.
        gap = transcript[match.end():matches[index + 1].start()] if index + 1 < len(matches) else ""
        candidates.append({"item": item, "correction_before_next": bool(CORRECTION_RE.search(gap))})

    # A correction replaces the immediately preceding mention only when both
    # mentions resolve to the same known product. Otherwise keep both and let
    # the shopkeeper verify rather than silently discard a possible item.
    filtered = []
    for candidate in candidates:
        item = candidate["item"]
        if filtered:
            previous = filtered[-1]
            same_known_product = (
                previous["product_id"] is not None
                and previous["product_id"] == item["product_id"]
            )
            if previous.pop("_correction_before_next", False) and same_known_product:
                filtered[-1] = item
                filtered[-1]["message"] = "Correction detected. Use this latest quantity; review before confirming."
                continue
            previous.pop("_correction_before_next", None)

        item["_correction_before_next"] = candidate["correction_before_next"]
        filtered.append(item)

    if filtered:
        filtered[-1].pop("_correction_before_next", None)

    ready = bool(filtered) and all(x["status"] == "ready" for x in filtered)
    return filtered, ready
