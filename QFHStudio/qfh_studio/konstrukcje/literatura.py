"""Lokalny katalog literatury: odnośniki otwierane wyłącznie na żądanie.
Dane bibliograficzne nie są automatycznie wymiarami generatora.
"""
from qfh_studio.jezyk import T
from functools import lru_cache
from math import atan, degrees, pi
from html import escape
from pathlib import Path
import json
from . import wzorce

@lru_cache(maxsize=1)
def katalog():
    return json.loads(Path(__file__).with_name("zrodla_konstrukcji.json").read_text(encoding="utf-8"))

# Wymiary w osi drutu (DG5YGI); nie odtworzono kompletnej mechaniki.
F_DG5YGI = 2442.0
BOK_DG5YGI = 30.90
H_DG5YGI = 16.38

def porownanie_biquada(f, w):
    """Przeliczenie referencji, nigdy automatyczne zastąpienie wymiarów."""
    k = F_DG5YGI / f
    return tuple((nazwa, w[klucz], wartosc * k) for nazwa, klucz, wartosc in
                 ((T("Bok kwadratu"), "bok", BOK_DG5YGI), (T("Odstęp osi nad reflektorem"), "h", H_DG5YGI)) if klucz in w)

def _wiersz(nazwa, a, b):
    return f"<tr><td>{escape(nazwa)}</td><td>{a:.2f}</td><td>{b:.2f}</td><td>{a-b:+.2f}</td></tr>"


def _tabela(nazwa, wiersze):
    return (T("<h4>{0}</h4><table><tr><th>Wymiar</th><th>Nasz [mm]</th><th>Źródło po skali [mm]</th><th>Różnica [mm]</th></tr>").format(escape(nazwa))
            + "".join(_wiersz(*w) for w in wiersze) + "</table>")


def _porownanie_yagi(p, polozenia):
    if len(polozenia) != 5:
        return T("<p>Tabele liczbowe na razie dla Yagi pięcioelementowej; pozostałe liczby elementów — źródła poniżej.</p>")
    t = [T("<p>Porównanie po geometrycznej skali f_ref/f. Pozycja liczona od reflektora; długość wibratora obejmuje szczelinę. Warianty DK7ZB nie są dwiema niezależnymi publikacjami.</p>")]
    ref_wybrany = wzorce.dla_yagi(p)
    if ref_wybrany:
        t.append(T("<p><b>Punkt wyjścia:</b> ") + escape(ref_wybrany.nazwa) + ". " + escape(ref_wybrany.montaz) + "</p>")
        t.extend(f"<p>{escape(u)}</p>" for u in wzorce.uwagi_yagi(p, ref_wybrany))
    for ref in wzorce.YAGI.values():
        k = ref.f/p["f"]
        wiersze = []
        for (z,x,l), rx,rl in zip(polozenia,ref.polozenia,ref.dlugosci):
            wiersze.append((z+T(" — pozycja"),x,rx*k))
            wiersze.append((z+T(" — długość"),l,rl*k))
        t.append(_tabela(ref.nazwa,wiersze))
        t.append(T("<p><a href='{0}'>Tabela autora</a>; średnica w skali: {1:.2f} mm. Punkt odniesienia zysku: {2:.2f} dBi (dane autora, nie wynik naszego modelu).</p>").format(escape(ref.zrodlo, quote=True), ref.srednica*k, ref.zysk_dbi))
    t.append(T("<p>Inna konstrukcja: <a href='https://towelbyte.net/posts/diy-5-element-70cm-yagi/'>Towelbyte</a>, 434 MHz, elementy 10 mm, połączone galwanicznie z boomem 25 × 25 mm, dopasowanie gamma. Nie kopiujemy długości do modelu izolowanego dipola.</p>"))
    return "".join(t)


