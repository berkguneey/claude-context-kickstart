<p align="center"><img src="assets/logo.svg" width="96" height="96" alt="claude-context-kickstart"></p>

# claude-context-kickstart (kısa özet)

Claude Code için bir plugin. Size sorular sorar, cevaplarınızdan kalıcı proje
bağlamı üretir: ürün özeti, kısıtlar, mimari, karar kayıtları (ADR), feature
spec'leri, planlar ve sade bir `CLAUDE.md`. Kararları siz verirsiniz; Claude
dosyaları yalnızca özeti onayladıktan sonra yazar. Anthropic ile bağlantılı
değildir.

Kişisel bir proje: kodlama ajanlarına daha iyi bir başlangıç bağlamı vermenin yollarına
bakıyorum ve bir sürüme stabil demeden önce küçük kendi projelerimde deniyorum.

Tam dokümantasyon İngilizce: [README.md](README.md).

## Kurulum

Claude Code içinde, herhangi bir proje klasöründe:

```text
/plugin marketplace add berkguneey/claude-context-kickstart
/plugin install kickstart@context-kickstart
/kickstart:kickoff
```

`kickoff` klasörde kod var mı diye bakar. Boşsa sıfırdan (greenfield) röportaj
yapar; kod varsa (brownfield) repoyu okur, bulduklarını size gösterir ve
doğrulatır. Mevcut hiçbir dosyanın üzerine yazmaz.

## Temel kurallar

- Kararlar mesajın başında, en fazla üç soru; öneri ve tek satırlık gerekçeyle çoktan seçmeli.
  Sadece cevabı bir doküman bölümünü ya da ADR'yi değiştiren sorular sorulur.
- "Henüz bilmiyorum" her zaman geçerli. Cevap `## Open Questions` altına
  yazılır, tahmin edilmez.
- Dosya yazmadan önce özet gösterilir, açık onay alınır.
- ADR'ler düzenlenmez, yenisiyle "supersede" edilir.
- İki küçük hook gelir (`python3` gerekir, yerelde çalışır, ağa çıkmaz, hata olursa susar):
  yazılan her doküman için tek satırlık makbuz (`KICKSTART_RECEIPTS=off` kapatır) ve tanınan
  bir secret'ı git'in yok saymadığı dosyaya yazmayı, `.env` benzeri dosyaları okumayı ve
  secret commit'lemeyi engelleyen secret guard (`KICKSTART_SECRET_GUARD=off` kapatır). Guard
  yalnız bilinen formatları tanır; kasa değil, emniyet kemeri.
- `context-sync` kod ile dokümanlar arasındaki kaymayı bulur ve yama önerir.

## Skill'ler

`kickoff`, `discover`, `constraints`, `architecture`, `adr`, `spec`, `plan`,
`implement`, `claude-md`, `context-sync`, `mvp`. `spec` HTTP endpoint veya SQL
tablosu ekleyen özelliklerde yanına `docs/specs/NNN-slug.contract.md` (API + veri
modeli kontratı) üretebilir; `implement` ise onaylanan planı dilim dilim, kabul
kriteri testleriyle ve ADR/mimari sınırlarına uyarak uygular (commit/push yapmaz).

Stack pack'ler mimari arketiplere göre bölünmüş 5 dil/araç-bağımsız paket + ihtiyaç
anında yüklenen 7 paylaşımlı mühendislik rehberi (`data-modeling.md`,
`concurrency-and-resilience.md`, `performance-basics.md`, `code-and-design.md`,
`security-checklist.md`, `review-checklist.md`, `secrets-safety.md` — always-on
token maliyeti 0) ile gelir:
- `backend-rest-sql`: her dilde REST API + ilişkisel SQL (para/yüzde/zaman temsili, concurrency kilidi, idempotency, RFC 9457, append-only migration, gerçek DB testleri)
- `event-driven`: Kafka, RabbitMQ, SQS, NATS, Pulsar (outbox, idempotent consumer, şema evrimi, AsyncAPI, saga)
- `frontend-web`: React, Next.js, Vue, Angular, SvelteKit (rendering, tip güvenli API kontratı, auth/CSP, WCAG, CWV, E2E)
- `mobile-app`: Flutter, React Native/Expo, Swift/iOS, Kotlin/Android (offline/sync, eski sürüm uyumu, Keychain/Keystore, deep link, push, OTA & store release)
- `fullstack-mvp`: Supabase, Firebase, Neon, Convex + Vercel, Cloudflare, Netlify (RLS, serverless bağlantı havuzu, güncel free-tier limitleri, upgrade tetikleyicileri)

