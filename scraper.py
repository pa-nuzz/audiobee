import json

from playwright.sync_api import sync_playwright, Page


def scrape_entertainment_news(page: Page) -> list[dict]:
    """Scrape entertainment news from ekantipur.com.

    Returns the top 5 articles as a list of dicts with keys:
    title, image_url, category, author.
    """
    page.goto("https://ekantipur.com/entertainment")
    page.wait_for_load_state("networkidle")

    cards = page.query_selector_all("div.category")
    articles = []

    for card in cards[:5]:
        # Title
        title_el = card.query_selector("h2")
        title = title_el.inner_text().strip() if title_el else None

        # Image
        img_el = card.query_selector("img.loaded")
        image_url = img_el.get_attribute("src") if img_el else None

        # Author (may not exist on every card)
        author_el = card.query_selector(".author-name")
        author = author_el.inner_text().strip() if author_el else None

        articles.append({
            "title": title,
            "image_url": image_url,
            "category": "मनोरञ्जन",
            "author": author,
        })

    return articles


def scrape_cartoon_of_the_day(page: Page) -> dict | None:
    """Scrape the cartoon of the day from ekantipur.com homepage.

    Returns a dict with keys: title, image_url, author.
    Returns None if the cartoon slider is not found.
    """
    page.goto("https://ekantipur.com")
    page.wait_for_load_state("networkidle")

    # Scroll down to trigger lazy-loaded content
    page.evaluate("window.scrollBy(0, 800)")
    page.wait_for_timeout(2000)

    slider = page.query_selector(".cartoon-slider")
    if not slider:
        return None

    active_slide = slider.query_selector(".swiper-slide-active")
    if not active_slide:
        return None

    # Image URL from the anchor's href
    link_el = active_slide.query_selector("a.loading-img")
    image_url = link_el.get_attribute("href") if link_el else None

    # Title from the img alt attribute
    img_el = active_slide.query_selector("img")
    title = img_el.get_attribute("alt") if img_el else None

    return {
        "title": title,
        "image_url": image_url,
        "author": None,
    }


if __name__ == "__main__":
    with sync_playwright() as pw:
        print("[1/5] Launching browser...")
        browser = pw.chromium.launch(headless=False)
        page = browser.new_page()

        print("[2/5] Navigating to ekantipur.com...")
        page.goto("https://ekantipur.com")

        print("[3/5] Scraping entertainment news...")
        entertainment = scrape_entertainment_news(page)
        print(f"      Found {len(entertainment)} entertainment articles.")

        print("[4/5] Scraping cartoon of the day...")
        cartoon = scrape_cartoon_of_the_day(page)
        print(f"      Cartoon found: {cartoon is not None}")

        result = {
            "entertainment_news": entertainment,
            "cartoon_of_the_day": cartoon,
        }

        print("[5/5] Saving results to output.json...")
        with open("output.json", "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print("      Done! Results saved to output.json")

        browser.close()
