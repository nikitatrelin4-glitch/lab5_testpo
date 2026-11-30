from pathlib import Path

from playwright.sync_api import Page, expect


BASE_URL = "https://www.saucedemo.com/"
ARTIFACTS = Path(__file__).parent / "artifacts"
ARTIFACTS.mkdir(exist_ok=True)


def save_screenshot(page: Page, filename: str) -> None:
    """Сохраняет скриншот текущего состояния страницы для отчёта."""
    page.screenshot(path=str(ARTIFACTS / filename), full_page=True)


def test_login_page_is_displayed(page: Page):
    """Проверка отображения полей логина, пароля и кнопки входа."""
    page.goto(BASE_URL)

    expect(page.locator('[data-test="username"]')).to_be_visible()
    expect(page.locator('[data-test="password"]')).to_be_visible()
    expect(page.locator('[data-test="login-button"]')).to_be_visible()

    save_screenshot(page, "01_login_page.png")


def test_successful_login(page: Page):
    """Проверка успешной авторизации тестового пользователя."""
    page.goto(BASE_URL)

    page.locator('[data-test="username"]').fill("standard_user")
    page.locator('[data-test="password"]').fill("secret_sauce")
    page.locator('[data-test="login-button"]').click()

    expect(page).to_have_url("https://www.saucedemo.com/inventory.html")
    expect(page.locator('[data-test="inventory-container"]')).to_be_visible()

    save_screenshot(page, "02_inventory_after_login.png")


def test_add_product_to_cart(page: Page):
    """Проверка добавления рюкзака в корзину и счётчика корзины."""
    page.goto(BASE_URL)

    page.locator('[data-test="username"]').fill("standard_user")
    page.locator('[data-test="password"]').fill("secret_sauce")
    page.locator('[data-test="login-button"]').click()

    expect(page.locator('[data-test="inventory-container"]')).to_be_visible()
    page.locator('[data-test="add-to-cart-sauce-labs-backpack"]').click()

    expect(page.locator('[data-test="shopping-cart-badge"]')).to_have_text("1")
    save_screenshot(page, "03_product_added_badge_1.png")


def test_product_is_displayed_in_cart(page: Page):
    """Проверка перехода в корзину и наличия добавленного товара."""
    page.goto(BASE_URL)

    page.locator('[data-test="username"]').fill("standard_user")
    page.locator('[data-test="password"]').fill("secret_sauce")
    page.locator('[data-test="login-button"]').click()

    page.locator('[data-test="add-to-cart-sauce-labs-backpack"]').click()
    expect(page.locator('[data-test="shopping-cart-badge"]')).to_have_text("1")

    page.locator('[data-test="shopping-cart-link"]').click()

    expect(page).to_have_url("https://www.saucedemo.com/cart.html")
    expect(page.get_by_text("Sauce Labs Backpack", exact=True)).to_be_visible()

    save_screenshot(page, "04_cart_with_backpack.png")


def test_login_with_invalid_password(page: Page):
    """Проверка сообщения об ошибке при неправильном пароле."""
    page.goto(BASE_URL)

    page.locator('[data-test="username"]').fill("standard_user")
    page.locator('[data-test="password"]').fill("wrong_password")
    page.locator('[data-test="login-button"]').click()

    error_message = page.locator('[data-test="error"]')
    expect(error_message).to_be_visible()
    expect(error_message).to_contain_text("Username and password do not match")

    save_screenshot(page, "05_invalid_password_error.png")
