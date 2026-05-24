from parsel import Selector


def get_info(selector: Selector, other_seller: Selector | None = None) -> dict:
    form = selector.css("form#addToCart")

    if form is not None:
        price = (form.css("span.a-offscreen::text").get() or "").strip()
        seller = (form.css("a#sellerProfileTriggerId::text").get() or "").strip()
        fullfilment_text = (form.css("div#fulfillerInfoFeature_feature_div span.a-size-small.a-color-tertiary::text").get() or "").strip()
        fullfilment = "MFN" if "delivered by" in fullfilment_text.lower() else "FBA"
        normal_delivery = (
            form.css(
                "div#mir-layout-DELIVERY_BLOCK-slot-PRIMARY_DELIVERY_MESSAGE_LARGE span.a-text-bold::text"
            ).get()
            or ""
        ).strip()
        fastest_delivery = (
            form.css(
                "div#mir-layout-DELIVERY_BLOCK-slot-SECONDARY_DELIVERY_MESSAGE_LARGE span.a-text-bold::text"
            ).get()
            or ""
        ).strip()
    else:
        price = ""
        seller = "Out of stock"
        fullfilment = ""
        normal_delivery = ""
        fastest_delivery = ""

    limited_time_deal = selector.css("div#dealBadge_feature_div span") and "Yes" or "No"

    parent_asin_link = selector.css("div#twister_feature_div a::attr(href)").get()
    if parent_asin_link is not None:
        parent_asin = (parent_asin_link.split("twister_")[1]).split("?")[0]
    else:
        parent_asin = ""

    learn_more_tags = ""
    i = 0
    while True:
        tag = selector.css(f"a#aspect-button-0-{i}::attr(aria-label)").get()
        i += 1
        if tag is not None:
            learn_more_tags += tag + " - "
        else:
            break
    if learn_more_tags != "":
        learn_more_tags = (
            learn_more_tags[:-3]
            .replace("Positive aspect", "✓")
            .replace("Negative aspect", "✕")
        )

    breadcrums = "".join(
        selector.css("div#desktop-breadcrumbs_feature_div ::text").getall()
    ).strip()

    rating_sub_division = selector.css(
        "ul#histogramTable div.a-section.a-spacing-none.a-text-right.aok-nowrap::text"
    ).getall()
    if rating_sub_division is not None and len(rating_sub_division) > 4:
        star5 = rating_sub_division[0]
        star4 = rating_sub_division[1]
        star3 = rating_sub_division[2]
        star2 = rating_sub_division[3]
        star1 = rating_sub_division[4]
    else:
        star5 = ""
        star4 = ""
        star3 = ""
        star2 = ""
        star1 = ""

    best_seller1 = ""
    best_seller2 = ""
    best_seller3 = ""
    ul = selector.css(
        "table#productDetails_detailBullets_sections1 ul.a-unordered-list.a-nostyle.a-vertical"
    )
    entries = ul.css("li")

    best_seller = [entry.css("::text").getall() for entry in entries[1:]]
    best_seller = ["".join(item).strip() for item in best_seller]

    if len(best_seller) >= 1:
        best_seller1 = best_seller[0]
    if len(best_seller) >= 2:
        best_seller2 = best_seller[1]
    if len(best_seller) >= 3:
        best_seller3 = best_seller[2]

    stars = (
        selector.css(
            "div#averageCustomerReviews span.a-size-small.a-color-base::text"
        ).get()
        or ""
    )
    total_ratings = (
        selector.css(
            "div#averageCustomerReviews span#acrCustomerReviewText::text"
        ).get()
        or ""
    )

    other_sellers = ""
    num_other_sellers = 0
    if other_seller is not None:
        # Select the offer list container
        offers = other_seller.css("div#aod-offer-list > div > div")

        for offer in offers:
            offer_seller = offer.css("a.a-size-small.a-link-normal::text").get() or ""
            offer_fullfilment_text = offer.css("div#aod-offer-shipsFrom span.a-size-small.a-color-tertiary::text").get() or ""
            offer_fullfilment = "MFN" if "delivered by" in offer_fullfilment_text.lower() else "FBA"
            offer_price = (
                "".join(
                    offer.css(
                        "span.a-price.aok-align-center.centralizedApexPricePriceToPayMargin ::text"
                    ).getall()
                )
                .strip()
            )

            offer_normal_delivery = (
                offer.css(
                    "div#mir-layout-DELIVERY_BLOCK-slot-PRIMARY_DELIVERY_MESSAGE_LARGE span.a-text-bold::text"
                ).get()
                or ""
            )

            offer_fastest_delivery = (
                offer.css(
                    "div#mir-layout-DELIVERY_BLOCK-slot-SECONDARY_DELIVERY_MESSAGE_LARGE span.a-text-bold::text"
                ).get()
                or ""
            )

            other_sellers += f"{offer_seller.strip()} - {offer_fullfilment.strip()} - {offer_price.strip()} - {offer_normal_delivery.strip()} - {offer_fastest_delivery.strip()}\n"
            num_other_sellers += 1

        other_sellers = other_sellers.strip()

    obj = {
        "price": price,
        "seller": seller,
        "fullfilment": fullfilment,
        "normal_delivery": normal_delivery,
        "fastest_delivery": fastest_delivery,
        "best_seller1": best_seller1,
        "best_seller2": best_seller2,
        "best_seller3": best_seller3,
        "stars": stars,
        "total_ratings": total_ratings,
        "limited_time_deal": limited_time_deal,
        "learn_more_tags": learn_more_tags,
        "star5": star5,
        "star4": star4,
        "star3": star3,
        "star2": star2,
        "star1": star1,
        "breadcrums": breadcrums,
        "parent_asin": parent_asin,
        "num_other_sellers": num_other_sellers,
        "other_sellers": other_sellers,
    }
    return obj

if __name__ == "__main__":
    from curl_cffi import get
    from parsel import Selector
    asin = "B0DR9BGVDJ"
    res = get(f"https://www.amazon.in/dp/{asin}")
    content_item = Selector(res.text)
    res = get(f"https://www.amazon.in/gp/product/ajax/ref=dp_aod_NEW_mbc?asin={asin}&experienceId=aodAjaxMain")
    content_others = Selector(res.text)
    obj = get_info(content_item, content_others)

