from nicegui import ui, run
from argparse import Namespace
from medclick import main as medclick_main
from threading import Event
from queue import Queue, Empty
from pathlib import Path
import logging
import os


@ui.page("/")
def home():

    stop_event = Event()
    messages=Queue() ############# pour les logs

    ui.colors(primary="#8D34F2")
    #ui.query("body").style("background-color: #F4F7F9")
    dark = ui.dark_mode(value=False)
    ui.input.default_classes("bg-[#F4F4F5] dark:bg-[#27272A] rounded-full")
    ###
    def update_logs():
        while True:
            try:
                message = messages.get_nowait()
                log.push(message)
            except Empty:
                break

    def cancel():
        stop_event.set()
        status.set_text("Cancelling search...")
        log.push("Cancellation requested")
        cancel_button.disable()



    async def search(**kwargs):
        for key, value in kwargs.items():
            if not isinstance(value, str) or not value.strip():
                ui.notify(f"{key} is invalid", type="negative")
                return

        args = Namespace(**kwargs)
        stop_event.clear() 
        cancel_button.enable()
        spinner.set_visibility(True)
        status.set_text("Searching for an appointment...")
        log.clear()

        form.set_visibility(False)
        waiting.set_visibility(True)

        log.push("Search started...")
        log.push("Do not exit this page, the search is in progress...")

        try:
            result = await run.io_bound(medclick_main, args, stop_event,messages)

            if result:
                status.set_text("Appointment confirmed")
                log.push("Appointment confirmed")

            elif stop_event.is_set():
                ui.notify("Search cancelled", type="warning")
                waiting.set_visibility(False)
                form.set_visibility(True)

            else:
                status.set_text("Search finished without confirmation")

        except Exception:
            logging.exception("Appointment search failed")
            status.set_text("An error occurred")
            log.push("Search failed. Check the server logs for details.")

        finally:
            spinner.set_visibility(False)
            cancel_button.disable()



    #with ui.column().classes("w-full items-center gap-6 p-8"):
    #with ui.column().classes("w-full items-center gap-4 p-2 sm:p-8"):

    with ui.row().classes("w-full justify-end"):
        ui.button(
            icon="dark_mode",
            on_click=dark.toggle
        ).props("flat round").bind_icon_from(dark, "value",
            backward=lambda value: "light_mode" if value else "dark_mode"
        )        
    with ui.column().classes("w-full min-h-[85vh] items-center justify-center gap-4 p-2 sm:p-8"):
        ui.label("MedClick").classes("text-5xl text-[#8D34F2]")
        #ui.separator()
        #with ui.card().classes("w-full max-w-xl p-8") as form:
        with ui.card().classes("w-full max-w-xl p-4 sm:p-8 rounded-4xl").props("flat bordered") as form:


            #with ui.grid(columns=2).classes("w-full gap-4"):
            with ui.grid().classes("w-full grid-cols-1 sm:grid-cols-2 gap-4 "):
                first_name = ui.input("First name").props("outlined rounded dense  ")
                last_name = ui.input("Last name").props("outlined rounded dense ")
                hin = ui.input("Health Insurance number").props("outlined rounded dense")
                hin_sequence = ui.input("Sequence Number").props("outlined rounded dense ")
                email = ui.input("Email").props("outlined rounded dense ")
                mobile_phone = ui.input("Mobile phone").props("outlined rounded dense ")
                postal_code = ui.input("Postal code").props("outlined rounded dense ")
                #gender = ui.radio(["femme", "homme"]).props("inline").classes("w-full gender-options")
                gender = ui.toggle(["femme", "homme"]).classes("w-full").props("spread unelevated rounded no-caps")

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
            ).classes("w-full").props("unelevated rounded no-caps")
            #.bind_enabled_from(consent, "value")


        #with ui.card().classes("w-full max-w-xl items-center p-10") as waiting:
        with ui.card().classes("w-full max-w-xl items-center p-4 sm:p-10") as waiting:
            spinner = ui.image(Path(__file__).parent / "loader.svg").classes("w-40") ## fcking annoying
            status = ui.label("Searching for an appointment...").classes( "text-2xl text-[#8D34F2]")
            log = ui.log(max_lines=100).classes(
                "w-full h-48 rounded-2xl p-4 "
                "bg-[#F4F4F5] dark:bg-[#27272A] "
                "text-gray-700 dark:text-gray-300"
            )
            cancel_button= ui.button(
                "Cancel",
                on_click=cancel
            ).props("outline color=negative")
        waiting.set_visibility(False)
        ui.timer(0.2, update_logs)


#ui.run()
ui.run(host="0.0.0.0",port=int(os.getenv("PORT", 8080)),reload=False, favicon='') # render stuff