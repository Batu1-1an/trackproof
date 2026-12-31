# TrackProof (Türkçe özet)

TrackProof, reklam dönüşüm takibini denetleyen ve yöneten kendi sunucunuzda çalışan bir MCP sunucusudur. Google Ads, Microsoft Advertising, Reddit Ads, LinkedIn Ads, Meta Ads, GA4, Search Console, Tag Manager, Merchant Center ve PageSpeed araçlarına AI istemcinizden (Claude, ChatGPT, Cursor, Claude Code) erişim sağlar.

**Odak noktası:** Tıklama → oturum → dönüşüm zinciri gerçekten tutuyor mu? `attribution_check` Ads ve GA4 dönüşümlerini karşılaştırır ve farkı GDPR consent boşluğu, atıf penceresi veya bozuk izleme olarak etiketler.

## Neler yapar?

- **Takip denetimi:** `run_tracking_audit` tek çağrıda 0-100 puan, bulgular ve sonraki adımları döner. `trackproof audit --html rapor.html` veya `trackproof demo --html demo.html` ile rapor alın.
- **Reklam yönetimi:** raporlar, arama terimleri, bütçe ve tahminler; kampanya, reklam, anahtar kelime ve uzantı taslakları (tümü önizleme + onay ile).
- **Consent Mode v2:** `consent_mode_check` bir URL, HTML parçası veya yerel kod klasöründe eksikleri bulur.
- **Sipariş mutabakatı:** `reconcile_orders` Shopify/WooCommerce sipariş CSV'si ile platform dönüşüm CSV'sini güne göre karşılaştırır.
- **Zamanlanmış denetim:** `trackproof watch` denetimi zamanlar ve puan düşünce Slack uyumlu webhook gönderir.
- **Çevrimdışı tanılama:** `trackproof doctor` API çağırmadan yapılandırma, token ve bağımlılıkları kontrol eder.
- **Çoklu platform:** Google Ads, Microsoft, Reddit, LinkedIn, Meta, GA4, GSC, GTM, Merchant Center ve PageSpeed.

## Hızlı başlangıç

```bash
git clone https://github.com/Batu1-1an/trackproof.git
cd trackproof
uv sync
uv run trackproof init
uv run trackproof
```

Kurulum sihirbazı kendi Google Cloud projenizle OAuth istemcisi oluşturur, GA4 mülklerini ve Ads hesaplarını bulur, güvenlik varsayılanlarını belirler ve MCP istemci ayarını yazdırır.

Kimlik bilgisi olmadan örnek rapor:

```bash
trackproof demo --html demo.html
```

Diğer platform girişleri: `trackproof microsoft-login` (`--device-code`), `trackproof linkedin-login`, `trackproof meta-login`.

## Güvenlik

- Her değişiklik önce önizleme (preview) olarak döner; `confirm_and_apply` ayrı çağrılır.
- `two_phase_apply` varsayılan olarak açıktır: gerçek uygulama için önce kuru çalıştırma gerekir.
- Yeni kampanya ve reklamlar `PAUSED` oluşturulur; günlük bütçe üst sınırı vardır.
- Tüm işlemler `~/.trackproof/audit.log` dosyasına yazılır.

## HTTP ve Docker

```bash
trackproof serve --transport http --host 127.0.0.1 --port 8000
# uç nokta: http://127.0.0.1:8000/mcp
```

HTTP modunda yerleşik kimlik doğrulama yoktur; dışarı açmadan önce kimlik doğrulayan bir ters proxy kullanın.

Ayrıntılı İngilizce dokümantasyon: [README.md](README.md). Rehberler: [docs/guides](docs/guides). Lisans: MIT ([LICENSE](LICENSE)).
