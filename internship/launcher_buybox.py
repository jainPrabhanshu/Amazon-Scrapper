def main():
    proxy_type = "None"
    from buybox.main import main as buybox_main
    buybox_main(proxy_type)
    from buybox.main import write
    write()

if __name__ == "__main__":
    main()