def _porownanie_osemki(klucz, f, w, p, blacha):
    if klucz == "double":
        k=2400/f
        rows=[(T("Bok"),w["bok"],30.5*k),(T("Odstęp"),w["h"],15*k)]
        if blacha:
            rows += [(T("Reflektor Y"),blacha[0],220*k),(T("Reflektor Z"),blacha[1],110*k)]
        return T("<p>Podwójna ósemka Martybugs 2,4 GHz: 1–2 mm między krzyżującymi się drutami; inne prowadzenie zasilania wymaga pomiaru.</p>")+_tabela(T("Martybugs — podwójna ósemka"),rows)
    t = [T("<p>Trzy źródła wymiarów Biquada. Liczby ze źródeł skalowane geometrycznie, nie walidacja RF. Przy 5,8 GHz porównanie z DG8GB obejmuje kalkulator przed strojeniem.</p>"),
         T("<p>Odchyłka 0,1 mm to {0:.2f}% boku. To miara dokładności wykonawczej, nie przewidywany błąd częstotliwości. Mierz drut w osi i nie zostawiaj długich gołych wyprowadzeń.</p>").format(100*0.1/w['bok'])]
    wybrany = wzorce.dla_biquada(p or {})
    if wybrany:
        t.append(T("<p><b>Punkt wyjścia:</b> {0}</p>").format(escape(wybrany.nazwa)))
        t.extend(f"<p>{escape(u)}</p>" for u in wzorce.uwagi_biquada(p,wybrany))
    for ref in wzorce.BIQUAD.values():
        ref_w=ref.wymiary(f)
        rows=[(T("Bok kwadratu"),w["bok"],ref_w["bok"]),(T("Odstęp osi nad reflektorem"),w["h"],ref_w["h"])]
        if blacha and ref.reflektor:
            rows += [(T("Reflektor Y"),blacha[0],ref.reflektor[0]*ref.f/f),(T("Reflektor Z"),blacha[1],ref.reflektor[1]*ref.f/f)]
        t.append(_tabela(ref.nazwa,rows))
        t.append(T("<p><a href='{0}'>Publikacja źródłowa</a>. {1}</p>").format(escape(ref.url,quote=True), escape(ref.uwaga)))
    return "".join(t)


def _porownanie_geometrii(klucz,f,w,p):
    t=[]
    wybrany=wzorce.dla_rodziny(klucz,p)
    if wybrany:
        t.append(T("<p><b>Punkt wyjścia:</b> ")+escape(wybrany.nazwa)+"</p>")
        t.extend(f"<p>{escape(u)}</p>" for u in wzorce.uwagi_geometrii(p,wybrany))
    elif p.get("wzorzec_"+klucz,"wzory")!="wzory":
        t.append(T("<p>Wzorzec nie pasuje do aktualnego wariantu; użyto dotychczasowych wzorów.</p>"))
    if klucz=="dipol" and p.get("kat",180)!=180:
        t.append(T("<p>Źródła RSGB dotyczą dipola prostego; długość w modelu V liczona po osiach ramion, nie jako rozpiętość. Różne kąty dają inne dopasowanie.</p>"))
    if klucz=="gp":
        t.append(T("<p>Przeciwwaga w naszym modelu to droga od osi: kołnierz + odgięty drut. Długości fizyczne rur lub drutów w źródłach nie muszą oznaczać tej samej wielkości.</p>"))
    if klucz=="qq":
        t.append(T("<p>HB9V: porównanie obwodów i rozstawów, nie dopasowania gamma. Usunięcie lub dodanie pętli zmienia sprzężenie; model czteropętlowy nie jest wzorcem RF dla dwóch pętli.</p><p>Bieńkowski i Lipiński, §5.6.2, s. 387–389, rys. 5.126: rozstaw i rezystancja promieniowania są powiązane. Nie wolno przenosić samego zysku bez rozstawu i zasilania.</p>"))
    for ref in wzorce.GEOMETRIE.values():
        if ref.rodzina!=klucz:
            continue
        dane=ref.wymiary(f)
        rows=[(wzorce.OPISY[k],w[k],v) for k,v in dane.items() if k in w and k not in wzorce.STOSUNKI]
        if klucz=="qq":
            for k,opis in (("k_R",T("Obwód reflektora")),("k_D",T("Obwód direktora"))):
                if k in w:
                    rows.append((opis,w["o_W"]*w[k],dane["o_W"]*dane[k]))
        if klucz=="delta":
            rows.append((T("Podstawa"),w["obwod"]*w["k_a"],dane["obwod"]*dane["k_a"]))
        t.append(_tabela(ref.nazwa,rows))
        t.append(T("<p><a href='{0}'>Publikacja źródłowa</a>. {1}").format(escape(ref.url,quote=True), escape(ref.uwaga))
                 + (T(" Liczba pętli źródła: {0}.").format(ref.liczba) if ref.liczba else "")
                 + (T(" Wyłącznie porównanie.") if not ref.wybieralny else "")+"</p>")
    return "".join(t)


