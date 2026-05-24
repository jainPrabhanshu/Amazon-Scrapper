def mapable_tuples(keywords, pincodes):
    f = []
    for pincode in pincodes:
        for keyword in keywords:
            f.append((pincode, keyword))
    return f
