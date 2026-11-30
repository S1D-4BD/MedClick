# MedClick


## using a profile (JSON)

must be saved under `profiles/`
```sh
python3 lib/medclick.py samia
```

Pour ajouter un profil, créez un fichier `profiles/nom.json` avec les champs
suivants. Toutes les valeurs doivent être des chaînes de caractères, notamment
la séquence et le numéro de téléphone, afin de préserver les zéros initiaux.

```json
{
  "first_name": "Prénom",
  "last_name": "Nom",
  "hin": "XXXX11112222",
  "hin_sequence": "08",
  "email": "exemple@example.com",
  "mobile_phone": "5141231234",
  "postal_code": "H1H1H1",
  "gender": "femme"
}
```

Le genre doit être `homme` ou `femme`. Le nom du profil peut contenir des
lettres, des chiffres, des tirets et des traits de soulignement. Les options
fournies sur la ligne de commande remplacent les valeurs du profil :

```sh
python3 lib/medclick.py samia --postal-code "H1H1H1"
```

Les profils contiennent des renseignements personnels sensibles. Le dossier
`profiles/` est ignoré par Git ; ne partagez pas ces fichiers et protégez leur
accès. Ils ne sont pas chiffrés.

## Utiliser les arguments directement

Le mode existant reste disponible :

```sh
python3 lib/medclick.py --first-name "X" --last-name "X" --hin "XXXX11112222" --hin-sequence "12" --email "X@X.com" --mobile-phone "5141231234" --postal-code "H1H1H1" --gender femme
```