def strona(klucz, f=None, w=None, *, p=None, polozenia=None, blacha=None):
    dane = katalog().get(klucz, ())
    if not dane:
        return ""
    t = [T("<h3>Konstrukcje porównawcze i literatura</h3>"),
         T("<p>T — teoria, K — konstrukcja, P — pomiar autora, W — inny wariant, I — dostęp ograniczony. "
         "Źródło nie oznacza zatwierdzenia naszej konstrukcji; powtórzenia tej samej pracy nie są niezależne. "
         "Dane dostępne offline, zdjęcia i oryginały pod odnośnikami.</p>")]
    if klucz == "yagi" and p and polozenia:
        t.append(T("<p>Bieńkowski i Lipiński, Amatorskie anteny KF i UKF, WKŁ 1978, §6.3.5, s. 467–469: przy przeniesieniu Yagi z 144 na 432 MHz trzeba ocenić na nowo średnice, sztywność, względną wysokość nad ziemią i nieproporcjonalne mocowania. §6.2.1.3, s. 434: liczba elementów nie gwarantuje wzrostu zysku przy niezmienionej długości anteny. Przykłady z rys. 6.43 wymagają innego zasilania; nie wprowadzono ich wymiarów jako wzorców prostego dipola.</p>"))
        t.append(_porownanie_yagi(p,polozenia))
    if klucz in ("moxon","dipol","gp","delta","qq") and f and w:
        t.append(_porownanie_geometrii(klucz,f,w,p or {}))
    if klucz in ("biquad","double") and f and w:
        t.append(_porownanie_osemki(klucz,f,w,p,blacha))
    if klucz in ("keen", "qfh_podwojna", "spirala", "helisa", "biquad_yagi"):
        t.append(T("<p><b>Uwaga:</b> nie wszystkie warianty mają trzy niezależne źródła zgodne z ich geometrią. "
                 "Wynik jest projektem do walidacji, nie potwierdzeniem parametrów pomiarem.</p>"))
    for d in dane:
        t.append(f"<p><a href='{escape(d['url'], quote=True)}'>{escape(T(d['autor']))}</a> — {escape(T(d['opis']))}</p>")
    return "".join(t)


