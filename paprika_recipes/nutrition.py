from decimal import ROUND_HALF_UP, Decimal
from typing import List, Optional, Tuple, cast

from .types import Nutrition

# (key, label, unit, decimal places, indented under the preceding line)
NUTRITIONAL_INFO_LINES: List[Tuple[str, str, str, int, bool]] = [
    ("calories", "Calories", "", 0, False),
    ("total_fat", "Fat", "g", 1, False),
    ("saturated_fat", "Saturated fat", "g", 1, True),
    ("trans_fat", "Trans fat", "g", 1, True),
    ("cholesterol", "Cholesterol", "mg", 1, False),
    ("sodium", "Sodium", "mg", 1, False),
    ("total_carbohydrate", "Carbohydrates", "g", 1, False),
    ("dietary_fiber", "Fiber", "g", 1, True),
    ("total_sugars", "Sugar", "g", 1, True),
    ("protein", "Protein", "g", 1, False),
]


def format_amount(value: float, places: int) -> str:
    """Round half-up to exactly `places` decimals with thousands separators."""
    quantized = Decimal(str(value)).quantize(
        Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP
    )
    return f"{quantized:,.{places}f}"


def format_nutritional_info(nutrition: Nutrition, servings: Optional[str]) -> str:
    """Render structured nutrition as the text shown when no table is available.

    Values that are unset are omitted.
    """
    header: List[str] = []
    if nutrition.get("serving_size"):
        header.append(f"**Portion size:** {nutrition['serving_size']}")
    if servings:
        header.append(f"**Servings per recipe:** {servings}")

    body: List[str] = []
    for key, label, unit, places, indented in NUTRITIONAL_INFO_LINES:
        value = cast(Optional[float], nutrition.get(key))
        if value is None:
            continue
        amount = format_amount(value, places)
        if unit:
            amount = f"{amount} {unit}"
        body.append(f"|    {label}: {amount}" if indented else f"**{label}:** {amount}")

    return "\n\n".join("\n".join(lines) for lines in [header, body] if lines)
