# E145: FCC equipment-authorization search access screen

**Goal:** G012, check whether the official FCC Equipment Authorization System (EAS) generic search endpoint is reachable before attempting any model query.

**Research question:** Does a zero-parameter GET to the official EAS generic-search URL return a public search page?

**Target and risk:** Research context is the primary global Wi-Fi MLR-W09 baseline on HarmonyOS 4.3.0.118(C301E3R1P2); only the public FCC EAS URL was queried. Read-only GET with no query parameters, cookies, or supplied credentials. No device was accessed, no form was submitted, and no access restriction was bypassed.

**Method:** Sent `curl -q -sS --max-time 30 -w 'HTTP_STATUS:%{http_code}' https://apps.fcc.gov/oetcf/eas/reports/GenericSearch.cfm`. Curl's `-q` was its first option, so it did not read a curl configuration file; default TLS verification remained enabled and redirects were not followed. No cookies or credentials were supplied. Parsed the returned body in memory with Python 3.14.4 standard-library `HTMLParser`; did not retain the body. This config-disabled replay supersedes the initial request, whose curl invocation did not disable configuration-file loading.

**Tools:** curl 8.7.1 / libcurl 8.7.1 with SecureTransport and LibreSSL 3.3.6; Python 3.14.4 standard library; macOS 27.2.1.

**External:** FCC 15-92 paragraph 6 and footnote 12 identify the Equipment Authorization System as the place to access the Commission's equipment database, which the order says includes certification applications, test reports, and other material. The order does not establish that an MLR-W09 FCC record exists.

**Observed:** The config-disabled zero-parameter request returned HTTP 403 with a 417-byte response body and no stderr; its SHA-256 was `020d23a3eee745ad96c3c1113da9c4648b5336c921305d6282fd8c2b3b3c5d33`. The parsed body had zero forms and zero input elements and did not contain the literal `MLR-W09`. An earlier request also returned HTTP 403 and 417 bytes but had a different hash; its body was not retained, so the difference is unknown.

**Inference:** This request was denied before a public search form was available. The response does not establish whether the generic EAS works for other clients or whether an FCC record exists for this model.

**Unknown:** Any FCC ID associated with MLR-W09, whether the FCC database contains a relevant record, and whether a permitted public route is available.

**Limitations and not tested:** No model or FCC ID search was submitted; no credentials, cookies, alternate endpoints, or bypasses were used. An attempted browser open of the FCC PDF was inaccessible in the browser tool; the official FCC domain's indexed copy of FCC 15-92 page 4 was used to confirm the cited description of the EAS and database.

**Independent review:** A separate GPT-6-luna (max) reviewer repeated the zero-parameter request with curl configuration disabled and reproduced HTTP 403, 417 response bytes, zero forms/inputs, and no `MLR-W09` literal. Its response hash differed from this capture, so the report treats the hash as capture-specific and makes no claim about record existence. The reviewer confirmed the FCC order citation and found no privacy, bypass, form-submission, or device-interaction issue. No human validation has been recorded.

**Sources:** [FCC 15-92, page 4](https://docs.fcc.gov/public/attachments/FCC-15-92A1.pdf#page=4), accessed 2026-12-04; [FCC Equipment Authorization System generic search](https://apps.fcc.gov/oetcf/eas/reports/GenericSearch.cfm), accessed 2026-12-04; [E115](2026-12-03-mlr-w09-radio-certification-screen.md).

**Next:** Keep G012 unresolved. Do not interpret the denied request as evidence for or against an FCC record; use another official, accessible public source if one is identified.
