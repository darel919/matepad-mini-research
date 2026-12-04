# E144: Anatel dashboard static-source screen

**Goal:** G012, identify whether Anatel's public product dashboard exposes a static route to its detailed certification data.

**Research question:** Do the dashboard's inline scripts or its first-party `custom-portal.js` show a Qlik app/data endpoint or export mechanism in a bounded static-source scan?

**Target and risk:** Research context is the primary global Wi-Fi MLR-W09 baseline on HarmonyOS 4.3.0.118(C301E3R1P2); only the public Anatel dashboard and same-host portal script were queried. Read-only HTTP GETs only. No form submission, authentication, JavaScript execution, Qlik request, or device operation.

**Method:** Used Python 3.14.4 standard-library `HTMLParser`, `hashlib`, and `subprocess` to fetch the dashboard and same-host script with `curl -q -sS --max-time 30 -w 'HTTP_STATUS:%{http_code}' <URL>`. Curl's `-q` was its first option, so it did not read a curl configuration file; default TLS verification remained enabled and redirects were not followed. Parsed script references and inline blocks in memory. Counted selected case-insensitive markers only in the five inline script blocks and the fetched portal script. The `custom-portal.js` path was taken from a first-party script reference in the dashboard; its cache-busting query was omitted from the second request. No raw response was retained.

**Tools:** curl 8.7.1 / libcurl 8.7.1 with SecureTransport and LibreSSL 3.3.6; Python 3.14.4 standard library; macOS 27.2.1.

**Observed:** The final config-disabled dashboard capture returned HTTP 200, 85,437 bytes, SHA-256 `8788ecc610f387f9a5cd3b95d4fe63c33b95e6a17e909ab57f3543dc4b3672e9`. It contained 13 script references, five inline script blocks, one form, zero iframes, and five input elements. The form was not submitted. Three same-host script paths contain `qlik`: `engine-api-qlik.js`, `visualization-overlay.js`, and `loading-overlay.js`.

The five inline blocks had zero occurrences of each selected marker: `qlik`, `openapp`, `websocket`, `engine`, `export`, `download`, `csv`, and `api`.

The first-party `custom-portal.js` returned HTTP 200, 4,457 bytes, SHA-256 `461c0061d15e47c3469b336233fd18efcf699eb1c3b3897b1f437e6699edf315`. The selected markers `qlik`, `openapp`, `websocket`, `wss://`, `app_id`, `appid`, `engine`, `export`, `csv`, `api`, `xmlhttprequest`, and `fetch(` each occurred zero times. `download` occurred twice in generic menu-label code that renders the “Dados Brutos” label and download icon.

**Inference:** The checked inline blocks and `custom-portal.js` reveal no Qlik app/data marker or request/API/export-call marker. The two `download` hits in `custom-portal.js` are generic menu-label code, not a destination or request. The three Qlik-related script references do not identify an app or prove how its data is loaded.

**Unknown:** The live Qlik app configuration, data requests, export route, and any Anatel conformity-report or attachment ID remain unknown.

**Limitations and corrections:** The linked Qlik scripts were not fetched or executed, and no browser runtime, dashboard export, or form was used. An initial local response wrapper failed to split its HTTP status trailer because of delimiter escaping; that result was discarded and the requests were repeated with a corrected wrapper. A whole-document marker count was also discarded because it included markup and script references; the reported inline counts use only the five parsed inline blocks from the consolidated capture. The final replay used `curl -q` to exclude curl configuration. My earlier captures measured 85,435 and 85,437 bytes; the independent review capture measured 85,436 bytes. Their hashes differed, and their raw bodies were not retained, so the changed bytes are unknown. The reported digest and counts come from the same final capture.

**Independent review:** A separate GPT-6-luna (max) reviewer re-fetched the dashboard and `custom-portal.js` with curl configuration disabled. It confirmed the script/inline counts, all three Qlik script basenames, the `custom-portal.js` size/hash, and the selected marker counts. Its dashboard capture was 85,436 bytes with a different hash but the same parsed counts. It confirmed the distinction between absent app/data or request/export-call markers and the two generic `download` menu labels. The reviewer found no privacy or scope issue. No human validation has been recorded.

**Sources:** [Anatel Consulta de Produtos dashboard](https://informacoes.anatel.gov.br/paineis/certificacao-de-produtos/consulta-de-produtos) and its first-party [`custom-portal.js`](https://informacoes.anatel.gov.br/paineis/templates/padraogoverno01/js/custom-portal.js), accessed 2026-12-04; [E142](2026-12-04-anatel-certificate-document-visibility-screen.md).

**Next:** Keep G012 unresolved until an official route exposes the target record or attachment. Do not infer a runtime data path from static script references.
