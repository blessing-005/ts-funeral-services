# TS Funeral Services — Data Audit

## Review-build source priority
The private review build uses `TS_FUNERAL_SOURCE_OF_TRUTH.txt` as the primary business-information authority. Public web research was used only to detect conflicts and improve implementation standards; it was not allowed to silently overwrite supplied client data.

## Supplied and displayed values
| Field | Supplied value | Review build | Status |
|---|---|---|---|
| Business name | TS Funeral Services | TS Funeral Services | Confirmed from supplied source |
| Public brand display | TS FUNERAL | TS FUNERAL | Confirmed from supplied branding |
| Tagline | The final touch of love... | The final touch of love... | Confirmed from supplied logo material |
| Contact name | Theo | Theo / TS Funeral Services on Contact page | Confirmed from supplied branding |
| Phone / WhatsApp | +27 73 116 4143 | +27 73 116 4143 | Confirmed from supplied branding and Facebook-details screenshot |
| Email | sanenatheo38@gmail.com | sanenatheo38@gmail.com | Confirmed from supplied Facebook-details screenshot |
| Address | 12 Greenvale Court, Cape Town, South Africa, 7490 | Same | Supplied source; owner reconfirmation required before public launch |
| Operating status | Always open | Always open | Confirmed from supplied Facebook-details screenshot; owner reconfirmation recommended |
| Facebook identity | TS Funeral Services | Stored as identity text only; no guessed URL | Supplied source |

## Web research performed on 2026-08-21

### 1. Cape Town structured business result with matching phone
A current structured business search returned a listing named **TS FUNERALS** with the same phone number **+27 73 116 4143**, but with the address **9th Ave, Elsie's River, Cape Town, 7490, South Africa**.

Decision for review build: **do not overwrite the supplied address**. Keep `12 Greenvale Court...` in the review build and require owner confirmation before public launch.

### 2. `tsfunerals.co.za` appears to be a different TS business
Web search also found a site branded **TS Funerals** at `tsfunerals.co.za` using Soweto / Irvin Khoza Centre contact details, different phone numbers, a different email address and different brand language. Because those details conflict substantially with the supplied Cape Town TS Funeral Services data, this website was treated as a **different or unrelated business** and none of its business facts, testimonials, services, staff, history, prices or claims were imported.

### 3. General funeral-site research
Current South African funeral-service sites such as AVBOB and Doves reinforce several useful UX patterns: immediate contact access, clear service categories, branch/location clarity, mobile-friendly navigation and direct help routes. These patterns informed usability only; no wording, branding, factual claims or copyrighted photography was copied.

## Unresolved before public production
- Confirm whether `12 Greenvale Court` remains the correct public address or whether the same-phone `9th Ave, Elsie's River` listing reflects a newer/alternate location.
- Confirm that +27 73 116 4143 remains the preferred public phone and WhatsApp number.
- Confirm that `Always open` is still accurate and suitable for publication as an operating-status claim.
- Confirm exact Facebook page URL before adding a clickable social link.
- Confirm the exact current service scope, especially any cremation-specific service wording.
- Confirm any package/pricing information before adding prices; none is published in this build.
