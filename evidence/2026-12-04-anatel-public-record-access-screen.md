# E119: Anatel public product-record route access screen

**Capture date:** 2026-12-04

**Goal ID:** G012, peripheral identities.

**Research question:** Does Anatel's public homologated-product listing expose a searchable MLR-W09 record or technical report through an unauthenticated page request?

**Scope:** Read the official Anatel service page and make one read-only curl invocation to the linked Mosaico public product-listing route. Curl's redirect-following option was enabled, so the invocation may have issued more than one GET. No search form was submitted, no login was attempted, and no credentials or account data were provided. No contact was made with Huawei, Anatel, or a certification provider.

**Tools:** Browser-backed web search/open (version not exposed), curl 8.7.1, Python 3.14.4 standard-library `subprocess` and `html.parser`.

## Findings

**External:** Anatel's [official service page](https://www.gov.br/pt-br/servicos/homologar-produtos-de-telecomunicacoes-anatel) describes the conformity and homologation process and links to Anatel's systems. The Mosaico/SCH [product-listing route](https://sistemas.anatel.gov.br/mosaico/sch/publicView/listarProdutosHomologados.xhtml) is the official URL for consulting homologated products, as recorded in E115.

**Observed:** The browser open tool could not access the Mosaico listing URL. The curl invocation completed with exit 0; after redirect following, its final response had HTTP 200 and a 6,129-byte body. That body was a generic page titled `Entrar em internet`. Its one form contained fields named `credentialId`, `login`, `password`, and `username`; it did not contain the product-listing search form. The effective URL was not captured, so the response cannot be attributed to the original route rather than a redirect destination. No query was submitted. The final response did not expose the MLR-W09 record or a technical report.

**Inference:** This unauthenticated curl invocation did not provide a route to inspect the underlying certificate record. It does not show whether the report is absent, whether the public listing is temporarily unavailable, or whether the request was redirected by an access-control or routing layer.

**Unknown:** Whether the Mosaico record includes technical report attachments, whether a redirect occurred and its destination, why the final response was a generic login page, and whether the conformity report `NCC 29647/26` is publicly available through another unauthenticated route.

**Not tested:** Submitting the homologation number, signing in, using credentials, contacting a government or certification office, or viewing any certificate/report attachment. The E115 Anatel open-data row remains the last verified exact-model regulatory record; it identifies no chip, module, or driver.

## Reproduction

The command makes one curl invocation using its default GET behavior and follows redirects. The displayed HTTP status and parsed body describe the final response; the effective URL was not captured:

```python
import subprocess
from html.parser import HTMLParser

url = 'https://sistemas.anatel.gov.br/mosaico/sch/publicView/listarProdutosHomologados.xhtml'
response = subprocess.run(
    ['curl', '-sS', '-L', '--max-time', '30', '-w', '\nHTTP_STATUS:%{http_code}', url],
    capture_output=True,
)
body, _, status = response.stdout.rpartition(b'\nHTTP_STATUS:')

class PageSummary(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = []
        self.inputs = []
        self.forms = 0
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'title':
            self.in_title = True
        if tag == 'form':
            self.forms += 1
        if tag == 'input' and attrs.get('name'):
            self.inputs.append(attrs['name'])

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title.append(data.strip())

page = PageSummary()
page.feed(body.decode('utf-8', 'replace'))
print('curl_exit=' + str(response.returncode))
print('http_status=' + status.decode('ascii', 'replace'))
print('body_bytes=' + str(len(body)))
print('page_title=' + ' '.join(value for value in page.title if value))
print('form_count=' + str(page.forms))
print('input_names=' + ','.join(sorted(set(page.inputs))))
```

Sanitized result:

```text
curl_exit=0
http_status=200
body_bytes=6129
page_title=Entrar em internet
form_count=1
input_names=credentialId,login,password,username
```

The code prints only the sanitized page summary; it does not print or save the response body or credential field values.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the parser matches the sanitized fields and the conclusions leave report availability unknown. It noted that `-L` can follow redirects, so this record describes the final response and does not identify the effective URL. No human validation was recorded.

**Sources:** [Anatel service page](https://www.gov.br/pt-br/servicos/homologar-produtos-de-telecomunicacoes-anatel), [Mosaico public listing route](https://sistemas.anatel.gov.br/mosaico/sch/publicView/listarProdutosHomologados.xhtml), and [E115](2026-12-03-mlr-w09-radio-certification-screen.md).

**Status:** G012 remains unresolved. E137 later confirms the listing URL redirects to Anatel's SSO before any search. Revisit only if the record or conformity report becomes accessible through an independent public, unauthenticated route, or exact-model firmware/device-tree evidence becomes available. Do not use credentials or repeat denied device reads.
