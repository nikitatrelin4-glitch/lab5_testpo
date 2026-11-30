"""Отдельная демонстрация задания 7: этот тест должен завершиться FAIL.

Файл специально назван без префикса test_, поэтому не входит в обычный
набор pytest. Запускать только отдельно командой:
    python -m pytest -v failure_demo.py
"""
from playwright.sync_api import Page, expect


def test_successful_login_with_intentionally_wrong_expected_url(page: Page):
    page.goto("https://www.saucedemo.com/")
    page.locator('[data-test="username"]').fill("standard_user")
    page.locator('[data-test="password"]').fill("secret_sauce")
    page.locator('[data-test="login-button"]').click()

    # Намеренно неправильный ожидаемый адрес для демонстрации диагностики.
    expect(page).to_have_url("https://www.saucedemo.com/incorrect.html")
