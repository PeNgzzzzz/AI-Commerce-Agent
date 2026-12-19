"""Browser checks against a local development or Compose server and the bundled catalog."""

import argparse
import os
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
URL = "http://127.0.0.1:3000/"


def main(*, decisions_only=False):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        context.route(
            "**/*",
            lambda route: (
                route.continue_()
                if urlparse(route.request.url).hostname in {"localhost", "127.0.0.1"}
                else route.abort()
            ),
        )
        page = context.new_page()
        failures = []
        page.on("pageerror", lambda error: failures.append(error.stack or str(error)))
        page.on("response", lambda r: failures.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        page.goto(URL)
        page.bring_to_front()
        page.set_default_timeout(15000)
        query = page.get_by_role("textbox")
        submit = page.get_by_role("button", name="Send")
        similar = page.get_by_role("button", name="Search Similar")
        clear = page.get_by_role("button", name="Clear conversation and preferences")

        def send(text, route):
            query.fill(text)
            with page.expect_response(
                lambda r: r.url.endswith(route) and r.request.method == "POST"
            ) as reply:
                expect(submit).to_be_enabled()
                button = submit.bounding_box()
                assert submit.evaluate("""node => {
                  const rect = node.getBoundingClientRect()
                  const target = document.elementFromPoint(rect.x + rect.width/2, rect.y + rect.height/2)
                  return node.contains(target)
                }"""), button
                page.mouse.click(button["x"] + button["width"] / 2, button["y"] + button["height"] / 2)
            response = reply.value
            assert response.ok, response.status
            expect(submit).to_be_visible()
            return response

        def follow_up(text):
            with page.expect_response(
                lambda r: r.url.endswith("/chat") and r.request.method == "POST"
            ) as reply:
                page.get_by_role("button", name=text, exact=True).click()
            assert reply.value.ok
            assert reply.value.request.headers["x-session-id"] == session
            expect(submit).to_be_visible()
            return reply.value.json()

        first = send("black backpacks in stock under $80 excluding Adidas, not a handbag", "/chat")
        assert first.headers["x-request-id"] and "app;dur=" in first.headers["server-timing"]
        session = first.request.headers["x-session-id"]
        assert "x-memory-key" not in first.request.headers
        assert session and {p["id"] for p in first.json()["products"]} == {"9490", "18162"}
        expect(page.get_by_text("Exclude handbags", exact=True)).to_be_visible()
        expect(similar).to_have_count(2)
        backpack = page.get_by_role("img", name="Puma Unisex Apex Black Backpack")
        expect(backpack).to_be_visible()
        backpack.evaluate("node => node.decode()")
        assert backpack.evaluate("node => node.naturalWidth > 0")
        other = context.new_page()
        other.goto(URL)
        other.get_by_role("textbox").wait_for()
        assert other.evaluate("sessionStorage.getItem('commerce-session-id')") != session
        other.close()
        result = follow_up("Compare the first two")
        assert result["agent"]["selected"] == [1, 2]
        assert result["agent"]["visible_ids"] == [p["id"] for p in first.json()["products"]]
        table = page.get_by_role("table", name="Product comparison")
        expect(table).to_have_count(1)
        for product in first.json()["products"]:
            expect(table).to_contain_text(product["name"])
            expect(table).to_contain_text(f"${product['price']:.2f}")
        expect(page.get_by_role("button", name="Compare the first two")).to_have_count(0)
        assert follow_up("Help me choose")["agent"]["pending"] == "priority"
        choice = follow_up("Lowest price")
        assert choice["products"][0]["price"] == 74 and choice["type"] == "decision"
        expect(page.get_by_text("Selected for price", exact=True)).to_be_visible()
        actions = page.get_by_label("Agent actions").last
        expect(actions).to_contain_text("Lowest price among #1, #2")
        if os.environ.get("SMOKE_PLANNER") == "qwen":
            assert choice["agent"]["planner"] == "qwen" and not choice["agent"]["fallback"]
            plan = choice["agent"]["plan"]
            assert plan["goal"] == "price"
            label = actions.get_by_text("Qwen", exact=True)
            expect(label).to_have_attribute(
                "title", " · ".join(plan[k] for k in ("route", "goal", "scope", "treatment"))
            )
        expect(similar).to_have_count(3)
        with page.expect_response(
            lambda r: r.url.endswith("/search-similar-product") and r.request.method == "POST"
        ) as reply:
            similar.first.press("Enter")
        response = reply.value
        source = response.request.post_data_json["product_id"]
        products = response.json()["products"]
        assert products and source not in {p["id"] for p in products}
        assert response.request.headers["x-session-id"] == session
        expect(similar).to_have_count(3 + len(products))
        clear.press("Enter")
        expect(similar).to_have_count(0)
        expect(table).to_have_count(0)

        page.set_viewport_size({"width": 390, "height": 844})
        compound = follow_up("Show me watches and compare the first two")
        assert [s["name"] for s in compound["agent"]["steps"]] == ["search_products", "compare_products"]
        expect(table).to_be_visible()
        conversation = page.get_by_role("log", name="Conversation")
        assert conversation.evaluate("node => node.scrollWidth <= node.clientWidth")
        detail = follow_up("Details for #1")
        assert detail["products"][0]["id"] == compound["products"][0]["id"]
        assert detail["agent"]["focus"] == 1
        cheaper = follow_up("Cheaper than #1")
        assert cheaper["agent"]["filters"]["max_price"] == detail["products"][0]["price"]
        assert not cheaper["agent"]["filters"]["max_inclusive"]
        empty = send("under $1", "/chat").json()
        assert not empty["products"] and empty["agent"]["pending"] == "relax_budget"
        uncertain = send("可以吗？", "/chat").json()
        assert uncertain["agent"]["pending"] == "relax_budget"
        declined = send("不可以", "/chat").json()
        assert declined["agent"]["steps"][0]["name"] == "decline"
        assert declined["agent"]["filters"] == empty["agent"]["filters"]
        expect(page.get_by_label("Search filters").last).to_contain_text("< $1")
        assert send("under $1", "/chat").json()["agent"]["pending"] == "relax_budget"
        recovered = follow_up("Yes")
        assert recovered["products"] and "max_price" not in recovered["agent"]["filters"]
        clear.press("Enter")
        expect(table).to_have_count(0)
        expect(similar).to_have_count(0)
        selected = send("Find watches and pick the highest rated of the first and last", "/chat").json()
        assert selected["type"] == "decision" and len(selected["products"]) == 3
        assert selected["agent"]["compared"] == [1, 3]
        winner = max((1, 3), key=lambda pos: selected["products"][pos - 1]["rating"])
        pick = page.get_by_role("article").filter(has_text="Selected for rating")
        expect(pick).to_have_count(1)
        expect(pick).to_contain_text(selected["products"][winner - 1]["name"])
        retry = send("现货蓝色背包，别超过80美元，没有就试黑色", "/chat").json()
        attempts = retry["agent"]["steps"]
        # The policy may edit the previous unfiltered watch search or start
        # fresh. The UI must show the same exact filters and empty-first retry.
        if retry["agent"]["planner"] == "qwen":
            assert attempts[0]["name"] in {"search_products", "refine_search"}
        else:
            assert attempts[0]["name"] == "search_products"
        assert [s["name"] for s in attempts[1:]] == ["try_alternative"]
        assert [s["status"] for s in attempts] == ["empty", "ok"]
        assert retry["agent"]["filters"] == {
            "subcategories": ["backpacks"],
            "colors": ["black"],
            "max_price": 80,
            "max_inclusive": True,
            "in_stock": True,
        }
        assert retry["products"] and all(
            p["color"] == "Black" and p["price"] <= 80 and p["inventory_status"] == "in_stock"
            for p in retry["products"]
        )
        expect(page.get_by_label("Agent actions").last).to_contain_text("Tried your second choice")
        expect(page.get_by_label("Search filters").last).to_contain_text("≤ $80")
        assert conversation.evaluate("node => node.scrollWidth <= node.clientWidth")
        if os.environ.get("SMOKE_PLANNER") == "qwen":
            clear.press("Enter")
            expect(similar).to_have_count(0)
            program = send(
                "Show me belts, compare the first two and recommend the cheaper one. Then give me details of your pick.",
                "/chat",
            ).json()
            steps = program["agent"]["steps"]
            assert [step["name"] for step in steps] == [
                "search_products",
                "compare_products",
                "choose_product",
                "get_product_details",
            ]
            cards = program["products"]
            best = min((1, 2), key=lambda i: cards[i - 1]["price"])
            assert [step["positions"] for step in steps[1:]] == [[1, 2], [1, 2], [best]]
            assert program["agent"]["selected"] == [best]
            expect(table).to_have_count(1)
            for card in cards[:2]:
                expect(table).to_contain_text(card["name"])
            picked = page.get_by_role("article").filter(has_text="Selected for price")
            expect(picked).to_have_count(1)
            expect(picked).to_contain_text(cards[best - 1]["name"])
            assert conversation.evaluate("node => node.scrollWidth <= node.clientWidth")
            clear.press("Enter")
            expect(similar).to_have_count(0)
            original = send("Find black backpacks in stock below $134", "/chat").json()["agent"]
            switch = send("Find wallets in the same color as the backpacks", "/chat").json()["agent"]
            assert switch["plan"]["target"] == "first"
            assert switch["filters"] == {"subcategories": ["wallets"], "colors": ["black"]}
            send("Show watches with a $158 limit", "/chat")
            back = send("Return to backpacks with the filters I had", "/chat").json()["agent"]
            assert back["filters"] == original["filters"] and back["visible_ids"]
            expect(page.get_by_label("Agent actions").last).to_contain_text("Reopened search")
            expect(page.get_by_label("Search filters").last).to_contain_text("< $134")
            middle = send(
                "Set aside the backpacks. Go back to our wallets search before we look at gloves.",
                "/chat",
            ).json()["agent"]
            assert middle["plan"]["target"] == "middle"
            assert middle["filters"] == switch["filters"] and middle["visible_ids"]
            actions = page.get_by_label("Agent actions").last
            expect(actions).to_contain_text("Reopened search")
            expect(actions.locator('[title*="target middle"]')).to_have_text("Qwen")
            filters = page.get_by_label("Search filters").last
            expect(filters).to_contain_text("wallets")
            expect(filters).to_contain_text("black")
            expect(filters).not_to_contain_text("$134")
            # Wallets are active. Backpacks and watches are the first and
            # second inactive searches. The product index applies after retrieval.
            rank_query = "Restore my second most recent saved search and open the third result."
            revisit = send(rank_query, "/chat").json()
            current = revisit["agent"]
            assert current["plan"]["saved_rank"] == "second"
            assert current["filters"]["subcategories"] == ["watches"]
            assert current["filters"]["max_price"] == 158
            assert current["focus"] == 3 and current["selected"] == [3]
            assert current["visible_ids"][2] == str(revisit["products"][2]["id"])
            expect(actions.locator('[title*="saved search second"]')).to_have_text("Qwen")
            expect(actions).to_contain_text("Reopened search · second most recent")
            expect(filters).to_contain_text("watches")
            expect(filters).to_contain_text("$158")
            assert conversation.evaluate("node => node.scrollWidth <= node.clientWidth")
            clear.press("Enter")
            expect(similar).to_have_count(0)
            send("Could we browse in-stock jeans below $88?", "/chat")
            send("Please get the details on the second pair of jeans here.", "/chat")
            send("For a different outfit look for black jackets below $100.", "/chat")
            send("What does it say for jacket 2 in the description?", "/chat")
            restored = send(
                "Bring my jeans back with just that earlier budget, no stock restriction. "
                "Which costs less between the second and the first? Compare them and make the pick.",
                "/chat",
            ).json()
            saved = restored["agent"]
            assert saved["plan"]["source"] == "saved"
            assert saved["filters"] == {"subcategories": ["jeans"], "max_price": 88, "max_inclusive": False}
            choices = restored["products"][:2]
            assert len(choices) == 2 and all(item["price"] < 88 for item in choices)
            assert choices[saved["selected"][0] - 1]["price"] == min(item["price"] for item in choices)
            expect(actions).to_contain_text("Used saved filters")
            expect(actions.locator('[title*="source saved search"]')).to_have_text("Qwen")
            expect(filters).to_contain_text("< $88")
            expect(filters).not_to_contain_text("In stock")
            expect(filters).not_to_contain_text("$100")
            expect(table).to_have_count(1)
            for item in choices:
                expect(table).to_contain_text(item["name"])
            assert conversation.evaluate("node => node.scrollWidth <= node.clientWidth")

            clear.press("Enter")
            expect(similar).to_have_count(0)
            only = send("Find wallets below $91", "/chat").json()["agent"]
            missing = send(rank_query, "/chat").json()["agent"]
            assert missing["pending"] == "topic"
            assert missing["visible_ids"] == only["visible_ids"] and missing["filters"] == only["filters"]
            expect(actions).to_contain_text("More information needed")
            expect(actions).not_to_contain_text("Reopened search")
        if decisions_only:
            assert not failures, failures
            browser.close()
            print("Passed desktop and mobile shopping decisions, comparison, consent and ordered retry.")
            return
        clear.press("Enter")
        expect(similar).to_have_count(0)
        page.locator("input[type=file]").set_input_files(ROOT / "dataset/images/6536.jpg")
        uploaded = send("black shorts for running", "/chat-multimodal")
        products = uploaded.json()["products"]
        assert products and all(p["subcategory"] == "shorts" and p["color"] == "Black" for p in products)
        assert uploaded.request.headers["x-session-id"] == session
        expect(similar).to_have_count(len(products))
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        assert conversation.evaluate("node => node.scrollWidth <= node.clientWidth")
        edit = send("under $80", "/chat").json()
        assert edit["agent"]["visual"] and edit["agent"]["filters"]["colors"] == ["black"]
        assert edit["products"] and all(p["price"] < 80 for p in edit["products"])
        page.locator("input[type=file]").set_input_files(ROOT / "dataset/images/46055.jpg")
        photo = send("", "/chat-multimodal").json()
        assert photo["agent"]["visual"] and photo["products"][0]["id"] == "46055"
        follow = send(
            "Find something similar to the photo I just uploaded for at most $68.", "/chat"
        ).json()
        assert follow["agent"]["steps"][0]["name"] == "refine_search"
        assert follow["agent"]["visual"] and follow["agent"]["pending"] is None
        assert follow["products"] and all(p["price"] <= 68 for p in follow["products"])
        assert all(p["subcategory"] == "bracelet" for p in follow["products"])
        assert "subcategories" not in follow["agent"]["filters"]
        expect(page.get_by_label("Search filters").last).to_contain_text("≤ $68")
        # A new photo and explicit color replace the old budget. The inferred type stays local.
        page.locator("input[type=file]").set_input_files(ROOT / "dataset/images/16193.jpg")
        grey = send("Can you find this style in grey?", "/chat-multimodal").json()
        assert grey["agent"]["filters"] == {"colors": ["grey"]}
        assert len(grey["products"]) == 3
        assert all(p["subcategory"] == "sweaters" and p["color"] == "Grey" for p in grey["products"])
        current = page.get_by_role("region", name=f"Shopping turn {grey['agent']['turn']}", exact=True)
        expect(current.get_by_role("article")).to_have_count(3)
        for product in grey["products"]:
            expect(current.get_by_role("img", name=product["name"], exact=True)).to_be_visible()

        # A high-support mistake must remain correctable without re-uploading the photo.
        page.locator("input[type=file]").set_input_files(ROOT / "dataset/images/22679.jpg")
        bag = send("Can you find this style in blue?", "/chat-multimodal").json()
        assert bag["agent"]["visual"]
        corrected = send("I meant a messenger bag, not a backpack.", "/chat").json()
        assert corrected["agent"]["visual"] and corrected["agent"]["filters"]["colors"] == ["blue"], (
            corrected["agent"]["visual"],
            corrected["agent"]["filters"],
            corrected["agent"].get("plan"),
        )
        assert corrected["products"] and all(
            p["subcategory"] == "messenger_bag" and p["color"] == "Blue" for p in corrected["products"]
        )
        expect(page.get_by_role("button", name="Hide option 1", exact=True)).to_have_count(1)
        hidden = follow_up("Hide option 1")
        assert corrected["products"][0]["id"] not in hidden["agent"]["visible_ids"]
        other_type = follow_up("Wrong category")
        assert other_type["agent"]["pending"] == "category" and not other_type["products"]
        typed = send("backpacks", "/chat").json()
        assert typed["agent"]["filters"] == {"subcategories": ["backpacks"], "colors": ["blue"]}

        # Use a fresh ambiguous photo. While the question is pending #2 means a type.
        page.locator("input[type=file]").set_input_files(ROOT / "dataset/images/48566.jpg")
        prompt = send("Try Cream instead.", "/chat-multimodal").json()
        assert prompt["agent"]["pending"] == "category" and prompt["agent"]["visible_ids"] == []
        expect(page.get_by_role("group", name="Choose a product type")).to_be_visible()
        assert conversation.evaluate("node => node.scrollWidth <= node.clientWidth")
        selected = follow_up("#2 Bracelet")
        assert selected["agent"]["filters"] == {"colors": ["cream"], "subcategories": ["bracelet"]}
        assert selected["agent"]["visual"] and selected["products"]
        reference = follow_up("Use option 1 as my preferred style")
        assert reference["agent"]["reference_id"] == selected["products"][0]["id"]
        page.locator("input[type=file]").set_input_files(ROOT / "dataset/images/48566.jpg")
        send("Try Cream instead.", "/chat-multimodal")
        skipped = follow_up("Show results anyway")
        assert skipped["agent"]["filters"] == {"colors": ["cream"]} and skipped["products"]
        assert skipped["agent"]["pending"] is None
        # Simulate a request that completed after the UI stopped listening.
        finished = context.request.post(
            first.url, headers={"X-Session-Id": session}, data={"message": "watches"}
        )
        assert finished.ok
        after = finished.json()
        assert len(after["products"]) >= 2, (after["agent"]["filters"], after["agent"].get("plan"))
        synced = send("second one", "/chat").json()
        assert synced["type"] == "context-sync"
        assert synced["agent"]["turn"] == finished.json()["agent"]["turn"]
        second = send("second one", "/chat").json()
        assert second["products"] and second["products"][0]["id"] == after["products"][1]["id"], (
            second["agent"]["steps"],
            second["agent"].get("plan"),
        )
        clear.press("Enter")
        expect(similar).to_have_count(0)

        # A new tab identity was created when the other tab disconnected.
        page.set_viewport_size({"width": 390, "height": 852})
        initial = send("A backpack, running shoes and a cap for $300 total", "/chat")
        session = initial.request.headers["x-session-id"]
        bundle = initial.json()["agent"]
        assert bundle["bundle"]["total"] <= 300
        panels = page.get_by_role("region", name="Shopping bundle", exact=True)
        expect(panels.last).to_contain_text("Your bundle")
        locked = follow_up("Lock #1")["agent"]
        assert locked["visible_ids"] == bundle["visible_ids"]
        expect(panels.first.get_by_role("button")).to_have_count(0)
        expect(panels.last.get_by_role("button", name="Unlock #1")).to_be_visible()
        changed = follow_up("Replace #3")["agent"]
        assert changed["visible_ids"][:2] == locked["visible_ids"][:2]
        assert changed["bundle"]["changed"] == [3]
        panels.last.get_by_role("button", name="Edit budget").click()
        panels.last.get_by_role("spinbutton").fill("100")
        too_low = follow_up("Apply")["agent"]
        assert not too_low["visible_ids"] and too_low["bundle"]["status"] == "over_budget"
        expect(panels.last).to_contain_text("short")
        assert conversation.evaluate("node => node.scrollWidth <= node.clientWidth")
        restored = follow_up("Undo edit")["agent"]
        assert restored["visible_ids"] == changed["visible_ids"]
        page.set_viewport_size({"width": 1280, "height": 900})
        if restored["bundle"]["cheapest"]:
            panels.last.get_by_role("button", name="Compare").click()
            expect(panels.last.get_by_role("group", name="Lowest price bundle")).to_be_visible()
            cheapest = follow_up("Use cheapest bundle")["agent"]
            assert cheapest["bundle"]["total"] == restored["bundle"]["minimum"]
            assert cheapest["visible_ids"][0] == bundle["visible_ids"][0]
            best = follow_up("Re-optimize all")["agent"]["bundle"]
            if best["total"] > best["minimum"]:
                send("Lock #1 and #2 and #3", "/chat")
                refused = send(f"Budget ${best['minimum']:.2f}", "/chat").json()["agent"]["bundle"]
                assert refused["status"] == "over_budget" and all(s["locked"] for s in refused["slots"])
                proposal = refused["unlock_option"]
                labels = " and ".join(f"#{i}" for i in proposal["positions"])
                button = f"Unlock {labels} · from ${proposal['minimum']:.2f}"
                accepted = follow_up(button)["agent"]["bundle"]
                assert accepted["status"] == "ready" and accepted["total"] <= best["minimum"]
                unlocked = [s["position"] for s in accepted["slots"] if not s["locked"]]
                assert unlocked == proposal["positions"]
        clear.press("Enter")
        expect(panels).to_have_count(0)

        # Turn on browser memory without carrying the anonymous conversation over.
        def settings(target):
            target.get_by_role("button", name="Preferences", exact=True).click()
            return target.get_by_role("dialog", name="Preferences")

        def control(target, button, *, value=None):
            panel = settings(target)
            if value:
                panel.get_by_role("textbox").fill(value)
            with target.expect_response(
                lambda r: r.url.endswith("/chat") and r.request.method == "POST"
            ) as received:
                panel.get_by_role("button", name=button, exact=True).click()
            assert received.value.ok
            expect(panel).to_have_count(0)
            return received.value

        panel = settings(page)
        expect(panel).to_contain_text("128 events")
        panel.get_by_role("button", name="Remember on this browser").click()
        expect(panel).to_have_count(0)
        saved = control(page, "Save preference", value="Red backpacks")
        assert saved.json()["agent"]["memory"] == "device"
        assert saved.request.headers["x-session-id"] != session
        session = saved.request.headers["x-session-id"]
        key = saved.request.headers["x-memory-key"]
        assert len(key) == 64 and key not in saved.text()
        ranked = send("backpacks", "/chat").json()
        assert ranked["products"][0]["color"] == "Red"
        if expected_policy := os.environ.get("SMOKE_PERSONALIZATION_POLICY"):
            assert ranked["products"][0]["match_debug"]["preference_policy"] == expected_policy
        expect(page.get_by_text("saved color Red", exact=True).first).to_be_visible()
        pair = follow_up("Compare styles")
        choices = page.get_by_role("group", name="Style choices").last
        expect(choices.get_by_role("img")).to_have_count(2)
        assert conversation.evaluate("node => node.scrollWidth <= node.clientWidth")
        preferred = pair["agent"]["selected"][0]
        assert follow_up(f"Prefer #{preferred}")["agent"]["selected"] == [preferred]
        follow_up("Compare styles")
        assert follow_up("No preference")["agent"]["steps"][0]["name"] == "skip_preference"
        assert control(page, "Gift mode").json()["agent"]["memory"] == "gift"
        gift = send("backpacks", "/chat").json()
        assert not gift["agent"]["can_compare_styles"]
        assert all("preference_policy" not in p["match_debug"] for p in gift["products"])
        control(page, "Shopping for myself")

        other = context.new_page()
        other.on("pageerror", lambda error: failures.append(error.stack or str(error)))
        other.goto(URL)
        other.set_viewport_size({"width": 1280, "height": 900})
        viewed = control(other, "Show my preferences")
        assert viewed.request.headers["x-memory-key"] == key
        assert viewed.request.headers["x-session-id"] != session
        assert viewed.json()["agent"]["turn"] == 1
        assert "red" in viewed.json()["response"]
        assert control(other, "Pause memory").json()["agent"]["memory"] == "paused"
        other.reload()
        expect(other.get_by_role("button", name="Preferences", exact=True)).to_contain_text("Memory paused")
        assert control(other, "Resume memory").json()["agent"]["memory"] == "device"
        assert (
            control(other, "Clear preferences and chat").json()["agent"]["steps"][0]["name"]
            == "forget_preferences"
        )
        expect(page.get_by_role("heading", name="What are you looking for?")).to_be_visible()
        assert "red" not in control(other, "Show my preferences").json()["response"]
        settings(other).get_by_role("button", name="Clear and disconnect").click()
        page.wait_for_function("!localStorage.getItem('commerce-memory-key')")
        other.close()
        assert "x-memory-key" not in send("watches", "/chat").request.headers
        clear.press("Enter")
        expect(similar).to_have_count(0)

        # Delay the response locally to make the Stop button test deterministic.
        pending = []
        page.route("**/chat", lambda route: pending.append(route))
        query.fill("a black jacket")
        submit.press("Enter")
        stop = page.get_by_role("button", name="Stop")
        expect(stop).to_be_enabled()
        stop.press("Enter")
        expect(submit).to_be_enabled()
        for route in pending:
            route.abort()
        expect(similar).to_have_count(0)
        assert not failures, failures
        browser.close()
        print(
            "Passed search, comparison, references, recovery, mobile photo clarification, feedback, "
            "cross-tab memory, style votes, gift mode, pause, deletion, bundle edits and cancellation."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--decisions-only", action="store_true", help="Run only the shopping decision checks"
    )
    main(decisions_only=parser.parse_args().decisions_only)
