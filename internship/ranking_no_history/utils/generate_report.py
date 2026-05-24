from api.ranking_keyword_search_volume import main as keyword_report
from ranking_no_history.globals import parent_child_mapping, sanitized_data, compitition_asins


def download_report():
    asins = set()
    for parent in sanitized_data:
        if parent in parent_child_mapping:
            for child in parent_child_mapping[parent]:
                asins.add(child)
        else:
            print(f"{parent} not found in parent-child mapping")
        if parent in compitition_asins:
            for compi_asin in compitition_asins:
                asins.add(compi_asin)
        else:
            print(f"{parent} not found in Compitition mapping")

    keyword_report(list(asins))
