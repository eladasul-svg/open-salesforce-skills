# Translation checklist (fill in per build)

| Where the string appears | Metadata location | English master | Translation | Done |
|---|---|---|---|---|
| Field label / help text | `objects/<Obj>/fields` + `objectTranslations/<Obj>-<lang>` | | | |
| Picklist value label | field valueSet + objectTranslation `picklistValues` | | | |
| Quick action label | `quickActions/` + `translations/<lang>` `<quickActions>` | | | |
| Layout section label | `layouts/` + objectTranslation `<layouts><sections>` | | | |
| Validation rule error message | `validationRules/` + objectTranslation `<validationRules>` | | | |
| Flow screen text / choice / error | Custom Label + `translations/<lang>` `<customLabels>` | | | |
| LWC text | Custom Label imported via `@salesforce/label` | | | |
| Record type / list view / tab / app | respective metadata + translation | | | |

Search before closing. Replace the Unicode range with the script of your second language (the example is the Hebrew block):

```bash
# Non-English characters in master metadata = a violation (translations folders excluded)
grep -rlP "[\x{0590}-\x{05FF}]" force-app --include=*.xml | grep -v -e objectTranslations -e /translations/
```

Run the check as a user of each language (User → Language), and make sure neither sees mixed text.
