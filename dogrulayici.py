import ast
import random
import re
from dataclasses import dataclass, field

import sympy as sp

DOGRU, YANLIS, BELIRSIZ = "DOĞRU", "YANLIŞ", "BELİRSİZ"

x = sp.Symbol("x", real=True)
C = sp.Symbol("C", real=True)

FONKSIYONLAR = {
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan, "cot": sp.cot,
    "sec": sp.sec, "csc": sp.csc,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
    "arcsin": sp.asin, "arccos": sp.acos, "arctan": sp.atan,
    "sinh": sp.sinh, "cosh": sp.cosh, "tanh": sp.tanh,
    "exp": sp.exp, "log": sp.log, "ln": sp.log,
    "sqrt": sp.sqrt, "abs": sp.Abs,
}
SABITLER = {"x": x, "C": C, "pi": sp.pi, "e": sp.E, "oo": sp.oo}


class GirdiHatasi(ValueError):
    pass


@dataclass
class Sonuc:
    karar: str
    aciklama: str
    adimlar: list = field(default_factory=list)


def ayristir(metin: str) -> sp.Expr:
    s = metin.strip().replace("^", "**").replace("−", "-")
    if not s:
        raise GirdiHatasi("Boş ifade girildi.")
    if len(s) > 200:
        raise GirdiHatasi("İfade çok uzun (en fazla 200 karakter).")
    s = re.sub(r"(?<![A-Za-z_])(\d)\s*(?=[A-Za-z(])", r"\1*", s)
    s = re.sub(r"(?<![A-Za-z_])([xC])\s*(?=\()", r"\1*", s)
    s = re.sub(r"\)\s*(?=[A-Za-z0-9(])", ")*", s)
    try:
        agac = ast.parse(s, mode="eval")
    except SyntaxError:
        raise GirdiHatasi(f"İfade okunamadı: '{metin}'")
    ifade = _kur(agac.body)
    if ifade.has(sp.zoo, sp.nan):
        raise GirdiHatasi(f"İfade tanımsız (ör. sıfıra bölme): '{metin}'")
    return ifade


def _kur(d):
    if isinstance(d, ast.Constant) and type(d.value) in (int, float):
        if abs(d.value) > 10**9:
            raise GirdiHatasi("Sayı çok büyük.")
        return sp.Integer(d.value) if type(d.value) is int else sp.Rational(str(d.value))
    if isinstance(d, ast.Name):
        if d.id in SABITLER:
            return SABITLER[d.id]
        raise GirdiHatasi(f"Tanınmayan sembol: '{d.id}' (değişken olarak x kullanın).")
    if isinstance(d, ast.UnaryOp) and isinstance(d.op, (ast.UAdd, ast.USub)):
        v = _kur(d.operand)
        return -v if isinstance(d.op, ast.USub) else v
    if isinstance(d, ast.BinOp):
        a, b = _kur(d.left), _kur(d.right)
        if isinstance(d.op, ast.Add):
            return a + b
        if isinstance(d.op, ast.Sub):
            return a - b
        if isinstance(d.op, ast.Mult):
            return a * b
        if isinstance(d.op, ast.Div):
            return a / b
        if isinstance(d.op, ast.Pow):
            if b.is_number and (abs(b) > 100) == True:
                raise GirdiHatasi("Üs çok büyük (en fazla 100).")
            if a.is_Rational and b.is_Integer and max(abs(a.p), a.q).bit_length() * abs(int(b)) > 5000:
                raise GirdiHatasi("Kuvvet sonucu çok büyük.")
            return a**b
    if (isinstance(d, ast.Call) and isinstance(d.func, ast.Name)
            and d.func.id in FONKSIYONLAR and len(d.args) == 1 and not d.keywords):
        return FONKSIYONLAR[d.func.id](_kur(d.args[0]))
    raise GirdiHatasi("İzin verilmeyen bir yapı var. Örnek yazım: 2x*sin(x^2)")


def _sembolik_sifir_mi(fark) -> bool:
    stratejiler = [
        sp.expand, sp.cancel, sp.trigsimp, sp.simplify,
        lambda f: sp.simplify(f.rewrite(sp.exp)),
    ]
    if not _buyuk_katli_aci(fark):
        stratejiler.insert(4, lambda f: sp.simplify(sp.expand_trig(f)))
    for strateji in stratejiler:
        try:
            if strateji(fark) == 0:
                return True
        except Exception:
            continue
    return _isaret_ayrimi(fark)


