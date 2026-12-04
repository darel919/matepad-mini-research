# E142: Anatel certification-document visibility and public-dashboard screen

**Capture date:** 2026-12-04

**Goal ID:** G012, peripheral identities.

**Research question:** Does a newly reviewed official Anatel public-products dashboard expose the MLR-W09 certification attachments, and what does Anatel's current certificate procedure say about public access?

**Scope:** Read the official Anatel product dashboard and Ato 4084; retrieve the dashboard's static HTML and make one no-follow GET to its linked certification-system root. Re-fetched the official certified-products dataset, required its archive size and SHA-256 to match E115, and inspected only the model row's date-related fields plus a bounded search of CSV header names for attachment/access fields. Reused E137's direct Mosaico listing-route result; no target identifiers were submitted to a form. Did not execute page JavaScript, query the Qlik engine, follow redirects, use credentials, or contact anyone. No device was queried.

**Tools:** Browser-backed web search/open (version not exposed); curl 8.7.1 / libcurl 8.7.1 using SecureTransport and LibreSSL 3.3.6; Python 3.14.4 standard library (`csv`, `datetime`, `hashlib`, `html.parser`, `io`, `re`, `subprocess`, `urllib.parse`, `zipfile`); macOS 27.2.1. The browser page is dated 2026-12-04 when accessed; Ato 4084 displays publication 2020-07-31, update 2021-01-21, and status `AtoVigente`.

## Findings

**External:** Anatel's [Consulta de Produtos dashboard](https://informacoes.anatel.gov.br/paineis/certificacao-de-produtos/consulta-de-produtos) describes metadata fields for certified products: product type, model, manufacturer, homologation number, Certificate of Conformity Technical number, and validity date. It directs readers to the [Sistema de Certificação e Homologação](https://sistemas.anatel.gov.br/sch/) for more detailed information. The page is a JavaScript/Qlik dashboard.

**Observed:** A static HTTPS GET to the dashboard returned HTTP 200. The primary capture was 85,437 bytes; the independent reviewer’s separate capture was 85,357 bytes. Both captures found 457 link-like values and the same four unrelated Anatel quality-data/portal path matches. The static HTML had no Mosaico product-listing path or PDF filename. The varying body length is not used to support the conclusion. This checks only the static page source: JavaScript and Qlik requests were not executed, and no dashboard record or export was queried.

A no-follow GET to the dashboard's linked system root, `https://sistemas.anatel.gov.br/sch/`, exited 0 with zero stderr bytes and returned `HTTP/1.1 302 Found`, with `Location` set to the Mosaico public product-listing path. E137 records a separate direct, no-follow GET to that listing path returning HTTP 302 with `Location` set to Anatel's SSO before a product search. Neither request followed its redirect. No attachment or report was reached.

**External:** Ato 4084's section 5.2 requires the Designated Certification Organism to register the conformity certificate and other process documents in Anatel's certification/homologation system. Section 7.4 says Anatel will publicize relevant certification and homologation documents through that system except those restricted by law. Section 7.4.1 permits a one-time, temporary public-view restriction of test reports, product photographs, manuals, and Anatel seals for up to 120 days when the applicant gives the reason; after that period, those documents become public. The official text is marked `AtoVigente` at capture. It does not identify the attachments or access state for the MLR-W09 record.

**Observed:** The current Anatel certified-products archive returned HTTP 200, 8,057,795 bytes, and the same SHA-256 as E115. Its CSV member contained 21 columns, 191,702 rows, and one MLR-W09 row. Three date fields were present: `Data do Certificado de Conformidade Técnica` was `01/04/2026`, `Data da Homologação` was `06/04/2026`, and `Data de Validade do Certificado` was `2028-04-01 00:00:00.000000`. A bounded header-name search for `anex`, `document`, `arquivo`, `relat`, `url`, `link`, `visib`, `restri`, and `attachment` returned no CSV columns; this does not exclude differently named fields.

**Inference:** Treating the two slash-formatted dates as DD/MM/YYYY, consistent with the Brazilian source and the same row's ISO-formatted validity date, gives elapsed intervals of 247 days from the CCT date and 242 days from the homologation date to capture. Ato 4084 describes intended public visibility for certificate-of-conformity documents, which is relevant to the CCT field in E115, while allowing a limited temporary restriction for specified attachment types. Although both recorded dates precede capture by more than 120 days, the rule does not state in the inspected text when the restriction clock starts; the dataset has no restriction date/status field with those names, and a legal exception may also apply. Therefore these dates do not prove that a restriction has expired. The newly reviewed dashboard provides a public summary route but points to the certification system for more detail. The no-follow GET to that system's root returns the Mosaico listing path; E137's separate no-follow GET to the listing returns the SSO path. The bounded header-name search found no attachment/access field with the selected terms, but other names are not excluded. These observations do not establish that a report is absent, restricted, or inaccessible through every public route.

