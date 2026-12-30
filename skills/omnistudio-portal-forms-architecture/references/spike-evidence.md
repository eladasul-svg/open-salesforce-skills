# Spike evidence summary (generic, one sandbox, Dec 2026)

Environment: Enterprise-class sandbox, standard OmniStudio runtime with metadata API enabled, LWR "Build Your Own" site, guest user licence. Replace with your own findings; re-run the spike, do not trust these as universal.

| Question | Result | Tag |
|---|---|---|
| Runtime detectable by query | `Settings:OmniStudio` shows `enableStandardOmniStudioRuntime` and `enableOmniStudioMetadata` | V |
| OmniScript + IP + DataMapper deploy by CLI | works; dependency order enforced | V |
| Guest opens OmniScript on new LWR site (page public) | page shell renders; generated component request 401 | V |
| Same on a second, older site with extra guest grants | 401 | V |
| The 401 alone does not prove a missing grant | the same component route answered 401 to an anonymous plain request for the generated module, a non-existent name and a custom component | V (one org) |
| Put the generated component directly on a page to force bundling | rejected: invalid attribute values | V (one org) |
| Compile the OmniScript to an exportable LWC (`OmniLwcCompile` page) on the standard runtime, standard designer | prints DONE, creates no component bundle; cause not verified | V (one org) |
| IP for guest (Apex run-as) | returns nothing | V |
| DataMapper for guest (Apex run-as) | platform access exception for the DataMapper object | V |
| System permission for OmniStudio runtime on Guest licence | assignment rejected by licence | V |
| Hebrew language choice | no Hebrew in the OmniScript language list (English or Multi-Language) | V |
| Guest file upload | 403 in one org with documented prerequisites | V (one org) |
| Support enablement is the cause | unproven | NOT VERIFIED |
| Licence covers guests | unknown | NOT VERIFIED |
| Per-guest rate limit, native CAPTCHA | none found | NOT VERIFIED |