def _buyuk_katli_aci(ifade, sinir=20) -> bool:
    trig = (sp.sin, sp.cos, sp.tan, sp.cot, sp.sec, sp.csc, sp.sinh, sp.cosh, sp.tanh)
    return any(abs(n) > sinir for f in ifade.atoms(*trig) for n in f.args[0].atoms(sp.Rational))


def _isaret_ayrimi(fark) -> bool:
    p = sp.Symbol("p", positive=True)
    try:
        return all(sp.simplify(fark.subs(x, yon)) == 0 for yon in (p, -p))
    except Exception:
        return False


def _noktalar(adet=40, tohum=2026):
    r = random.Random(tohum)
    sabit = [sp.Rational(n, 7) for n in (-23, -9, -3, 2, 5, 11, 31)]
    return sabit + [sp.Rational(r.randint(-5000, 5000), 997) for _ in range(adet)]


def _deger(ifade, nokta):
    try:
        v = ifade.subs({x: nokta, C: sp.Rational(13, 7)}).evalf(30, maxn=200)
        if v.is_number and v.is_finite:
            return v
    except Exception:
        pass
    return None


def sayisal_karsilastir(beklenen, iddia):
    sayac = 0
    for p in _noktalar():
        a = _deger(beklenen, p)
        if a is None or a.is_real is not True:
            continue
        b = _deger(iddia, p)
        if b is None:
            return (p, a, "tanımsız"), sayac
        sayac += 1
        if abs(a - b) > sp.Float("1e-9") * max(1, abs(a)):
            return (p, a, b), sayac
    return None, sayac


def esdeger_mi(beklenen, iddia) -> Sonuc:
    fark = beklenen - iddia
    kanit = _sembolik_sifir_mi(fark)
    karsi, n = sayisal_karsilastir(beklenen, iddia)
    iz = [
        f"Sembolik aşama: fark {'0 olarak sadeleşti' if kanit else '0 olarak sadeleştirilemedi'}.",
        f"Sayısal aşama: {n} noktada karşılaştırma yapıldı.",
    ]
    if karsi:
        p, a, b = karsi
        ornek = f"x = {sp.N(p, 5)} için beklenen {sp.N(a, 6)}, verilen {b if isinstance(b, str) else sp.N(b, 6)}"
        iz.append("Karşı örnek: " + ornek)
        if kanit:
            return Sonuc(BELIRSIZ, "Sembolik ve sayısal sonuç çelişiyor; elle kontrol edin.", iz)
        return Sonuc(YANLIS, "Karşı örnek bulundu: " + ornek, iz)
    if kanit and n >= 5:
        return Sonuc(DOGRU, "İfadeler sembolik olarak eşdeğer.", iz)
    if n >= 5:
        return Sonuc(BELIRSIZ, "Sayısal olarak uyuşuyor ama sembolik kanıt yok; elle kontrol edin.", iz)
    return Sonuc(BELIRSIZ, "Yeterli sayıda noktada denenemedi; elle kontrol edin.", iz)


def _sabit_yasak(*ifadeler):
    if any(i.has(C) for i in ifadeler):
        raise GirdiHatasi("C sabiti yalnızca integral cevabında kullanılabilir.")


def turev_dogrula(f: str, iddia: str) -> Sonuc:
    ifade, cevap = ayristir(f), ayristir(iddia)
    _sabit_yasak(ifade, cevap)
    beklenen = sp.diff(ifade, x)
    s = esdeger_mi(beklenen, cevap)
    s.adimlar.insert(0, f"Hesaplanan türev: {beklenen}")
    return s


def integral_dogrula(f: str, iddia: str) -> Sonuc:
    ifade, F = ayristir(f), ayristir(iddia)
    turev = sp.diff(F, x)
    s = esdeger_mi(ifade, turev)
    s.adimlar.insert(0, f"Verilen sonucun türevi: {turev}")
    return s