Bunların dışındaki projelerde (CLI, kütüphane, SDK, pipeline) dahili `base` yedeği devreye girer.

`mvp` startup ve free-tier fikirleri için: önce sağlayıcıların güncel free-tier koşullarını
araştırır (limitleri hafızadan yazmaz), sonra planlar, sonra güvenli bir build'e geçer.
Doğrudan çağrılır ya da free-tier servis adı geçen bir prompttan seçilir. `kickoff` MVP
sinyallerini (MVP, startup, prototip, "free tier" ya da Supabase, Vercel gibi bir sağlayıcı adı)
free-tier pack'ine yönlendirir ve sonunda bir seçenek sunar: spec ve plan, **hızlı MVP: şimdi kur**
ya da dur.

Görsel akış ve UML use case diyagramı: [README.md](README.md#how-it-works).

## İsteğe bağlı: kitap kaynaklı mühendislik kuralları

Aynı marketplace'te ikinci bir plugin var: `engineering-rules`
(`/plugin install engineering-rules@context-kickstart`). Üçüncü taraf, MIT
lisanslı [ciembor/agent-rules-books](https://github.com/ciembor/agent-rules-books)
içinden 8 skill: Clean Code, Refactoring, Clean Architecture, A Philosophy of
Software Design, DDD Distilled, Designing Data-Intensive Applications, Release It!
ve Working Effectively with Legacy Code. Kurallar kitap yazarlarının değil,
upstream bakımcısının damıtmasıdır. Hiçbir şey bu repoya kopyalanmadı; kaynak
tek bir commit'e pinli (`893a88a`). Etkisi ölçülmedi. Ayrı bir veritabanı şema
tasarımı skill'i yok.

## Araştırma ve dil

- Ne yapmak istediğini yazınca plugin, taslak çıkarmadan önce kendiliğinden alan
  araştırması yapar (pazar, mevcut ürünlerin kavram tanımları, para ve güvenlik
  tuzakları, uyulacak mevzuat başlıkları, tipik mimariler). Varsayılan olarak
  kapsamlıdır; neyi sayfadan tam okuduğunu, neyin yalnızca arama özetinden
  geldiğini ve neyi doğrulayamadığını söyler. Aramalara yalnızca jenerik terimler
  gider; "skip research" yazarsan durur.
- Kanıtlar onayından sonra `docs/research/` altına kaydedilir; `PRODUCT.md` ve
  `CONSTRAINTS.md` kısa kalır.
- Üretilen **tüm belgeler İngilizce**, sohbet ilk mesajının diliyle devam eder
  (ADR 0011).

## Doğrulama durumu

Manifest ve kurulum akışı Claude Code 2.1.332 ile doğrulandı. `scripts/validate`,
62 birim testi (hook/inventory/validator/bench), 12/12 temel trigger eval ve iki
gerçek uçtan uca headless koşu geçti:

- **`backend-rest-sql` (Python / FastAPI / PostgreSQL kampanya servisi, 10 tur, 0 slash komutu):** `kickoff` → 5 ADR → 44 satır `CLAUDE.md` → 18 `AC-n` spec + 117 satır HTTP/SQL `.contract.md` → 6 dilimli `plan` → `implement` Dilim 1. Python `round()` banker's rounding tuzağını yakalayıp saf tamsayı HALF_UP + test-first (✗ 8/8 fail → ✓ 8/8 pass, `ruff` temiz) koştu; Docker kapalıyken doğrulanmayan DB/endpoint görevlerini `[x]` yapmayı reddetti.
- **`frontend-web` (React + TypeScript + Vite pazarlama paneli, 6 tur / 5 cevap, `v0.2.2`):** `scorecard.py` **0 FAIL** (6/6 satır-1 tag, 16/16 açık soru sayacı, %100 hook makbuzu, 47 satır `CLAUDE.md`). Canlı GitHub kontrolüyle `openapi-typescript`'in bakım modunda olduğunu görüp Orval önerdi, OWASP CSRF uyarısı verdi.

Henüz canlı doğrulanmayanlar: interaktif oturumda makbuz görünümü, brownfield uçtan uca akış, `mvp` build modu, `event-driven` / `mobile-app` / `fullstack-mvp` canlı koşuları ve canlı Docker PostgreSQL integration testi. Ayrıntı: [README.md](README.md#verification-status).

## Lisans

[MIT](LICENSE)