def porownanie_helisy(f, srednica, skok, zwoje, drut, ramiona, stozek):
    """Przykłady walcowych helis osiowych. Nie przypisujemy im impedancji własnego modelu."""
    if ramiona != 1 or abs(stozek-1)>1e-6:
        return T("<p>Porównanie liczbowe helis tylko dla jednej helisy walcowej (nie wieloramiennej ani stożkowej).</p>")
    t=[T("<h3>Helisy mikrofalowe — porównanie wymiarów</h3>"),
       T("<p>Średnica w osi drutu. Skalowanie dotyczy tylko liczb wymiarowych; liczba zwojów bez zmian. Punkty zasilania i reflektory źródeł są inne niż w naszym modelu.</p><p>Bieńkowski i Lipiński, §5.5.3.8, s. 366–367: rozróżnienie modu osiowego i normalnego. Wzory osiowe nie opisują każdej anteny zwiniętej spiralnie.</p>")]
    for nazwa,fr,dl,dh,s,n,dr,url,uwaga in (
        ("Hecker 2425 MHz",2425,43,43,42,13,1,"https://wireless.org.au/~jhecker/helix/",
         T("Rura PVC o średnicy zewnętrznej 42 mm + drut 1 mm, reflektor Ø130 mm. Autor zmierzył skok 42 mm, poza użytym zakresem wzorów Krausa. Dopasowanie paskiem metalowym.")),
        ("Mictronics 5800 MHz",5800,18,18.5,11.8,8,1,"https://www.mictronics.de/posts/5.8GHz-Helix-Antenna/",
         T("Średnica wewnętrzna 17–17,5 mm + drut 1 mm; blacha 40 × 40 mm, płytka dopasowująca 6,5 × 3,2 mm i pierwsza ćwiartka zwoju na wysokości 2,5 mm. Tych detali model nie odwzorowuje."))):
        k=fr/f
        t.append(_tabela(nazwa,[(T("Średnica osiowa (dolna granica)"),srednica,dl*k),
                                (T("Średnica osiowa (górna granica)"),srednica,dh*k),
                                (T("Skok"),skok,s*k),(T("Średnica drutu"),drut,dr*k)]))
        t.append(T("<p>Ustawienia odpowiadające skali źródła: C/λ = {0:.3f}, kąt = {1:.2f}°. Liczba zwojów: nasza {2:g}, źródło {3}; <a href='{4}'>opis wykonania</a>. {5} Nie przenoś SWR ani zysku z oryginału.</p>").format(pi*(dl+dh)/2*fr/299792.458, degrees(atan(s/(pi*(dl+dh)/2))), zwoje, n, escape(url,quote=True), escape(uwaga)))
    return "".join(t)


def porownanie_lpda(p,w,dipole):
    """Przykład rzeczywiście szerokopasmowy; porównanie tylko po skali obu krańców."""
    f0,f1=400,800
    skala=f0/p["dol"]
    t=[T("<h3>LPDA — przykład 400–800 MHz, JEEMECS 2019</h3>"),
       T("<p><a href='https://jurnal.unmer.ac.id/index.php/jeemecs/article/download/3126/pdf/10037#page=3'>Tabela 1, s. 27</a>: 8 dipoli, τ=0,826; σ=0,150; pręty Ø5 mm, linia 58,21 Ω. "
       "Zmierzony SWR autora: 2,16 przy 400 MHz, 1,30 przy 600 MHz i 2,87 przy 800 MHz. Nie potwierdza SWR poniżej 2 w całym paśmie.</p>")]
    if abs(p["gora"]/p["dol"]-f1/f0)>.02:
        t.append(T("<p>Inny stosunek krańców pasma — nie porównujemy automatycznie wymiarów elementów; geometria aktywna będzie inna.</p>"))
    else:
        dlugosci=(375,310,256,211,174,144,119,98)
        odstepy=(112,93,77,64,52,43,36)
        nasze=list(reversed(dipole))
        rows=[(T("Dipol {0}").format(i+1),l,dlugosci[i]*skala) for i,(_,l) in enumerate(nasze[:8])]
        rows += [(T("Odstęp {0}–{1}").format(i+1, i+2),abs(b[0]-a[0]),odstepy[i]*skala)
                 for i,(a,b) in enumerate(zip(nasze[:7],nasze[1:8]))]
        t.append(_tabela(T("Porównanie po skali dolnej częstotliwości"),rows))
        t.append(T("<p>Liczba dipoli: nasza {0}, źródło 8. Średnica w skali: {1:.2f} mm. Wybrana: {2:.2f} mm. Impedancja linii: nasza {3:.2f} Ω. Źródło stosuje inne oszacowanie impedancji prętów; strojenie i pomiar nadal konieczne.</p>").format(int(w['N']), 5*skala, p['drut'], w['Z0']))
    t.append(T("<p>OE3MZC/DL9HCG: <a href='https://www.oevsv.at/export/oevsv/technik-folder/oe5_vm/bin/logperiodic2_70.pdf'>wariant 2 m/70 cm</a> pracuje na trzeciej harmonicznej. Nie jest odpowiednikiem szerokopasmowej LPDA Carrela i nie wprowadzamy jego wymiarów jako wzorca.</p>"))
    return "".join(t)