def denklem_dogrula(denklem: str, kokler: str) -> Sonuc:
    parcalar = denklem.split("=")
    if len(parcalar) > 2:
        raise GirdiHatasi("Denklemde yalnızca bir '=' olmalı.")
    f = ayristir(parcalar[0]) - (ayristir(parcalar[1]) if len(parcalar) == 2 else 0)
    verilen = [] if kokler.strip().lower() in ("", "yok") else [ayristir(k) for k in kokler.split(",")]
    try:
        kume = sp.solveset(f, x, domain=sp.S.Reals)
    except Exception:
        kume = None
    sonlu = isinstance(kume, sp.FiniteSet) or kume == sp.S.EmptySet
    parcalari = kume.args if isinstance(kume, sp.Union) else (kume,)
    sonsuz = any(isinstance(p, sp.ImageSet) and p.base_sets == (sp.S.Integers,) for p in parcalari)
    iz = []
    for k in verilen:
        if not k.is_number:
            raise GirdiHatasi("Kökler sayı olmalı.")
        deger = f.subs(x, k)
        sayisal = deger.evalf(30, maxn=200)
        saglar = k.is_real and (sp.simplify(deger) == 0 or (sayisal.is_number and abs(sayisal) < 1e-20))
        iz.append(f"x = {k}: {'denklemi sağlıyor' if saglar else 'tam olarak sağlamıyor'}")
        if not saglar:
            yakin = k.is_real and sayisal.is_number and abs(sayisal) < 1e-3
            if yakin and not sonlu and not sonsuz:
                return Sonuc(BELIRSIZ, f"x = {k} yaklaşık bir kök gibi görünüyor; elle kontrol edin.", iz)
            return Sonuc(YANLIS, f"x = {k} bir reel kök değil.", iz)
    if sonsuz:
        iz.append(f"Çözüm kümesi sonsuz: {kume}")
        return Sonuc(YANLIS, "Denklemin sonsuz çok reel kökü var; sonlu liste eksik kalır.", iz)
    if sonlu:
        iz.append(f"Çözüm kümesi: {kume}")
        eksik = [c for c in kume if not any(abs((c - k).evalf(30)) < 1e-12 for k in verilen)]
        if eksik:
            return Sonuc(YANLIS, "Eksik kök var: " + ", ".join(map(str, eksik)), iz)
        return Sonuc(DOGRU, "Verilen kökler doğru ve eksik reel kök yok.", iz)
    iz.append("Çözüm kümesi sonlu olarak bulunamadı.")
    return Sonuc(BELIRSIZ, "Verilen kökler sağlanıyor ama tüm köklerin bunlar olduğu kanıtlanamadı.", iz)


def limit_dogrula(f: str, nokta: str, iddia: str) -> Sonuc:
    ifade, a, L = ayristir(f), ayristir(nokta), ayristir(iddia)
    try:
        if a in (sp.oo, -sp.oo):
            degerler = [sp.limit(ifade, x, a)]
        else:
            degerler = [sp.limit(ifade, x, a, "-"), sp.limit(ifade, x, a, "+")]
    except Exception:
        return Sonuc(BELIRSIZ, "Limit sembolik olarak hesaplanamadı; elle kontrol edin.")
    iz = [f"Hesaplanan limit(ler): {', '.join(map(str, degerler))}"]
    if any(d.has(sp.Limit, sp.AccumBounds, sp.nan, sp.zoo) for d in degerler):
        return Sonuc(BELIRSIZ, "Limit için kesin bir değer bulunamadı; elle kontrol edin.", iz)
    if len(degerler) == 2 and sp.simplify(degerler[0] - degerler[1]) != 0 and degerler[0] != degerler[1]:
        return Sonuc(YANLIS, "Sağ ve sol limit farklı olduğu için limit yok.", iz)
    d = degerler[0]
    if d == L or sp.simplify(d - L) == 0:
        return Sonuc(DOGRU, "Limit değeri uyuşuyor.", iz)
    return Sonuc(YANLIS, f"Doğru limit {d}, verilen {L}.", iz)


def ozdeslik_dogrula(sol: str, sag: str) -> Sonuc:
    a, b = ayristir(sol), ayristir(sag)
    _sabit_yasak(a, b)
    return esdeger_mi(a, b)
