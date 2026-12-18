# What was granted/tried for a guest running OmniStudio (one sandbox, Dec 2026)

Documented grant set [DOC]: clone the standard OmniStudio user permission set; Read plus read-all-fields on process, compilation, element and card objects; add read on data transform and items for DataMapper use; criteria-based guest sharing rule per OmniStudio object; guest profile checkbox to execute OmniStudio components through a site; Apex class access for any Remote Action class.

Observed [V, one org]:
- With all of the above plus licence assignment: guest still got HTTP 401 on the generated OmniScript module on an LWR site; the same on a brand-new default LWR site.
- Apex run-as guest: IP returned nothing; DataMapper raised "You do not have permission to read <DataTransform object>".
- Adding the OmniStudio runtime system permission to a PS for a Guest User: rejected by the user licence.
- Apex DML in a run-as test ignores CRUD: never use it as proof of object permissions.

Not verified: that vendor support enablement for LWR changes any of this; licence terms for guests.
