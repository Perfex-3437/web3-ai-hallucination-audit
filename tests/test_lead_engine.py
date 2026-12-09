from lead_engine import format_admin_lead, format_properties, property_catalog, valid_choice


def test_catalog_is_present_and_formatted() -> None:
    text = format_properties(property_catalog())
    assert "Lekki Phase 1" in text
    assert "/find" in text


def test_property_type_validation_is_case_insensitive() -> None:
    assert valid_choice(" Apartment ", {"apartment", "house"})
    assert not valid_choice("office", {"apartment", "house"})


def test_admin_message_contains_qualification_answers() -> None:
    lead = {
        "lead_id": "lead-test",
        "chat_id": 123,
        "username": "@buyer",
        "answers": {
            "location": "Yaba",
            "property_type": "apartment",
            "budget": "₦3m/year",
            "timeline": "within 30 days",
            "viewing_time": "Saturday 11am",
            "contact": "+2348000000000",
        },
    }
    text = format_admin_lead(lead)
    assert "Yaba" in text
    assert "Saturday 11am" in text
    assert "+2348000000000" in text
