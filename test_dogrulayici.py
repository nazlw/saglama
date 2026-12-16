import time

import sympy as sp

import dogrulayici as d

D, Y = d.DOGRU, d.YANLIS

SENARYOLAR = [
    ("turev", ("x^2*sin(x)", "2x*sin(x) + x^2*cos(x)"), D),
    ("turev", ("x^2*sin(x)", "x*(2sin(x) + x*cos(x))"), D),
    ("turev", ("x^2*sin(x)", "2x*cos(x)"), Y),
    ("turev", ("sin(x^2)", "cos(x^2)"), Y),
    ("turev", ("sin(x^2)", "2x*cos(x^2)"), D),
    ("turev", ("tan(x)", "1 + tan(x)^2"), D),
    ("turev", ("tan(x)", "1/cos(x)^2"), D),
    ("turev", ("ln(x^2+1)", "2x/(x^2+1)"), D),
    ("turev", ("ln(x^2+1)", "1/(x^2+1)"), Y),
    ("turev", ("sqrt(x^2)", "1"), Y),
    ("turev", ("e^(3x)", "3e^(3x)"), D),
    ("turev", ("x^x", "x*x^(x-1)"), Y),
    ("integral", ("2x", "x^2 + C"), D),
    ("integral", ("2x", "x^2 + 7"), D),
    ("integral", ("cos(x)", "-sin(x)"), Y),
    ("integral", ("sin(x)*cos(x)", "sin(x)^2/2"), D),
    ("integral", ("sin(x)*cos(x)", "-cos(x)^2/2"), D),
    ("integral", ("sin(x)*cos(x)", "-cos(2x)/4"), D),
    ("integral", ("1/x", "ln(abs(x))"), D),
    ("integral", ("x*e^x", "x*e^x - e^x"), D),
    ("integral", ("x*e^x", "x*e^x + e^x"), Y),
    ("integral", ("1/(1+x^2)", "atan(x)"), D),
    ("integral", ("1/(1+x^2)", "ln(1+x^2)"), Y),
    ("integral", ("x^2", "x^3"), Y),
    ("denklem", ("x^2 - 5x + 6 = 0", "2, 3"), D),
    ("denklem", ("x^2 - 5x + 6 = 0", "2"), Y),
    ("denklem", ("x^2 - 5x + 6 = 0", "2, 3, 4"), Y),
    ("denklem", ("x^2 = 2", "sqrt(2), -sqrt(2)"), D),
    ("denklem", ("x^2 = 2", "1.414, -1.414"), Y),
    ("denklem", ("x^2 + 1 = 0", "yok"), D),
    ("denklem", ("x^3 = x", "0, 1"), Y),
    ("denklem", ("sin(x) = 0", "0, pi"), Y),
    ("limit", ("sin(x)/x", "0", "1"), D),
    ("limit", ("sin(x)/x", "0", "0"), Y),
    ("limit", ("(x^2-1)/(x-1)", "1", "2"), D),
    ("limit", ("(1+1/x)^x", "oo", "e"), D),
    ("limit", ("abs(x)/x", "0", "1"), Y),
    ("limit", ("(1-cos(x))/x^2", "0", "1/2"), D),
    ("ozdeslik", ("(x+1)^2", "x^2+2x+1"), D),
    ("ozdeslik", ("(x+1)^2", "x^2+1"), Y),
    ("ozdeslik", ("sin(x)^2+cos(x)^2", "1"), D),
    ("ozdeslik", ("sqrt(x^2)", "x"), Y),
    ("ozdeslik", ("ln(x^2)", "2ln(x)"), Y),
    ("ozdeslik", ("(x^2-4)/(x-2)", "x+2"), D),
    ("ozdeslik", ("atan(x)", "asin(x/sqrt(1+x^2))"), D),
    ("integral", ("1/sqrt(x^2+1)", "ln(x+sqrt(x^2+1))"), D),
    ("ozdeslik", ("sqrt(x^2+2x+1)", "abs(x+1)"), D),
    ("ozdeslik", ("sqrt(x^2+2x+1)", "x+1"), Y),
    ("turev", ("x^2", "2x + 1/10^9/10^9"), Y),
]

FONKSIYON = {
    "turev": d.turev_dogrula,
    "integral": d.integral_dogrula,
    "denklem": d.denklem_dogrula,
    "limit": d.limit_dogrula,
    "ozdeslik": d.ozdeslik_dogrula,
}


def metin_esleme(tur, girdi):
    temizle = lambda s: str(s).replace(" ", "").replace("**", "^").replace("*", "")
    x = d.x
    if tur == "turev":
        ref, cevap = sp.diff(d.ayristir(girdi[0]), x), girdi[1]
    elif tur == "integral":
        ref, cevap = sp.integrate(d.ayristir(girdi[0]), x), girdi[1]
    elif tur == "denklem":
        sol, _, sag = girdi[0].partition("=")
        kume = sp.solveset(d.ayristir(sol) - d.ayristir(sag), x, sp.S.Reals)
        ref = ", ".join(map(str, kume)) if isinstance(kume, sp.FiniteSet) else kume
        cevap = girdi[1]
    elif tur == "limit":
        ref, cevap = sp.limit(d.ayristir(girdi[0]), x, d.ayristir(girdi[1])), girdi[2]
    else:
        ref, cevap = d.ayristir(girdi[0]), girdi[1]
    return D if temizle(ref) == temizle(cevap) else Y


def calistir(yazdir=True):
    dogru_karar = yanlis_kabul = yanlis_red = belirsiz = temel = 0
    basla = time.time()
    for tur, girdi, gercek in SENARYOLAR:
        karar = FONKSIYON[tur](*girdi).karar
        temel += metin_esleme(tur, girdi) == gercek
        dogru_karar += karar == gercek
        belirsiz += karar == d.BELIRSIZ
        yanlis_kabul += karar == D and gercek == Y
        yanlis_red += karar == Y and gercek == D
        if yazdir and karar != gercek:
            print(f"  FARK  {tur:9} {girdi} gerçek={gercek} sistem={karar}")
    n = len(SENARYOLAR)
    ozet = {
        "senaryo": n,
        "dogru_karar": dogru_karar,
        "belirsiz": belirsiz,
        "yanlis_kabul": yanlis_kabul,
        "yanlis_red": yanlis_red,
        "temel_yontem_dogru": temel,
        "sure_sn": round(time.time() - basla, 1),
    }
    if yazdir:
        print(f"Senaryo sayısı           : {n}")
        print(f"SAĞLAMA doğru karar      : {dogru_karar}/{n}  (%{100*dogru_karar/n:.1f})")
        print(f"Metin eşleştirme (temel) : {temel}/{n}  (%{100*temel/n:.1f})")
        print(f"Belirsiz (insana devir)  : {belirsiz}")
        print(f"Yanlış kabul             : {yanlis_kabul}")
        print(f"Yanlış ret               : {yanlis_red}")
        print(f"Toplam süre              : {ozet['sure_sn']} sn")
    return ozet


if __name__ == "__main__":
    calistir()
