# MedClick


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


## Old CLI

Still available to call it using exhaustive parameters

```sh
python3 lib/medclick.py --first-name "X" --last-name "X" --hin "XXXX11112222" --hin-sequence "12" --email "X@X.com" --mobile-phone "5141231234" --postal-code "H1H1H1" --gender femme
```
