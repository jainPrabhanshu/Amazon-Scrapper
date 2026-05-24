def adjust_rank(href: str, page):
    try:
        rank = int(href)
        if page == 1:
            if rank <= 4 or (rank >= 21 and rank <= 24):
                return 0

            if rank <= 20:
                rank -= 4
            elif rank > 24 and rank <= 56:
                rank -= 8

        if page == 2:
            if (rank >= 49 and rank <= 52) or (rank >= 69 and rank <= 72):
                return 0

            if rank <= 68:
                rank -= 4
            elif rank > 72 and rank <= 104:
                rank -= 8

    except Exception as e:
        print(e)
        rank = int(href)

    return rank
