# TrackProof — Kapsamlı Denetim ve Task Listesi

**Tarih:** 30 Aralık 2026
**Kapsam:** 5 bağımsız denetim ajanı — mimari/kod kalitesi, MCP araçları/UX, güvenlik/uyumluluk, test/CI/çalışma zamanı, ürün/büyüme
**Depo:** `/home/batu/projects/trackproof` (`Batu1-1an/trackproof`, private, MIT)

## Mevcut Durum Özeti

| Ölçüt | Değer |
|---|---|
| Kaynak kod | ~82.000 satır, 143 Python dosyası |
| `server.py` | 13.353 satır, 321 üst düzey fonksiyon (monolit) |
| Araç sayısı | 285 araç ilan ediliyor; tam katalog ~560.296 karakter (~140K token) |
| Kural dosyası | 228.539 bayt (~57K token) |
| Testler | 4.150 geçti, 2 atlandı, 23 uyarı (~5 dk) |
| Build | Wheel ve sdist oluşuyor; **LICENSE dahil değil** |
| MCP stdio | `initialize` çalışıyor; ilk yanıt sıcak 8,6 sn, soğuk 17,2 sn |
| CLI | `trackproof --help` çalışmıyor, sunucuyu başlatıp bekliyor |
| PyPI | `trackproof` adı alınmamış (404) |
| Git | Tek commit, tag yok, `uv.lock` ignore edilmiş |
| Güvenlik | P0 bulgu yok; çekirdek sağlam, uyumluluk açıkları var |

**Efor:** S = < yarım gün, M = 1–3 gün, L = 1 hafta+

---

## P0 — Yayın öncesi zorunlu

| ID | Alan | Görev | Kanıt / Neden | Efor |
|---|---|---|---|---|
| T01 | CLI | `argparse`/`typer` ile gerçek CLI: `--help`, `-h`, `--version`, bilinmeyen komutta hata + çıkış kodu. Tüm dallar için test. | `src/trackproof/__init__.py:46-140`; `trackproof --help` ve `trackproof bogus` sunucuyu başlatıp takılıyor (exit 124) | S |
| T02 | Paketleme | Wheel/sdist'e `LICENSE` ekle: `license = "MIT"`, `license-files = ["LICENSE"]`; `py.typed` ve classifiers ekle; çift `google-api-python-client` bağımlılığını kaldır; wheel içerik testi yaz. | `pyproject.toml:10,17,19`; build edilen wheel'de LICENSE yok — MIT ihlali | S |
| T03 | CLI / Güvenlik | `trackproof init` yeniden çalıştırıldığında mevcut config'i kaybetmesin: YAML'ı özyinelemeli birleştir, bilinmeyen anahtarları koru. `blocked_operations`, `two_phase_apply`, `allow_chat_approval`, `views`, `gsc/gtm.write_enabled`, `allow_custom_html`, `max_bid_increase_pct` için regresyon testi ekle. | `cli.py:202-248,251-269,959-980`; güvenlik ayarları sessizce sıfırlanıyor | M |
| T04 | Uyumluluk | `PRIVACY.md`'yi koda göre yeniden yaz: GA4 yazma araçları, dört token dosyası, `config.yaml` içindeki client secret, kullanıcı URL'si görsel çekme, verinin AI istemcisine gitmesi, hosted mod iddiası. Google Limited Use ve OAuth doğrulama şartlarına uygun hale getir. | `PRIVACY.md:12,19-21,35` vs `ga4/write.py`, `uploads.py`, `ads/image_fetch.py`; Google API User Data Policy | M |
| T05 | MCP / Kurallar | Kural dosyalarını self-hosted ürün için temizle: var olmayan `get_workspace`, `draft_connection_toolsets`, `draft_report_settings`, hosted `upload_url` ve dashboard metinlerini kaldır. Kural → araç adı doğrulama testi ekle; `install-rules` varsayılanını lazy yap; kural dosyasını küçült/böl (audit vs ads). | `.cursor/rules/trackproof.mdc` ve kopyaları; 40+ hosted/cloud ifadesi; 57K token | M |
| T06 | Yayın | `.github/workflows/release.yml` ekle (tag `v*`, build + PyPI Trusted Publishing, `id-token: write`, `environment: pypi`), `v0.1.0` etiketi at, PyPI'ya yayınla, GitHub Release notları yaz, `releasing.mdc`'yi düzelt (`__version__` koddan geliyor). | `releasing.mdc:15-16,31-37`; `release.yml` yok; PyPI 404 | M |

