import streamlit as st

import dogrulayici as d

st.set_page_config(page_title="SAĞLAMA", page_icon="✅")
st.title("SAĞLAMA")
st.caption("Yapay zekânın veya öğrencinin verdiği cevabı sembolik hesaplamayla doğrular. "
           "Girdiler kaydedilmez.")

tur = st.selectbox("Soru türü", ["Türev", "İntegral", "Denklem", "Limit", "Özdeşlik"])

with st.form("form"):
    if tur == "Türev":
        f = st.text_input("f(x)", "x^2*sin(x)")
        iddia = st.text_input("Kontrol edilecek türev", "2x*cos(x)")
        cagri = lambda: d.turev_dogrula(f, iddia)
    elif tur == "İntegral":
        f = st.text_input("İntegrali alınan f(x)", "sin(x)*cos(x)")
        iddia = st.text_input("Kontrol edilecek sonuç F(x)", "-cos(2x)/4 + C")
        cagri = lambda: d.integral_dogrula(f, iddia)
    elif tur == "Denklem":
        f = st.text_input("Denklem", "x^2 - 5x + 6 = 0")
        iddia = st.text_input("Verilen reel kökler (virgülle; yoksa 'yok')", "2")
        cagri = lambda: d.denklem_dogrula(f, iddia)
    elif tur == "Limit":
        f = st.text_input("f(x)", "sin(x)/x")
        nokta = st.text_input("x şuna gidiyor (sonsuz için oo)", "0")
        iddia = st.text_input("Kontrol edilecek limit değeri", "1")
        cagri = lambda: d.limit_dogrula(f, nokta, iddia)
    else:
        f = st.text_input("Sol taraf", "ln(x^2)")
        iddia = st.text_input("Sağ taraf", "2ln(x)")
        cagri = lambda: d.ozdeslik_dogrula(f, iddia)
    gonder = st.form_submit_button("Doğrula", type="primary")

if gonder:
    try:
        sonuc = cagri()
    except d.GirdiHatasi as hata:
        st.warning(str(hata))
    except Exception:
        st.warning("Bu ifade işlenemedi. Lütfen yazımı kontrol edin veya elle doğrulayın.")
    else:
        kutu = {d.DOGRU: st.success, d.YANLIS: st.error, d.BELIRSIZ: st.info}[sonuc.karar]
        kutu(f"**{sonuc.karar}** — {sonuc.aciklama}")
        with st.expander("Nasıl karar verildi?", expanded=True):
            for adim in sonuc.adimlar:
                st.text(adim)

st.divider()
st.caption("Yazım: x^2, 2x, sin(x), ln(x), sqrt(x), abs(x), e^x, pi, oo. Ondalık için nokta kullanın. "
           "Bu araç yardımcıdır; BELİRSİZ sonuçlar insan tarafından kontrol edilmelidir.")
