#!/usr/bin/env python3

import argparse
import json
import random
import re
import time
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


PROFILES_DIR = Path(__file__).resolve().parent.parent / "profiles"
USER_AGENTS = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
)
PROFILE_FIELDS = (
    "first_name",
    "last_name",
    "hin",
    "hin_sequence",
    "email",
    "mobile_phone",
    "postal_code",
    "gender",
)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Rechercher un rendez-vous Telus Santé")
    parser.add_argument("profile", nargs="?", help="Nom d'un profil JSON dans profiles/")
    parser.add_argument("--first-name", help="First name")
    parser.add_argument("--last-name", help="Last name")
    parser.add_argument("--hin", help="HIN")
    parser.add_argument("--hin-sequence")
    parser.add_argument("--email", help="Email")
    parser.add_argument("--mobile-phone", help="Mobile phone")
    parser.add_argument("--postal-code", help="Postal code without space")
    parser.add_argument("--gender", help="Genre", choices=["homme", "femme"])
    args = parser.parse_args(argv) ## le namespace qui permet d'acceder aux variables

    if args.profile:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", args.profile):
            parser.error("profile name must contain only letters, numbers, underscores or hyphens")

        path = PROFILES_DIR / f"{args.profile}.json"
        try:
            with path.open(encoding="utf-8") as file:
                profile = json.load(file)
        except FileNotFoundError:
            parser.error(f"profile not found: {path}")
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            parser.error(f"error reading profile {path}: {error}")

        if not isinstance(profile, dict):
            parser.error("profile must contain a JSON object")

        for field in PROFILE_FIELDS:
            if field in profile:
                value = profile[field]
                if not isinstance(value, str):
                    parser.error(f"profile field {field!r} must be a string")
                if getattr(args, field) is None and value.strip():
                    setattr(args, field, value)

    missing = [
        f"--{field.replace('_', '-')}"
        for field in PROFILE_FIELDS
        if getattr(args, field) is None or not getattr(args, field).strip()
    ]
    if missing:
        parser.error(f"arguments required: {', '.join(missing)}")
    if args.gender not in ("homme", "femme"):
        parser.error("gender must be 'homme' or 'femme'")
    return args


def js_click(element):
    element.evaluate("(element) => element.click()")


def fill_initial_form(args, page):
    form_fields = (
        ("firstName", args.first_name),
        ("lastName", args.last_name),
        ("hin", args.hin),
        ("hinSequence", args.hin_sequence),
        ("email", args.email),
        ("mobilePhone", args.mobile_phone),
    )
    for name, value in form_fields:
        element = page.locator(f"[name='{name}']")
        element.fill(value)

    gender_label = "Homme" if args.gender == "homme" else "Femme"
    gender = page.locator(f"//span[text()='{gender_label}']")
    js_click(gender)

    for xpath in (
        "//span[text()='Français']",
        "//input[@name='radioCommPref' and @value='sms']",
        "//input[@name='consent' and @type='checkbox']",
    ):
        element = page.locator(xpath)
        js_click(element)

    page.get_by_role("button", name="Continuer", exact=True).click()


def find_appointment(page, postal_code, stop_event,messages):
    postal_input = page.locator("[name='postalCode']")
    postal_input.fill(postal_code)

    #while True:
    while not stop_event.is_set():
        search_button = page.locator("//button[contains(text(), 'Rechercher')]")
        search_button.click()
        print(f"Recherche TIME = - {time.strftime('%H:%M:%S')}")
        messages.put(f"[{time.strftime('%H:%M:%S')}] still searching for appointments...")

        loading_masks = page.locator(".el-loading-mask:visible")
        loading_masks.first.wait_for(state="visible", timeout=20000)
        expect(loading_masks).to_have_count(0, timeout=180000)

        errors = page.locator("svg[aria-labelledby='icon-alert-error icon-alert-error-desc']:visible")
        if errors.count() > 0:
            raise RuntimeError("Le site a affiché une erreur pendant la recherche.")

        availabilities = page.locator(".availability:visible").all()
        if availabilities:
            print(f"RDV TROUVE {len(availabilities)} disponible")
            messages.put(f"{len(availabilities)} appointment(s) found!")
            for availability in availabilities:
                print("   ", availability.inner_text().replace("\n", " - "))
            return availabilities

        print("vide")
        messages.put("No appointment available")
        page.wait_for_timeout(500)
        
    return None


def reserve_appointment(page, availabilities,stop_event,messages):
    if stop_event.is_set():
        return False
    availabilities[0].click()

    unavailable = page.get_by_role("dialog").filter(
        has_text="La disponibilité que vous avez choisie n'est plus disponible"
    ).locator("visible=true")
    reserve_button = page.locator("button[data-test-id='book-appt-btn']:visible")
    unavailable.or_(reserve_button).first.wait_for(state="visible", timeout=30000)

    if unavailable.first.is_visible():
        close_button = unavailable.first.get_by_role("button", name="Fermer", exact=True)
        close_button.click()
        print("plage deja prise relancer la recherche")
        return False
    
    if stop_event.is_set():
        return False
    reserve_button.click()
    page.wait_for_url("**/#/confirmation", timeout=30000)
    print("RENDEZ-VOUS CONFIRMÉ")
    return True


def main(args, stop_event,messages):
    messages.put("starting appointments search engine...")

    with sync_playwright() as pw:
        while not stop_event.is_set():

            browser = pw.chromium.launch(headless=True)

            #########################
            try:
                user_agent = random.choice(USER_AGENTS)
                context = browser.new_context(user_agent=user_agent)
                page = context.new_page()

                page.goto("https://accesrendezvous.telussante.com/#/")
                fill_initial_form(args, page)

                availabilities = find_appointment(page, args.postal_code, stop_event, messages)

                if stop_event.is_set():
                    return False
                if reserve_appointment(page, availabilities, stop_event,messages):
                    return True
            finally:
                browser.close()
            #########################
    return False


if __name__ == "__main__":
    from threading import Event

    class ConsoleMessages:
        def put(self, message):
            print(message)

    args = parse_args()
    main(args, Event(),ConsoleMessages())