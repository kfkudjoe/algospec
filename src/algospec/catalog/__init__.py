"""algospec.catalog — Python package dependency surface for apps.

Source attribution
------------------
One-way from the madp KB pilot (two-pointers under catalog/b2/two-pointers/).
Product catalog is the **Python SoT for apps** (traceviz, drilldeck, tests).
Never dual-write product content back into the KB. Never ship REF PDFs.

Public API
----------
- models: Case, Category, TraceEvent
- registry: list_categories, get_category, list_cases, get_case
"""

from algospec.catalog.models import Case, Category, TraceEvent
from algospec.catalog.registry import (
    get_case,
    get_category,
    list_cases,
    list_categories,
)

__all__ = [
    "Case",
    "Category",
    "TraceEvent",
    "list_categories",
    "get_category",
    "list_cases",
    "get_case",
]
