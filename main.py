from playwright.sync_api import sync_playwright 
from playwright.sync_api import TimeoutError
from seleniumbase import sb_cdp
from bs4 import BeautifulSoup

PROFILE_DIR = "/Users/ElgineTham/Desktop/Fatty_On_A_Budget/chrome_profiles"

sb = sb_cdp.Chrome(user_data_dir=PROFILE_DIR)
endpoint_url = sb.get_endpoint_url()

def login_once(profile_dir: str, url: str, platform_name: str) -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(endpoint_url)
        context = browser.contexts[0]
        page = context.pages[0]
        page.goto(url, wait_until="domcontentloaded")

        print(f"\n[{platform_name}] Browser opened.")
        print(f"[{platform_name}] Log in manually if needed.")
        page.wait_for_load_state("domcontentloaded")

        stores = None

        while True:
            restaurant = input(f"[{platform_name}] Type in name of restaurant: ")
            search_box = page.get_by_label("Store search")
            search_box.wait_for(state="visible")
            search_box.fill(restaurant)
            page.wait_for_timeout(500)
            search_box.press("Enter")
            page.wait_for_load_state("domcontentloaded")
            try:
                all_button = page.get_by_role("button", name="All")
                all_button.wait_for(state="visible", timeout=50)
                all_button.click()
                page.wait_for_load_state("load")
            except TimeoutError:
                pass
            stores = page.locator('[data-telemetry-id="store.name"]')
            page.wait_for_timeout(500)
            if stores.nth(0).inner_text().casefold() == restaurant.casefold():
                break
        
        first_store = stores.nth(0)
        with context.expect_page() as new_page_info:
            first_store.locator("xpath=ancestor::a").click()

        new_page = new_page_info.value
        new_page.wait_for_load_state("domcontentloaded")
        page = new_page
        search_bar = page.locator("#item-search-field").first
        while True:
            add = input(f"[{platform_name}] Would you like to add an item (Y/N): ")
            if add == 'N' or add == 'n':
                break
            item_name = input(f"[{platform_name}] What item would you like: ")
            search_bar.fill(item_name)
            search_bar.press("Enter")
            page.wait_for_load_state("domcontentloaded")
            try: 
                item_button = page.get_by_role("button", name=item_name.casefold())
                item_button.wait_for(state="visible", timeout=1000)
                item_button.first.click()
            except TimeoutError:
                print("Item not found!")
                continue
            # quantity = int(input(f"[{platform_name}] Enter quantity: "))
            # for i in range(quantity - 1):
            #     item
            page.wait_for_load_state("load")
            add_to_cart = page.get_by_test_id("AddToCartButtonSeoOptimization")
            add_to_cart.click()

        cart_button = page.get_by_test_id("OrderCartIconButton")
        cart_button.click()
        continue_button = page.get_by_test_id("CheckoutButton")
        continue_button.click()
        page.wait_for_load_state("domcontentloaded")

        subtotal_row = page.get_by_test_id("Subtotal")
        subtotal_prices = subtotal_row.locator("text=/\\$\\s*\\d/")
        subtotal = subtotal_prices.last.inner_text()
        print(f"Subtotal: {subtotal}")

        delivery_fee_row = page.get_by_test_id("Delivery Fee")
        delivery_fee_prices = delivery_fee_row.locator("text=/\\$\\s*\\d/")
        delivery_fee = delivery_fee_prices.last.inner_text()
        print(f"Delivery Fee: {delivery_fee}")

        fees_and_tax_row = page.get_by_test_id("Fees & Estimated Tax")
        fees_and_tax_prices = fees_and_tax_row.locator("text=/\\$\\s*\\d/")
        fees_and_tax = fees_and_tax_prices.last.inner_text()
        print(f"Fees & Estimated Tax: {fees_and_tax}")

        discount_row = page.get_by_test_id("Discount")
        discount_prices = discount_row.locator("text=/\\-?\\$\\s*\\d/")
        discount = discount_prices.last.inner_text()
        print(f"Discount: {discount}")
        total = float(subtotal[1:]) + float(delivery_fee[1:]) + float(fees_and_tax[1:]) - float(discount[2:])
        print(total)

        # FOR PLACING ORDER
        # order_button = page.get_by_test_id("PlaceOrderButton")
        # order_button.click()
        browser.close()

if __name__ == "__main__":
    login_once("profiles/doordash", "https://www.doordash.com/", "Doordash")