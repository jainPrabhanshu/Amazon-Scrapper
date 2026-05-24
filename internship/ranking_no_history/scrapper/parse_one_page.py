from parsel import Selector

from ranking_no_history.globals import parent_child_mapping, compitition_asins
from ranking_no_history.utils.adjust_rank import adjust_rank
from ranking_no_history.utils.remove_emojis import remove_emojis


def parse_one_page(page_source, work, keyword, page, pincode, found, compi_found):
    selector = Selector(remove_emojis(page_source))
    output = []
    extra = {}
    if page == 1:
        divs = selector.css('div[data-component-type="s-search-result"]')
        for i, div in enumerate(divs[4:9]):
            if i > 4:
                break
            delivery = div.css('div[data-cy="delivery-recipe"] span.a-text-bold')
            normal_delivery = ""
            fastest_delivery = ""
            if len(delivery) > 0:
                normal_delivery = delivery[0].css("::text").get() or ""
            if len(delivery) > 1:
                fastest_delivery = delivery[1].css("::text").get() or ""
            extra[f"norm{i}"] = normal_delivery
            extra[f"fast{i}"] = fastest_delivery

    for i, parent_asin in enumerate(work[pincode][keyword]):
        if found[i]:
            continue
        if parent_asin in parent_child_mapping:
            child_asins = parent_child_mapping[parent_asin]
        else:
            child_asins = [parent_asin]
        for child_asin in child_asins:
            done_parent = False
            boxes = selector.css(f'div[data-asin="{child_asin}"]')
            for res in boxes:
                rank = res.css(
                    "div.s-widget-container.s-spacing-small.s-widget-container-height-small.celwidget::attr(data-csa-c-pos)"
                ).get()
                if rank is not None:
                    organic_rank = adjust_rank(rank, page)
                    if not isinstance(organic_rank, int):
                        continue
                else:
                    continue

                sold = (
                    res.css(
                        "div.a-section.a-spacing-none.a-spacing-top-micro span.a-size-base.a-color-secondary::text"
                    ).get()
                    or ""
                )
                price = res.css("span.a-offscreen::text").get() or ""
                delivery = res.css('div[data-cy="delivery-recipe"] span.a-text-bold')
                normal_delivery = ""
                fastest_delivery = ""
                if len(delivery) > 0:
                    normal_delivery = delivery[0].css("::text").get() or ""
                if len(delivery) > 1:
                    fastest_delivery = delivery[1].css("::text").get() or ""

                ltd = (
                    "Yes"
                    if len(
                        res.css(
                            'div[data-cy="price-recipe"] span.a-badge-label-inner.a-text-ellipsis'
                        )
                    )
                    > 0
                    else "No"
                )

                obj = {
                    "keyword": keyword,
                    "parent_asin": parent_asin,
                    "asin": child_asin,
                    "competitor_entry": False,
                    "rank": organic_rank,
                    "sold": sold,
                    "price": price,
                    "normal_delivery": normal_delivery,
                    "fastest_delivery": fastest_delivery,
                    "ltd": ltd,
                }
                found[i] = True
                done_parent = True
                output.append(obj)
                break
            if done_parent:
                break
        for i, compi_asin in enumerate(compitition_asins[parent_asin]):
            boxes = selector.css(f'div[data-asin="{compi_asin}"]')
            for res in boxes:
                rank = res.css(
                    "div.s-widget-container.s-spacing-small.s-widget-container-height-small.celwidget::attr(data-csa-c-pos)"
                ).get()
                if rank is not None:
                    organic_rank = adjust_rank(rank, page)
                    if organic_rank == 0:
                        continue
                    if not isinstance(organic_rank, int):
                        continue
                else:
                    continue

                sold = (
                    res.css(
                        "div.a-section.a-spacing-none.a-spacing-top-micro span.a-size-base.a-color-secondary::text"
                    ).get()
                    or ""
                )
                price = res.css("span.a-offscreen::text").get() or ""
                delivery = res.css('div[data-cy="delivery-recipe"] span.a-text-bold')
                normal_delivery = ""
                fastest_delivery = ""
                if len(delivery) > 0:
                    normal_delivery = delivery[0].css("::text").get() or ""
                if len(delivery) > 1:
                    fastest_delivery = delivery[1].css("::text").get() or ""

                ltd = (
                    "Yes"
                    if len(
                        res.css(
                            'div[data-cy="price-recipe"] span.a-badge-label-inner.a-text-ellipsis'
                        )
                    )
                    > 0
                    else "No"
                )

                obj = {
                    "keyword": keyword,
                    "parent_asin": parent_asin,
                    "asin": compi_asin,
                    "rank": organic_rank,
                    "competitor_entry": True,
                    "sold": sold,
                    "price": price,
                    "normal_delivery": normal_delivery,
                    "fastest_delivery": fastest_delivery,
                    "ltd": ltd,
                }
                compi_found[parent_asin][i] = True
                output.append(obj)
                break


    return output, extra
