from nicegui import ui, run
from argparse import Namespace
from medclick import main as medclick_main
import os


ui.colors(primary="#8D34F2")
ui.query("body").style("background-color: #F4F7F9")


async def search(**kwargs):

    for key, value in kwargs.items():
        if not isinstance(value, str) or not value.strip():
            ui.notify(f"{key} is invalid", type="negative")
            return

    #if not consent.value:
    #    return

    args = Namespace(**kwargs)

    form.set_visibility(False)
    waiting.set_visibility(True)
    log.push("Search started...")
    log.push("Do not exit this page, the search is in progress...")

    try:
        result = await run.io_bound(medclick_main, args)

        if result:
            status.set_text("Appointment confirmed")
            log.push("Appointment confirmed")
        else:
            status.set_text("Search finished without confirmation")

    except Exception:
        status.set_text("An error occurred")
        log.push("Search failed")

    finally:
        spinner.set_visibility(False)




with ui.column().classes("w-full items-center gap-6 p-8"):
    ui.label("MedClick").classes("text-5xl text-[#32174B]")
    with ui.card().classes("w-full max-w-xl p-8") as form:

        ui.label("medical information").classes("text-2xl")

        with ui.grid(columns=2).classes("w-full gap-4"):
            first_name = ui.input("First name").props("outlined dense")
            last_name = ui.input("Last name").props("outlined dense")
            hin = ui.input("Health Insurance number").props("outlined dense")
            hin_sequence = ui.input("Sequence Number").props("outlined dense")
            email = ui.input("Email").props("outlined dense")
            mobile_phone = ui.input("Mobile phone").props("outlined dense")
            postal_code = ui.input("Postal code").props("outlined dense")
            gender = ui.radio(["femme", "homme"]).props("inline")

        ui.separator()

        #consent = ui.checkbox("")

        ui.button(
            "scrape appointments",
            on_click=lambda: search(
                first_name=first_name.value,
                last_name=last_name.value,
                hin=hin.value,
                hin_sequence=hin_sequence.value,
                email=email.value,
                mobile_phone=mobile_phone.value,
                postal_code=postal_code.value,
                gender=gender.value
            )
        ).classes("w-full")
        #.bind_enabled_from(consent, "value")


    with ui.card().classes("w-full max-w-xl items-center p-10") as waiting:
        spinner = ui.image("lib/loader.svg").classes("w-40")
        status = ui.label("Searching for an appointment...").classes( "text-2xl text-[#32174B]")
        log = ui.log().classes("w-full h-48 bg-gray-100 rounded-lg p-4")

    waiting.set_visibility(False)


#ui.run()
ui.run(host="0.0.0.0",port=int(os.getenv("PORT", 8080)),reload=False) # render stuff