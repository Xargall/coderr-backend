def test_offer_str(offer):
    assert str(offer) == "Graphic Design Package"


def test_offer_detail_str(offer):
    detail = offer.details.get(offer_type="basic")
    assert str(detail) == "Graphic Design Package (basic)"
