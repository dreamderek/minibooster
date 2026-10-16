from pathlib import Path
from playwright.sync_api import sync_playwright


URL = "https://minibooster.metamath.com.tw/"
RUN_DIR = Path(__file__).resolve().parent
SCREENSHOTS = RUN_DIR / "screenshots"
LOG = RUN_DIR / "final_script_log.txt"


def log(message: str) -> None:
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def main() -> None:
    LOG.write_text("", encoding="utf-8")
    asset_responses: list[tuple[int, str]] = []
    failed_requests: list[str] = []
    console_errors: list[str] = []

    with sync_playwright() as playwright:
        browser = playwright.firefox.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 1800})

        def track_response(response):
            if "Advertisement" in response.url:
                asset_responses.append((response.status, response.url))

        page.on("response", track_response)
        page.on("requestfailed", lambda request: failed_requests.append(f"{request.url} :: {request.failure}"))
        page.on("console", lambda message: console_errors.append(message.text) if message.type == "error" else None)

        page.goto(URL, wait_until="networkidle", timeout=60000)
        page.locator('input[name="answer"]').first.check()
        page.locator("#submitBtn").click()
        page.locator("#goToAdBtn").wait_for(state="visible", timeout=10000)
        page.locator("#goToAdBtn").click()
        page.wait_for_timeout(1000)

        metrics = page.evaluate("""() => {
            const button = document.querySelector('.ad-button');
            const link = document.querySelector('#adLink');
            const panel = document.querySelector('.ad-page frame-panel');
            const buttonRect = button?.getBoundingClientRect();
            const linkRect = link?.getBoundingClientRect();
            const panelRect = panel?.getBoundingClientRect();
            return {
                pageScrollLeft: document.querySelector('#pages')?.scrollLeft,
                viewportWidth: window.innerWidth,
                viewportHeight: window.innerHeight,
                button: buttonRect && { left: buttonRect.left, right: buttonRect.right, top: buttonRect.top, bottom: buttonRect.bottom, width: buttonRect.width, height: buttonRect.height },
                link: linkRect && { left: linkRect.left, right: linkRect.right, top: linkRect.top, bottom: linkRect.bottom },
                panel: panelRect && { left: panelRect.left, right: panelRect.right, top: panelRect.top, bottom: panelRect.bottom },
                images: [...document.images].map(image => ({ src: image.currentSrc || image.src, complete: image.complete, naturalWidth: image.naturalWidth, naturalHeight: image.naturalHeight }))
            };
        }""")
        page.screenshot(path=str(SCREENSHOTS / "final_execution_1_third_page.png"))
        log(f"step 1 action: navigated to third page; metrics={metrics}")
        log(f"step 2 action: advertisement responses={asset_responses}")
        log(f"step 3 action: failed requests={failed_requests}")
        log(f"final datum: console errors={console_errors}")
        browser.close()


if __name__ == "__main__":
    main()
