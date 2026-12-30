# TrackProof (Türkçe özet)

TrackProof, reklam dönüşüm takibini denetleyen ve yöneten kendi sunucunuzda çalışan bir MCP sunucusudur. Google Ads, Microsoft Advertising, Reddit Ads, LinkedIn Ads, Meta Ads, GA4, Search Console, Tag Manager, Merchant Center ve PageSpeed araçlarına AI istemcinizden (Claude, ChatGPT, Cursor, Claude Code) erişim sağlar.

**Odak noktası:** Tıklama → oturum → dönüşüm zinciri gerçekten tutuyor mu? `attribution_check` Ads ve GA4 dönüşümlerini karşılaştırır ve farkı GDPR consent boşluğu, atıf penceresi veya bozuk izleme olarak etiketler.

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

## Güvenlik

- Her değişiklik önce önizleme (preview) olarak döner; `confirm_and_apply` ayrı çağrılır.
- `two_phase_apply` varsayılan olarak açıktır: gerçek uygulama için önce kuru çalıştırma gerekir.
- Yeni kampanya ve reklamlar `PAUSED` oluşturulur; günlük bütçe üst sınırı vardır.
- Tüm işlemler `~/.trackproof/audit.log` dosyasına yazılır.

Ayrıntılı İngilizce dokümantasyon: [README.md](README.md). Lisans: MIT ([LICENSE](LICENSE)).
