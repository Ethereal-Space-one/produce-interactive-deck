"""Exercise a local copy of the deck in an offline Chromium context (development only)."""

import argparse
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright


def rehearse(browser, url, width, height, reduced, frames):
    context = browser.new_context(offline=True, viewport={"width": width, "height": height},
                                  reduced_motion="reduce" if reduced else "no-preference")
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.on("request", lambda req: errors.append(req.url) if req.url != url else None)
    page.set_default_timeout(3000)
    page.goto(url)
    heading = page.get_by_role("heading", level=1)
    preview = page.get_by_role("button", name="试算另一条路")
    dialog = page.get_by_role("dialog")

    def click(name):
        page.get_by_role("button", name=name, exact=True).click()

    def frame(label):
        if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
            raise AssertionError(f"Horizontal overflow at {width}: {label}")
        if reduced and page.evaluate("document.getAnimations().length"):
            raise AssertionError("Reduced motion requested but an animation is running")
        if frames:
            page.screenshot(path=frames / f"{width}-{label}.png", animations="disabled", full_page=True)

    def scene(index, title, text):
        expect(page.locator("#count")).to_have_text(f"0{index} / 03")
        expect(heading).to_have_text(title)
        expect(page.locator("#detail")).to_contain_text(text)
        expect(dialog).not_to_be_visible()

    start = "哪条路能赶上末班船？"
    intro = "两班车都在 22:00 出发。码头 22:30 停止检票。"
    north = "北线，22:24 到达码头"
    south = "南线，22:36 到达码头"
    scene(1, start, intro)
    frame("1")
    # A complete route with no optional interaction.
    click("选北线 · 24 分钟")
    scene(2, north, "车程 24 分钟")
    expect(heading).to_be_focused()
    frame("2")
    click("到码头检票 →")
    scene(3, "赶上了，还有 6 分钟", "北线 22:24 抵达")
    frame("3")
    # A second tab starts fresh even while this one has a committed result.
    other = context.new_page()
    other.goto(url)
    expect(other.locator("#detail")).to_have_text(intro)
    expect(other.locator("#tracks .on")).to_have_count(0)
    click("改选路线")
    scene(1, start, "当前是北线")
    click("选南线 · 36 分钟")
    scene(2, south, "车程 36 分钟")
    expect(page.locator("#south.on")).to_have_count(1)
    # Keyboard and pointer closings must restore focus and the original route.
    for close_with in ("Escape", "button"):
        preview.focus()
        page.keyboard.press("Enter")
        expect(dialog).to_be_visible()
        expect(dialog).to_contain_text("22:24")
        expect(dialog).to_contain_text("仍在南线上")
        expect(dialog.get_by_role("button", name="关闭试算")).to_be_focused()
        frame("preview")
        if close_with == "Escape":
            page.keyboard.press("Escape")
        else:
            click("关闭试算")
        expect(preview).to_be_focused()
        scene(2, south, "车程 36 分钟")
        expect(page.locator("#south.on")).to_have_count(1)
    click("到码头检票 →")
    scene(3, "错过了，晚了 6 分钟", "南线 22:36 抵达")
    frame("changed")
    other.get_by_role("button", name="选北线 · 24 分钟").click()
    click("重新开始")
    scene(1, start, intro)
    expect(page.locator("#detail")).to_have_text(intro)
    expect(page.locator("#tracks .on")).to_have_count(0)
    expect(other.locator("#title")).to_have_text(north)
    click("选北线 · 24 分钟")
    page.reload()
    expect(page.locator("#detail")).to_have_text(intro)
    expect(page.locator("#tracks .on")).to_have_count(0)
    if errors:
        raise AssertionError(errors)
    print(f"OK: offline {width}x{height}, reduced motion={reduced}")
    context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chromium", help="Optional path to an installed Chromium executable")
    parser.add_argument("--frames", type=Path, help="New folder for unannotated settled frames")
    args = parser.parse_args()
    if args.frames:
        args.frames.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        # Only the delivered HTML, with no siblings, server or network.
        url = copyfile(Path(__file__).with_name("index.html"), Path(tmp) / "最后一班船.html").as_uri()
        browser = pw.chromium.launch(executable_path=args.chromium)
        print("Chromium", browser.version)
        rehearse(browser, url, 1280, 720, False, args.frames)
        rehearse(browser, url, 390, 844, True, args.frames)
        browser.close()
