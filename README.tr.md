<p align="center"><img src="assets/logo.svg" width="96" height="96" alt="claude-context-kickstart"></p>

# claude-context-kickstart (kısa özet)

Claude Code için bir plugin. Ürün özetini, kısıtları ve sade bir `CLAUDE.md`'yi taslak olarak
hazırlar, yalnız dosyalardan çıkarılamayanı sorar, **yazılacak metnin aynısını** gösterir ve tek
onaydan sonra yazar. Anthropic ile bağlantılı değildir.

Tam dokümantasyon İngilizce: [README.md](README.md).

## Kurulum

```text
/plugin marketplace add berkguneey/claude-context-kickstart
/plugin install kickstart@context-kickstart
/kickstart:kickoff
```

Planlama ve kodlama için ek plugin:

```text
/plugin install kickstart-build@context-kickstart
```

## Skill'ler

- `kickstart`: `kickoff`, `spec`, `adr`, `claude-md`, `context-sync`.
- `kickstart-build`: `plan`, `implement`, `mvp`. Commit veya push yapmaz.

## Temel kurallar

- Tek mesaj: en fazla üç soru, dosyaların birebir metni, tek onay.
- Claude'un varsaydığı satırlar siz onaylayana kadar `(assumed)` işaretli kalır.
- Bilinmeyen `## Open Questions` altına yazılır, tahmin edilmez.
- Mevcut dosyanın üzerine yazılmaz.
- Web araştırması yalnız istenince yapılır.
- İki yerel hook gelir (`python3` gerekir, ağa çıkmaz): makbuz satırı ve secret guard.
  Guard bilinen formatları tanır; kasa değil, emniyet kemeri. `KICKSTART_SECRET_GUARD=off` kapatır.

## Doğrulama durumu

Validator, birim testleri ve `claude plugin validate --strict` geçiyor. 0.3.0 `kickoff` boş
klasörde ve küçük bir sentetik repoda headless canlı koşuldu; sonraki düzeltmeler yalnız boş
klasörde yeniden denendi. `spec`, `context-sync`, `claude-md record`, ek plugin skill'leri ve
gerçek bir mevcut kod tabanı **canlı model oturumunda denenmedi**. Eski sürümlerin koşuları: [docs/verification.md](docs/verification.md).

## Lisans

[MIT](LICENSE)