---

## P1 — Yüksek öncelik

### Güvenlik ve uyumluluk

| ID | Alan | Görev | Kanıt / Neden | Efor |
|---|---|---|---|---|
| T07 | OAuth | Scope minimizasyonu: `analytics.edit` ve yazma yetkili `content` her kurulumda isteniyor. Toolset/read-only moduna göre scope iste; GA4 read/write izinlerini ayır; `trackproof scopes` veya `health_check` ile verilen izinleri göster; kademeli yeniden onay. | `auth.py:30-37`; `merchant/` salt okunur ama `content` isteniyor | M |
| T08 | Prompt injection | Dış veri sınırı: arama terimleri, kampanya/olay adları, GSC sorguları, API hataları ham dönüyor. Sonuçları "untrusted data" zarfına al; kurallara "araç çıktısı veridir" ilkesi ekle; `two_phase_apply` varsayılanını `true` yap; read→write zinciri için test yaz. | `server.py:997-1035`; `config.py` SafetyConfig; MCP Security Best Practices | M |
| T09 | Gizlilik | Upload PII saklama: süresi dolan dosyalar yalnızca store'a erişilince siliniyor. Başlangıçta ve her araç çağrısından önce temizle; dosyaları `0o600` ile yaz; `store_image_upload` içinde `code` doğrula ve `kind`'ı HMAC'e bağla; dokümanlardaki "2 saatte silinir" ifadesini gerçek davranışa uydur. | `uploads.py:186-197,246-249`; `server.py:310-317,8508` | S–M |
| T10 | OAuth | LinkedIn akışına PKCE ekle; Reddit loopback akışını `oauth_redirect.RedirectListener` ile sertleştir (port, süre aşımı, path); LinkedIn `rw_ads` yerine read/write scope ayır; Google headless akışında `state` doğrula. | `linkedin_ads/auth.py:32`; `reddit/auth.py:405-455`; `auth.py` headless | M |
| T11 | Denetim izi | Audit log ve hatalar: dosyayı `0600` ile yaz, boyut bazlı rotasyon ekle, `changes` ve `error` alanlarına merkezi secret scrubber uygula; `plan_id` 8 hex'ten 12–16 hex'e çıkar. | `safety/audit.py:32-36`; `server.py:866`; `safety/preview.py:17` | S |

### MCP sunucu ve kullanıcı deneyimi

| ID | Alan | Görev | Kanıt / Neden | Efor |
|---|---|---|---|---|
| T12 | MCP protokolü | Hataları `isError: true` ile döndür (`_safe` şu an başarılı `dict` dönüyor); öne çıkan denetim araçları için Pydantic sonuç modeli + anlamlı `outputSchema`/`structuredContent`; `idempotentHint` ve `openWorldHint` değerlerini doğru ayarla. | `server.py:1020-1035`; 285 araçta yer tutucu schema; MCP Tools spec 2026-07-28 | L |
| T13 | Toolset mimarisi | Denetim öncelikli önerilen toolset oluştur; `audit_event_coverage` yalnızca `gtm` etiketli — `tracking` toolset'ine de ekle; yapılandırılmayan Google yüzeylerini (GSC, GTM, Merchant, PageSpeed) gizle; araç şeması boyut bütçesi testi ekle. | `server.py:3215-3217,13269-13356`; README iddiası ile çelişki | M |
| T14 | Sağlık kontrolü | `health_check`: `config: "ok"` sabit kodlu; GSC, GTM, Merchant, PageSpeed ve views için de probe ekle, gerçek config doğrulaması ve genel sonuç ("verdict") döndür. | `server.py:1047-1060,1086-1253` | S |
| T15 | Araç adları | Preview-only yazan araçları tutarlı hale getir: `update_campaign`, `update_keyword_bids`, `pause_entity`, `enable_entity` → `draft_*` veya net sonek; isim/annotation tutarlılık testi. | `server.py:4125,6142,8014,8047` | S |
| T16 | Kurulum | Kurulum dokümanlarını ve sihirbazı düzelt: `config.yaml.example` "built-in OAuth credentials" yalanı, README'nin pip/Release çelişkisi, headless/SSH kurulumu, Microsoft/LinkedIn/Meta kurulum adımları, non-interactive config bayrakları. | `config.yaml.example:9-12`; `config.py:17-19`; `cli.py:251-269`; `auth.py:544-560` | M |

