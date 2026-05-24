import os
from settings.config import APP_DIR

def remove_done(mapable_data, final_data, result):
    with open(os.path.join(APP_DIR,"ranking.txt"), "r") as f:
        done = eval(f.read())
        done_list = [(item["pincode"], item["keyword"], item["parent_asin"]) for item in done]

    remove_list = []

    for pincode, keyword in mapable_data:
        remove = True
        for asin in final_data[keyword]:
            if (pincode, keyword, asin) not in done_list:
                remove = False
                break
        if remove:
            remove_list.append((pincode, keyword))
            for asin in final_data[keyword]:
                result.put(done[done_list.index((pincode, keyword, asin))])


    for item in remove_list:
        mapable_data.remove(item)
