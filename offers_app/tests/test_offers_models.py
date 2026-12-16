def test_offer_str(offer):
    assert str(offer) == "Graphic Design Package"


def test_offer_detail_str(offer):
    assert (
        str(offer.details.get(offer_type="basic")) == "Graphic Design Package (basic)"
    )
