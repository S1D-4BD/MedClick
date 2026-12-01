#!/usr/bin/env python3

import argparse
import json
import re
import time
from pathlib import Path

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


PROFILES_DIR = Path(__file__).resolve().parent.parent / "profiles"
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
    args = parser.parse_args(argv)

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
    return args


def js_click(driver, element):
    driver.execute_script("arguments[0].click();", element)


def fill_initial_form(driver, wait, args):
    form_fields = (
        ("firstName", args.first_name),
        ("lastName", args.last_name),
        ("hin", args.hin),
        ("hinSequence", args.hin_sequence),
        ("email", args.email),
        ("mobilePhone", args.mobile_phone),
    )
    for name, value in form_fields:
        element = wait.until(EC.presence_of_element_located((By.NAME, name)))
        element.send_keys(value)

    gender_label = "Homme" if args.gender == "homme" else "Femme"
    gender = wait.until(
        EC.presence_of_element_located((By.XPATH, f"//span[text()='{gender_label}']"))
    )
    js_click(driver, gender)

    for xpath in (
        "//span[text()='Français']",
        "//input[@name='radioCommPref' and @value='sms']",
        "//input[@type='checkbox']",
        "//button[contains(text(), 'Continuer')]",
    ):
        element = wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
        js_click(driver, element)


def find_appointment(driver, wait, postal_code):
    postal_input = wait.until(EC.presence_of_element_located((By.NAME, "postalCode")))
    postal_input.clear()
    postal_input.send_keys(postal_code)

    while True:
        search_button = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//button[contains(text(), 'Rechercher')]")
            )
        )
        js_click(driver, search_button)
        print(f"Recherche TIME = - {time.strftime('%H:%M:%S')}")

        try:
            WebDriverWait(driver, 20).until(
                EC.invisibility_of_element_located((By.CSS_SELECTOR, ".el-loading-mask"))
            )
        except TimeoutException:
            pass
        time.sleep(1.5)

        availabilities = driver.find_elements(By.CLASS_NAME, "availability")
        if availabilities:
            print(f"RDV TROUVE {len(availabilities)} disponible")
            for availability in availabilities:
                print("   ", availability.text.replace("\n", " - "))
            return availabilities

        print("vide")
        time.sleep(0.5)


def reserve_appointment(driver, wait, availabilities):
    js_click(driver, availabilities[0])
    time.sleep(2)

    close_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Fermer')]")
    if close_buttons:
        js_click(driver, close_buttons[0])
        print("plage deja prise relancer la recherche")
        return False

    reserve_button = wait.until(
        EC.presence_of_element_located(
            (By.XPATH, "//button[@data-test-id='book-appt-btn']")
        )
    )
    js_click(driver, reserve_button)
    print("RESERVE")
    return True


def main():
    while True:
        args = parse_args()
        driver = webdriver.Chrome()
        try:
            driver.get("https://accesrendezvous.telussante.com/#/")
            wait = WebDriverWait(driver, 10)
            fill_initial_form(driver, wait, args)

            time.sleep(5)
            availabilities = find_appointment(driver, wait, args.postal_code)
            if reserve_appointment(driver, wait, availabilities):
                input("Appuyez sur Entrée pour fermer...")
                return
        finally:
            driver.quit()

if __name__ == "__main__":
    main()
