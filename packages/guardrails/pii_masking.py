from __future__ import annotations

import pycountry
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine

_analyzer = AnalyzerEngine()
_anonymizer = AnonymizerEngine()

# Country/region-level names are not PII (they're not identifying any individual or
# account) but Presidio's spaCy-backed LOCATION recognizer flags them anyway since
# spaCy NER doesn't distinguish GPE granularity. Filter these out; finer-grained
# locations (addresses, cities) still get masked.
_COUNTRY_NAMES = {c.name.lower() for c in pycountry.countries} | {
    c.official_name.lower() for c in pycountry.countries if hasattr(c, "official_name")
} | {"us", "u.s.", "u.s.a.", "usa", "uk", "u.k."}


def _is_country_false_positive(result, text: str) -> bool:
    if result.entity_type != "LOCATION":
        return False
    span = text[result.start : result.end].strip().lower()
    span = span.removeprefix("the ")
    return span in _COUNTRY_NAMES


def mask_pii(text: str) -> tuple[str, list[str]]:
    """Returns (masked_text, list_of_entity_types_found)."""
    results = _analyzer.analyze(text=text, language="en")
    results = [r for r in results if not _is_country_false_positive(r, text)]
    if not results:
        return text, []
    anonymized = _anonymizer.anonymize(text=text, analyzer_results=results)
    entity_types = sorted({r.entity_type for r in results})
    return anonymized.text, entity_types