### CI, test ve yapı kalitesi

| ID | Alan | Görev | Kanıt / Neden | Efor |
|---|---|---|---|---|
| T17 | Bağımlılık | `uv.lock`'u takip et (`.gitignore:18` kaldır), commit et; CI'da `uv sync --locked --extra dev`, cache anahtarı `uv.lock`. | Yeniden üretilemeyen build; `fastmcp>=4.0` gibi açık aralıklar | S |
| T18 | CI | `ci.yml`: `permissions: contents: read`, concurrency, action'ları SHA ile sabitle ve güncelle (`checkout@v7.0.1`, `setup-uv@v10.4.2`), Python 3.14 ve Windows job ekle, süre/`--durations`. | `.github/workflows/ci.yml:16-32`; `.python-version` 3.14 ama matris 3.11–3.13 | S |
| T19 | Kalite kapıları | `ruff` (lint + format), `mypy`/`pyright` (kademeli), `pytest-cov` eşiği, `pre-commit`, `[tool.pytest.ini_options]` ekle; 23 uyarıyı temizle (asyncio scope, camelCase FastMCP alanları, yanlış işaretli 13 senkron test). | `pyproject.toml`; test çıktısı 23 uyarı | M |
| T20 | Test kapsamı | Build + temiz venv smoke testi (`trackproof --version`, import, `rules/`, `upload_card.html`, LICENSE); gerçek stdio `initialize`/`tools/list`/`health_check` testi + başlangıç süresi bütçesi; `sync-rules.py --check` drift testi; eval JSON şema + araç adı doğrulama testi. | Bugün hiçbiri yok; soğuk başlangıç 17 sn | M |
| T21 | Doküman tutarlılığı | README / CLAUDE.md / CONTRIBUTING / `sync-rules.py` çelişkilerini gider (platform listesi, kurulum komutları, test kapsamı, `gsc/gtm/merchant/views`); `sync-rules` metadata'yı korusun. | `CLAUDE.md:3,11,43`; `CONTRIBUTING.md:10,21`; `scripts/sync-rules.py:35` | S |

### Kod tabanı temizliği

| ID | Alan | Görev | Kanıt / Neden | Efor |
|---|---|---|---|---|
| T22 | Ölü kod | Hosted plugin hattını kaldır: `scripts/plugins/*`, ilgili testler, `trackproof.example` yer tutucuları, `.gitignore` bayat satırları. | `scripts/plugins/*`, `tests/test_plugin_*.py`, `.gitignore:35,44` | M |
| T23 | Hosted mod kalıntısı | `deployment_mode("server")`, tenant mantığı, ~51 kullanıcı metnindeki hosted/dashboard ifadesi için karar ver: embedding API olarak belgele veya kaldır. | `runtime.py:1-24`; `server.py` çok sayıda `server` dalı; `views/__init__.py` | M |
| T24 | Refactor | `server.py` (13.353 satır, 321 fonksiyon) araç gruplarına böl: `tools/<alan>.py` + ortak kayıt yardımcısı; `tools/list` isim/etiket snapshot testi önce/sonra aynı. | Mimari denetim P1-5 | L |
| T25 | Performans | Soğuk başlangıç 17 sn: import süresini profille, ağır modülleri lazy import et, hedef < 5 sn; CI'da başlangıç bütçesi testi. | QA denetimi: ilk yanıt soğuk 17,2 sn, `import trackproof.server` 5,5 sn | M |

### Ürün ve yayın hazırlığı

