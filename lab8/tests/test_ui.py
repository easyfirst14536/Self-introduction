import sys
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright, expect
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from ui_browser import launch
BASE="http://127.0.0.1:8010"
@pytest.fixture
def page():
    with sync_playwright() as p:
        b=launch(p); pg=b.new_page(); pg.goto(BASE,wait_until="load")
        yield pg
        b.close()
def test_login_success(page):
    page.fill("#username","tester"); page.fill("#password","secret123"); page.click("#login-btn")
    expect(page.locator("#login-msg")).to_have_attribute("data-state","ok")
def test_short_username(page):
    page.fill("#username","ab"); page.fill("#password","secret123"); page.click("#login-btn")
    expect(page.locator("#login-msg")).to_have_attribute("data-state","error")
def test_short_password(page):
    page.fill("#username","tester"); page.fill("#password","12345"); page.click("#login-btn")
    expect(page.locator("#login-msg")).to_have_attribute("data-state","error")
def test_username_boundary(page):
    page.fill("#username","abc"); page.fill("#password","123456"); page.click("#login-btn")
    expect(page.locator("#login-msg")).to_have_attribute("data-state","ok")
def test_list(page):
    expect(page.locator(".device-item")).to_have_count(2)
    expect(page.locator('[data-device-id="1"]')).to_have_count(1)
def test_refresh_slow(page):
    page.goto(BASE+"/?slow=1",wait_until="load"); page.click("#refresh-btn")
    expect(page.locator(".device-item")).to_have_count(2,timeout=2000)
