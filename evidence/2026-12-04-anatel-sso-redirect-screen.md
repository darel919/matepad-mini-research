# E137: Anatel homologation listing SSO redirect screen

**Capture date:** 2026-12-04

**Goal ID:** G012, peripheral identities.

**Research question:** Does Anatel's product-listing route return a public listing page before any search is submitted, or redirect directly to its sign-in service?

**Scope:** One GET to the official Mosaico public-listing URL with redirect following disabled, no query parameters, and no credentials. Only the status line and redirect host/path were retained. No login, form submission, or contact occurred.

**Tools:** curl 8.7.1; Python 3.14.4 standard library; macOS 27.2.1; browser-backed web search/open (version not exposed).

## Findings

**Observed:** The GET exited 0 with zero stderr bytes and returned `HTTP/1.1 302 Found`. Its `Location` host and path were `sso.cloudinfra.anatel.gov.br/realms/internet/protocol/openid-connect/auth`; query parameters were omitted from the retained output. This confirms the direct request was redirected to Anatel's SSO before a product search or report view. E119 had followed redirects and received a generic sign-in page but had not captured the redirect destination.

The safe status wrapper was:

```python
import subprocess
from urllib.parse import urlsplit

url = 'https://sistemas.anatel.gov.br/mosaico/sch/publicView/listarProdutosHomologados.xhtml'
result = subprocess.run(
    ['curl', '-sS', '--http1.1', '--max-time', '30', '-D', '-', '-o', '/dev/null', url],
    capture_output=True,
    text=True,
)
status_line = next((line for line in result.stdout.splitlines() if line.startswith('HTTP/')), '<no status line>')
location = next((line.split(':', 1)[1].strip() for line in result.stdout.splitlines() if line.lower().startswith('location:')), '')
parts = urlsplit(location)
safe_location = f'{parts.scheme}://{parts.netloc}{parts.path}' if location else '<none>'
print('curl_exit=' + str(result.returncode))
print('status=' + status_line)
print('location=' + safe_location)
print('stderr_bytes=' + str(len(result.stderr.encode())))
```

Sanitized output:

```text
curl_exit=0
status=HTTP/1.1 302 Found
location=https://sso.cloudinfra.anatel.gov.br/realms/internet/protocol/openid-connect/auth
stderr_bytes=0
```

**External:** Anatel's [official homologation service page](https://www.gov.br/pt-br/servicos/homologar-produtos-de-telecomunicacoes-anatel), last modified 2026-09-29 when accessed, directs applicants to CERTIFICA and says that service requires a GOV.BR Prata or Ouro account. That describes the homologation service workflow; it does not establish the access policy for the separate public product-listing route.

A browser search result for Anatel's [Ato 3939](https://informacoes.anatel.gov.br/legislacao/component/content/article/150-atos-de-certificacao-de-produtos/2021/1554-ato-3939) mentioned temporary public-visibility restrictions for certain report attachments. The browser open returned an access error, direct curl returned HTTP 404 with a 41,226-byte body, and follow-up exact-phrase searches on the official legal domain returned no results. This search-result text was not independently verified and is not applied to the MLR-W09 report.

**Inference:** This direct request did not expose the MLR-W09 listing or conformity report. It establishes the redirect behavior for this URL at capture time, not that the product record or report is absent from every unauthenticated source.

**Unknown:** Whether another official unauthenticated route exposes the record/report, whether the report is temporarily restricted, and whether its contents identify any radio component.

**Not tested:** Following the SSO redirect, signing in, supplying credentials, submitting the homologation number, or opening attachments.

**Sources:** [Mosaico public listing route](https://sistemas.anatel.gov.br/mosaico/sch/publicView/listarProdutosHomologados.xhtml), [Anatel service page](https://www.gov.br/pt-br/servicos/homologar-produtos-de-telecomunicacoes-anatel), [Ato 3939](https://informacoes.anatel.gov.br/legislacao/component/content/article/150-atos-de-certificacao-de-produtos/2021/1554-ato-3939), [E115](2026-12-03-mlr-w09-radio-certification-screen.md), and [E119](2026-12-04-anatel-public-record-access-screen.md).

**Status:** G012 remains unresolved. No component identity was recovered. No authentication was attempted.

**Independent review:** A separate GPT-6-luna (max) reviewer found no actionable issue. It confirmed the no-follow redirect and sanitized host/path, the scope of the GOV.BR requirement, and that the unverified Ato 3939 search result was not applied to the report. No human validation has been recorded.

**Next:** Do not sign in or retry through credentials. Revisit only if the report appears on an independent official unauthenticated source or exact-model firmware/device-tree evidence becomes available.
