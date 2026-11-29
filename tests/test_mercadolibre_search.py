import pytest
from playwright.sync_api import sync_playwright, Page


@pytest.fixture(scope="function")
def page():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1366, "height": 768},
            locale="es-CO",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        )
        page = context.new_page()
        yield page
        browser.close()


def cerrar_modales_iniciales(page: Page) -> None:
    selectores = [
        "button[data-testid='action:understood-button']",
        "button:has-text('Aceptar cookies')",
        "button:has-text('Entendido')",
    ]
    for selector in selectores:
        boton = page.locator(selector)
        if boton.count() > 0 and boton.first.is_visible():
            boton.first.click()
            break


@pytest.mark.parametrize("termino", ["audifonos boss", "audifonos bose"])
def test_busqueda_audifonos_mercadolibre(page: Page, termino: str):
    page.goto("https://www.mercadolibre.com.co/", wait_until="domcontentloaded")
    cerrar_modales_iniciales(page)

    input_busqueda = page.locator("input.nav-search-input, input[name='as_word'], input#cb1-edit").first
    input_busqueda.wait_for(state="visible", timeout=15000)
    input_busqueda.fill(termino)
    input_busqueda.press("Enter")

    page.wait_for_load_state("domcontentloaded")
    resultados = page.locator("li.ui-search-layout__item, div.andes-card, ol.ui-search-layout li")
    resultados.first.wait_for(state="visible", timeout=15000)

    total = resultados.count()
    assert total > 0, f"No se encontraron resultados para '{termino}'"
    assert "mercadolibre.com.co" in page.url