| ID | Alan | Görev | Kanıt / Neden | Efor |
|---|---|---|---|---|
| T26 | README vitrin | Mevcut `assets/approval-card.gif` ve `upload-card.gif`'i README'ye ekle; "kimin için" bölümü, resmi Google Ads MCP ile karşılaştırma tablosu, 60 saniyelik demo akışı ve kimlik bilgisi gerektirmeyen `trackproof demo` fixture modu ekle. | GIF'ler kullanılmıyor; soğuk okuyucu için görsel kanıt yok | S–M |
| T27 | Özellik | `run_tracking_audit`: tek çağrıda ağırlıklı izleme sağlık puanı, bulgular, kanıtlar, düzeltme adımları; Markdown/HTML/JSON dışa aktarma; CLI karşılığı `trackproof audit`. | Denetim 7+ araca dağılmış; ajanslar için paylaşılabilir rapor yok | M |
| T28 | Özellik | `consent_mode_check`: sitede `gtag('consent', ...)` varsayılanları, CMP yükleme sırası, `gcs`/`gcd` sinyalleri, basic vs advanced mode teşhisi. | Consent Mode v2 EEA/UK zorunlu; bugün yalnızca kural metni var | M |
| T29 | Özellik | `trackproof watch` (cron uyumlu): zamanlanmış denetim + webhook/Slack/e-posta uyarıları; click:session düşüşü, sıfır dönüşüm günü, GA4 akış durması eşikleri; haftalık rapor. | OSS sürümde zamanlayıcı yok; kural metni hosted `draft_report_settings`'e yönlendiriyor | M–L |
| T30 | Dağıtım | HTTP/Streamable transport + Docker imajı (uzak istemciler, ChatGPT connector, ekip kullanımı). | Şu an yalnız stdio; ChatGPT iddiası doğrulanmamış | M |
| T31 | Özellik | Platform genişletme: önce TikTok Ads read + pixel/events teşhisi, sonra Shopify/WooCommerce sipariş gerçeğiyle GA4/Ads mutabakatı, Amazon Ads. | 2026 ekosisteminde resmi TikTok/Amazon MCP var; izleme denetimi farklılaşma noktası | M–L |
| T32 | MCP Apps | Tek `get_campaign_performance` view'ını genişlet: `attribution_check`, `audit_event_coverage`, `check_key_event_imports` ve genel sağlık paneli. | `views/__init__.py:38-44` | M |
| T33 | Topluluk | Issue/PR şablonları, CODE_OF_CONDUCT, ROADMAP, CODEOWNERS, Dependabot, `CHANGELOG.md`, GitHub topics/açıklama; `docs/` klasörünü `.gitignore`'dan çıkar. | `.gitignore:21`; şablon yok | S |
| T34 | Dağıtım | PyPI sonrası: Official MCP Registry (`io.github.Batu1-1an/trackproof`), Glama, Smithery, PulseMCP, mcp.so kaydı; karşılaştırma sayfası ve dokümantasyon sitesi. | `server.json` ve `glama.json` hazır; kayıt yok | S |
| T35 | Lisans kapısı | CI'ya lisans kontrolü (`pip-licenses`) ve bağımlılık güvenlik taraması (`pip-audit`) ekle; `prefab-ui` pinini koru. | Tüm mevcut bağımlılıklar MIT/Apache/BSD/ISC/MPL/PSF | S |

---

## P2 — Sonraki sürümler

| ID | Görev | Neden / Not | Efor |
|---|---|---|---|
| T36 | Ajans profilleri: çoklu müşteri config dosyası, toplu görünüm, müşteri bazlı raporlama | MCC var, profil yok | M |
| T37 | `trackproof doctor`: config, scope, API seviyesi, kota ve bağlantı kontrolü; CI uyumlu çıktı | Kurulum sorunlarını hızla teşhis eder | S |
| T38 | Offline/CRM dönüşüm adaptörleri (HubSpot, Salesforce, Shopify) | Lead kalitesi mutabakatı; talep doğrulanmadı | M |
| T39 | Test süresi optimizasyonu: `pytest-xdist` veya yavaş dosya ayırma, süre raporu | 300 sn test, CI zaman aşımına yakın | S |
| T40 | Türkçe README / hızlı başlangıç ve ileride arayüz yerelleştirmesi | Yazar pazarı; talep doğrulanmadı | S |
| T41 | İçerik: "consent gap vs broken tracking" rehberi, GA4/GTM denetim tarifleri | Organik keşif ve güven | S |
| T42 | `templates/tracking/.gitkeep` gibi kullanılmayan dosyaları temizle; sdist'e test/scripts ekleme kararı | Depo hijyeni | S |

---

## Önerilen Uygulama Sırası

**Sprint 0 — Kırıkları kapat (1–2 gün)**
T01, T02, T03, T17, T18, T06 (workflow taslağı), T04 (hızlı taslak), `config.yaml.example` düzeltmesi.

**Sprint 1 — Güven ve MCP doğruluğu (1 hafta)**
T05, T07, T08, T09, T10, T11, T12, T13, T14, T19, T21, T22.

**Sprint 2 — Yayın ve ürün (2–3 hafta)**
T06 (yayın), T15, T16, T20, T23, T25, T26, T27, T28, T33, T34.

**Sprint 3 — Büyüme (sonrası)**
T24, T29, T30, T31, T32, T35, T36–T42.

