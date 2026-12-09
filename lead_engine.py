"""Small, deterministic helpers for the Lagos realtor lead funnel."""

from __future__ import annotations

from typing import Any


PROPERTIES = (
    {"code": "LAG-01", "type": "2-bed apartment", "area": "Lekki Phase 1", "price": "₦4.5m/year", "status": "Sample listing"},
    {"code": "LAG-02", "type": "3-bed apartment", "area": "Ikeja GRA", "price": "₦6.0m/year", "status": "Sample listing"},
    {"code": "LAG-03", "type": "4-bed terrace", "area": "Ajah", "price": "₦85m purchase", "status": "Sample listing"},
    {"code": "LAG-04", "type": "serviced apartment", "area": "Ikoyi", "price": "₦12m/year", "status": "Sample listing"},
)


def property_catalog() -> tuple[dict[str, str], ...]:
    return PROPERTIES


def format_properties(properties: tuple[dict[str, str], ...]) -> str:
    lines = ["Sample Lagos listings", "", "Prices and availability are confirmed by the realtor."]
    for item in properties:
        lines.append(f"\n{item['code']} · {item['type']}\n{item['area']} · {item['price']}\n{item['status']}")
    lines.append("\nUse /find to tell us what you need and request a viewing.")
    return "\n".join(lines)


def valid_choice(value: str, choices: set[str]) -> bool:
    return value.casefold().strip() in choices


def format_admin_lead(lead: dict[str, Any]) -> str:
    answers = lead.get("answers", {})
    return "\n".join(
        [
            "NEW LAGOS PROPERTY LEAD",
            f"Reference: {lead.get('lead_id', '')}",
            f"Telegram: {lead.get('username', '')} (chat {lead.get('chat_id', '')})",
            "",
            f"Area: {answers.get('location', '')}",
            f"Property type: {answers.get('property_type', '')}",
            f"Budget: {answers.get('budget', '')}",
            f"Timeline: {answers.get('timeline', '')}",
            f"Preferred viewing: {answers.get('viewing_time', '')}",
            f"Contact: {answers.get('contact', '')}",
            "",
            "Reply to the lead promptly and update the lead record outside Telegram.",
        ]
    )
