# SAĞLAMA

Matematik cevaplarını (yapay zekâ ya da öğrenci) sembolik hesaplamayla doğrulayan küçük araç.
Sembolik Hesaplama dersi projesi.

## Kurulum ve çalıştırma

Python 3.10 veya üzeri gerekir.

```
pip install -r requirements.txt
streamlit run app.py
```

Tarayıcıda açılmazsa terminalde yazan adresi (genelde http://localhost:8501) açın.

## Test

```
python test_dogrulayici.py
```

49 senaryoda güncel sonuç: 46 doğru karar, 3 BELİRSİZ, 0 yanlış kabul, 0 yanlış ret.
Senaryolar elle hazırlanmıştır ve sistem geliştirilirken de kullanılmıştır (bağımsız test değildir).

## Dosyalar

| Dosya | İçerik |
|---|---|
| `dogrulayici.py` | Güvenli ayrıştırıcı ve doğrulama algoritması |
| `app.py` | Streamlit arayüzü |
| `test_dogrulayici.py` | Senaryolar ve ölçüm |

## Sınırlar

- Tek değişken (x), reel sayılar.
- Belirli integral, türevli denklemler ve matrisler kapsam dışı.
- İntegralde tanım kümesi farkı (ln x ile ln |x|) ayırt edilmez.
- Limit kontrolü SymPy'nin `limit` sonucuna dayanır; sayısal çapraz kontrolü yoktur.
- Genel bir hesaplama süresi sınırı yoktur. Büyük katlı açılarda (ör. sin(1000x)) donmaya yol açan açılım adımı atlanır.