---

## Hızlı Kazanımlar (aynı gün)

- T01 `--help` + bilinmeyen komut hatası
- T02 `license-files` ve wheel LICENSE kontrolü
- T17 `uv.lock` commit + CI `--locked`
- T04 PRIVACY GA4 yazma cümlesinin düzeltilmesi
- T26 iki GIF'i README'ye ekleme
- T33 `.gitignore` içindeki `docs/` satırını kaldırma

## Açık Kararlar (önce karar gerekenler)

1. **Hosted/server modu kalsın mı?** (T23) — Embedding API olarak belgelenecek mi, yoksa tenant/cloud kodu tamamen silinecek mi?
2. **`server.py` bölünmesi ne zaman?** (T24) — Yayından önce mi, sonra mı?
3. **Lisans politikası:** Fork kimliği README'de kısa atıfla mı kalacak, yoksa daha görünür bir "Credits" bölümü mü eklenecek?
4. **Hedef kitle:** Ajanslar mı, tek geliştirici/KOBİ mi? T27–T29 önceliği buna bağlı.
5. **ChatGPT/remote connector hedefi var mı?** Varsa T30 (HTTP + Docker) P1'e çıkar.

## Notlar

- Denetimler dosya değiştirmedi; bu dosya öneri listesidir.
- Web kaynakları: MCP Tools spec 2026-07-28, MCP Security Best Practices, FastMCP docs, Google API Services User Data Policy, uv docs / PEP 639, PyPI `trackproof` 404, MCP Registry authentication, Google Ads official MCP docs, Consent Mode v2 kaynakları.
- Doğrulanmamış varsayımlar: ChatGPT'nin local stdio MCP kabulü, Türkçe yerelleştirme talebi, watch/alerts özelliğine doğrudan talep.


---

## Uygulama Durumu (31 Aralık 2026)

### Tamamlandı
T01, T02, T03, T04, T05, T06 (workflow hazır; PyPI Trusted Publisher kurulumu ve `v0.1.0` etiketi kullanıcı hesabı gerektirir), T07, T08, T09, T10, T11, T13, T14, T15 (`draft_*` yeniden adlandırma + tutarlılık testi), T16, T17, T18, T19, T20, T21, T22, T23 (`server` deployment mode kaldırıldı; runtime config/tenant kancaları embedder API olarak kaldı), T25 (soğuk başlangıç ~4.9 sn; `audit --help`; CI başlangıç bütçesi), T26, T27, T28, T29, T30, T33, T35, T36, T37, T39 (pytest-xdist, `-n auto` ile CI'da paralel), T40, T41, T42.

### Kısmi tamamlanan
- **T12:** Hatalar `isError: true` dönüyor; `idempotentHint`/`openWorldHint` doğru set edildi. `run_tracking_audit`, `consent_mode_check`, `reconcile_orders`, GA4/GSC raporları ve Google Ads performans raporları için `outputSchema` eklendi; kalan yazma araçları için henüz yok.
- **T24:** `server.py` 13.6k → 1.7k satır. GA4, GSC, Ads okuma, Ads yazma, cross-reference, GTM, Reddit, LinkedIn, Meta, Microsoft, tracking, planning ve brand araçları `trackproof/tools/` modüllerine taşındı; araç listesi/etiket/şema çıktısı önce/sonra aynı. Sunucuda yalnızca FastMCP kurulumu, health_check, uploads, toolsets, run_tracking_audit ve kayıt yardımcıları kaldı.
- **T31:** TikTok Ads / Amazon API istemcileri eklenmedi; Shopify/WooCommerce CSV mutabakatı (`reconcile_orders`) eklendi.
- **T32:** MCP Apps views yalnızca `get_campaign_performance` ile sınırlı; yeni audit görünümleri eklenmedi.
- **T34:** `server.json` ve `glama.json` hazır; PyPI sonrası MCP Registry / Smithery / PulseMCP kaydı kullanıcı hesabı gerektirir (`docs/DISTRIBUTION.md`).
- **T38:** CRM (HubSpot/Salesforce) adaptörleri eklenmedi.

### Açık kararlar
- PyPI Trusted Publisher ve `v0.1.0` etiketi ne zaman yayınlanacak? (T06/T34)
- `server.py` kalan bölümleri ne zaman `tools/` altına taşınacak? (T24 devamı)
- Kalan yazma araçları için `outputSchema` eklenecek mi? (T12 devamı)