**Unknown:** Whether the MLR-W09 process includes a test report or other attachment, whether an attachment was temporarily restricted, the date from which any restriction ran, any legal exemption, its attachment ID, its contents, and whether another official unauthenticated route exposes it. The dataset dates narrow the timeline but do not reveal the restriction state.

**Exploratory lead, not used to infer target access:** A separate GPT-6-luna (max) research pass reported that a no-credential GET to Anatel's generic public attachment-download path returned HTTP/2 200 with a PDF content type for an unrelated Mosaico block-licensing manual; HEAD to that same unrelated URL returned HTTP/2 401. Its source was a search-result attachment URL without a stable landing page, and no official source linked that downloader or an attachment ID to the MLR-W09 SCH record. This observation was not independently reproduced here; no attachment ID was retained or guessed, and it does not establish target access.

**Limitations:** The dashboard's record data is JavaScript-rendered, and its Qlik engine was not queried. The static HTML link scan does not inspect runtime-generated links. E137's SSO result is scoped to the Mosaico listing URL and capture date. Ato 4084 is a general procedure, not evidence about the contents or privacy state of a specific case file.

**Not tested:** Dashboard search or export, JavaScript/Qlik requests, redirect following, SSO, form submission, credentials, document download, guessed attachment IDs, any device operation, or the underlying conformity report.

## Reproduction

The static dashboard retrieval was performed by Python `subprocess.run` with curl arguments `['curl', '-sS', '--max-time', '30', '-w', '\\nHTTP_STATUS:%{http_code}', 'https://informacoes.anatel.gov.br/paineis/certificacao-de-produtos/consulta-de-produtos']`. The response was parsed in memory; no body was saved. Sanitized output:

```text
curl_exit=0
http_status=200
body_bytes=85437
link_like_elements=457
attachment_path_matches=4
has_mosaico_public_record_path=False
has_cct_report_filename=False
```

The linked system root was requested once without following redirects:

```text
curl -sS --http1.1 --max-time 30 -D - -o /dev/null https://sistemas.anatel.gov.br/sch/
```

Sanitized result:

```text
curl_exit=0
status=HTTP/1.1 302 Found
location=https://sistemas.anatel.gov.br/mosaico/sch/publicView/listarProdutosHomologados.xhtml
stderr_bytes=0
```

The official dataset check used Python `subprocess.run` with curl arguments `['curl', '-sS', '--max-time', '60', '-w', '\\nHTTP_STATUS:%{http_code}', 'https://www.anatel.gov.br/dadosabertos/paineis_de_dados/certificacao_de_produtos/produtos_certificados.zip']`. The response was kept in memory and accepted only if its size and SHA-256 matched E115. Python `zipfile`, `csv`, `re`, and `hashlib` parsed the named CSV member and checked only date-field values and selected header-name terms; a separate standard-library date subtraction computed elapsed days. Only header-name matches, row counts, and three date values were emitted. Sanitized output:

```text
curl_exit=0
http_status=200
archive_bytes=8057795
archive_sha256=56bae3ffff56c5b128c3fbaed2f11f1c0c4899e36449f2307fcb85f4c5101374
csv_bytes=53865874
csv_rows=191702
header_count=21
mlr_w09_rows=1
date_related_headers=['Data da Homologação', 'Data do Certificado de Conformidade Técnica', 'Data de Validade do Certificado']
target_date_values={'Data da Homologação': '06/04/2026', 'Data do Certificado de Conformidade Técnica': '01/04/2026', 'Data de Validade do Certificado': '2028-04-01 00:00:00.000000'}
attachment_access_related_headers=[]
CCT_days_elapsed=247
homologation_days_elapsed=242
```

**Sources:** Anatel [Consulta de Produtos dashboard](https://informacoes.anatel.gov.br/paineis/certificacao-de-produtos/consulta-de-produtos), [Ato 4084](https://informacoes.anatel.gov.br/legislacao/atos-de-certificacao-de-produtos/2020/1447-ato-4084), and [Sistema de Certificação e Homologação](https://sistemas.anatel.gov.br/sch/), accessed 2026-12-04; [E115](2026-12-03-mlr-w09-radio-certification-screen.md) and [E137](2026-12-04-anatel-sso-redirect-screen.md).

**Independent review:** A separate GPT-6-luna (max) reviewer reproduced the link-count and redirect results, confirmed Ato 4084's clauses and dashboard field description, and found no privacy or scope issue. Its capture had a different static body length (85,357 bytes versus 85,437 bytes here); this report records both and does not rely on length for its conclusions. In a follow-up, it re-fetched the certified-products archive and confirmed its SHA-256 matches E115, interpreted the slash-formatted dates as DD/MM/YYYY using the Brazilian source and same-row ISO validity date, and verified the 247/242-day arithmetic to the 2026-12-04 capture date. It found no date, privacy, or scope issue; README wording was updated to state that the redirects came from separate no-follow requests.

**Next:** Keep G012 unresolved. Revisit only if an official public source exposes the MLR-W09 attachment ID or the listing becomes accessible without authentication. Do not guess IDs or repeat denied device reads.
