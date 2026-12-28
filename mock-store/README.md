# Örnek Yerel Mağaza (Mock Store — CustomRestAdapter Uyumlu)

10 ürün kalemli, süslemesiz test e-ticaret sitesi (`server.py` + `index.html`) ve birebir aynı SKU'lara sahip hazır katalog CSV dosyası (`catalog_10_products.csv`).

## 1. Yerel Sunucuyu Başlatma
```powershell
python samples/mock-store/server.py
```
Tarayıcı: `http://127.0.0.1:8090`

## 2. Geçici HTTPS Tüneli ile Backend'e Bağlama
Backend SSRF koruması `localhost` ve özel IP adreslerini engellediği için test sırasında mağazayı Cloudflare Quick Tunnel ile dışarı açın:
```powershell
cloudflared tunnel --url http://127.0.0.1:8090
```
Üretilen `https://xxxx.trycloudflare.com` adresini Mağaza Paneli → **Ayarlar → E-Ticaret Bağlantısı** kısmında:
- **E-Ticaret Adaptörü:** `Harici E-Ticaret Sitesi (Custom REST)`
- **E-Ticaret API Base URL:** `https://xxxx.trycloudflare.com`
olarak kaydedin ve **Ürünler** sekmesinden `samples/mock-store/catalog_10_products.csv` dosyasını yükleyin.

## 3. Desteklenen `CustomRestAdapter` Uçları
- `GET /stock/{sku}` → `{"sku", "stock_qty", "stock"}`
- `GET /price/{sku}` → `{"sku", "price", "currency"}`
- `POST /orders` → Stoğu düşer, `{"id", "external_order_id", "status": "CONFIRMED"}` döner
- `GET /orders/{external_order_id}` → Sipariş durumunu döner
- `POST /orders/{external_order_id}/cancel` → Siparişi `CANCELLED` yapar ve stoğu geri yükler
