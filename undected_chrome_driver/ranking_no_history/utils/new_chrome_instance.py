import undetected_chromedriver as uc


def new_instance(pincode: str) -> uc.Chrome:
    options = uc.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument(f"--user-data-dir=/tmp/uc_profile_{pincode}")
    new_instance = uc.Chrome(options=options, use_subprocess=True, keep_alive=True)
    return new_instance
