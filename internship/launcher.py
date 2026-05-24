def main():
    choice = int(input("""Choose one of the following
1. Scrape
2. Write
3. Order status
> """))
    if choice == 1:
        proxy_type = "None"

        choice = int(input("""Choose one of the following
1. Buybox
2. Ranking
3. Exit
> """))
        if choice == 1:
            from buybox.main import main as buybox_main
            buybox_main(proxy_type)
        elif choice == 2:
            from ranking_no_history.main import main as ranking_main
            ranking_main(proxy_type)
        else:
            print("Goodbye")
    elif choice == 2:
        choice = int(input("""Choose one of the following
1. Buybox
2. Ranking
3. Exit
> """))
        if choice == 1:
            from buybox.main import write
            write()
        if choice == 2:
            from ranking_no_history.main import write
            write()
        else:
            print("Goodbye")
    elif choice == 3:
        choice = int(input("""Choose one of the following
1. Generate new report
2. Use old report
3. Exit
> """))
        if choice == 1:
            from api.order_status_for_sheets import main
            main(True)
        elif choice == 2:
            from api.order_status_for_sheets import main
            main(False)
        else:
            print("Goodbye")


if __name__ == "__main__":
    main()
