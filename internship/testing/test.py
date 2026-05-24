import httpx
import json
from parsel import Selector
from ranking_no_history.utils.remove_emojis import remove_emojis
from ranking_no_history.globals import parent_child_mapping
from ranking_no_history.utils.adjust_rank import adjust_rank
from ranking_no_history.globals import final_data

#%%

def parse_one_page(page_source, keyword, page, pincode, found):
    selector = Selector(remove_emojis(page_source))
    output = []
    extra = {}
    if page == 1:
        divs = selector.css('div[data-component-type="s-search-result"]')
        for i, div in enumerate(divs[4:9]):
            delivery = div.css('div[data-cy="delivery-recipe"] span.a-text-bold')
            normal_delivery = ""
            fastest_delivery = ""
            if len(delivery) > 0:
                normal_delivery = delivery[0].css("::text").get() or ""
            if len(delivery) > 1:
                fastest_delivery = delivery[1].css("::text").get() or ""
            extra[f"norm{i}"] = normal_delivery
            extra[f"fast{i}"] = fastest_delivery

    for i, parent_asin in enumerate(final_data[keyword]):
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
                    "pincode": pincode,
                    "keyword": keyword,
                    "parent_asin": parent_asin,
                    "asin": child_asin,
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
    return output, extra


# %%
data = httpx.get(
    "https://www.amazon.in/s?k=water+bottles&page=2",
    # proxies={"http": "127.0.0.1:9080", "https": "127.0.0.1:9080"},
).text
# with open("temp.html", "r") as f:
#     data = f.read()

# %%
res = parse_one_page(
    data, "water bottles", 1, "160047", [False, False, False, False, False]
)
print(json.dumps(res, indent=2))
