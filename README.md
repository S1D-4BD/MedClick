![Release](https://img.shields.io/github/v/release/S1D-4BD/MedClick?include_prereleases)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Interface](https://img.shields.io/badge/Interface-GUI%20%2B%20CLI-4EAA25)
[![Render](https://img.shields.io/badge/Deployed%20on-Render-46E3B7?logo=render&logoColor=white)](https://medclick-pdgy.onrender.com)
![Stars](https://img.shields.io/github/stars/S1D-4BD/MedClick?style=social)

# MedClick

Automatic tool for medical appointments in Montreal

## GUI version

Visit the [MedClick website](https://medclick-pdgy.onrender.com) on phone or PC to search for appointments (includes a dark mode)

### Mobile preview

<img src="./mobile_preview.png" alt="MedClick mobile interface" width="300">

## Playwright version

Install the dependencies and Chromium in your virtual environment:

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium
```

Run the Playwright version with a profile:

```sh
python lib/medclick.py samia
```

The script attempts to book the first available appointment. It reports a
confirmation only after the site opens its confirmation page. If the site does
not show the expected loading or booking state, the script stops with an error.

## using a profile (JSON)

Must be saved under `profiles/`

```sh
python3 lib/medclick.py samia
```

To add a profile, write a json as `profiles/name.json` following the structure :

```json
{
  "first_name": "first name",
  "last_name": "last name",
  "hin": "XXXX11112222",
  "hin_sequence": "08",
  "email": "exemple@example.com",
  "mobile_phone": "5141231234",
  "postal_code": "H1H1H1",
  "gender": "femme"
}
```

/!\ Gender has to be `homme` or `femme`

```sh
python3 lib/medclick.py samia --postal-code "H1H1H1"
```

If an appointment is already taken, the script closes the browser and restarts
the search with a new browser and the same command-line arguments.


## Old CLI

Still available to call it using exhaustive parameters

```sh
python3 lib/medclick.py --first-name "X" --last-name "X" --hin "XXXX11112222" --hin-sequence "12" --email "X@X.com" --mobile-phone "5141231234" --postal-code "H1H1H1" --gender femme
```
