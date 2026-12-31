"""Konserwatywna diagnostyka geometrii, nie symulacja rezonansu osprzętu."""
from qfh_studio.jezyk import T
from .podstawy import fala
from . import wzorce, nosnik
from .wykaz import w_jezyku

MARGINES = 0.20  # zakres przesiewowy względem połowy fali, nie tolerancja wykonawcza

def blisko_pol_fali(dlugosc, dol, gora):
    return (1-MARGINES)*fala(gora)/2 <= dlugosc <= (1+MARGINES)*fala(dol)/2

def uwagi_rf(q):
    """Ostrzegamy także bez wiedzy o orientacji, by nie przeoczyć części równoległych."""
    uwagi = []
    klucz = q.rodzina.KLUCZ
    if klucz == "yagi" and (ref := wzorce.dla_yagi(q.p)):
        uwagi += wzorce.uwagi_yagi(q.p, ref)
        if nosnik.material(q.rodzina,q.p)==nosnik.METAL:
            uwagi.append(T("UWAGA RF: metalowy boom nie odpowiada wariantowi izolacyjnemu DG7YBN ani założeniom podobieństwa; ponownie przelicz i zmierz."))
    if klucz == "biquad" and (ref := wzorce.dla_biquada(q.p)):
        uwagi += wzorce.uwagi_biquada(q.p,ref)
    if klucz in ("biquad","double","biquad_yagi"):
        uwagi.append(T("Zasilanie mikrofalowe: zachowaj ekran kabla aż do P1/P2 i ciągłość ekranu z reflektorem; nie prowadź długich gołych przewodów między blachą a ósemką. Model nie obejmuje tego przejścia."))
    if q.rodzina.KLUCZ == "moxon" and not 1e-5 <= q.p["drut"] / fala(q.p["f"]) <= 1e-2:
        uwagi.append(T("UWAGA RF: średnica poza zakresem równań MoxGen; wymiary wyjściowe są ekstrapolacją."))
    metalowe = [c for c in q.czesci if c.material in ("stal", "metal") or c.rodzaj == "zlacze"]
    maszty = [c for c in q.czesci if c.nazwa in ("Maszt (poglądowo)", "Rura masztu")]
    if maszty:
        if any(c.material == "metal" for c in maszty):
            uwagi.append(T("UWAGA RF: metalowy maszt poza symulacją. Jego długość rzeczywista, położenie, sprzężenie z anteną i kablem mogą zmieniać dopasowanie i charakterystykę; zmierz po złożeniu."))
        else:
            uwagi.append(T("Maszt GFRP: dielektryk poza modelem RF. Sprawdź mechanicznie średnicę, grubość ścianki i obciążenie wiatrem; nie stosuj włókna węglowego."))
    if any(c.rodzaj in ("zlacze", "kabel") for c in q.czesci):
        uwagi.append(T("UWAGA RF: rzeczywisty korpus złącza i ekran kabla mogą się sprzęgać z anteną; model zasilania nie odwzorowuje całej ich geometrii."))
    if any(c.rodzaj == "sruba" for c in metalowe):
        uwagi.append(T("UWAGA RF: stalowe śruby, nakrętki i podkładki poza symulacją. Zbadaj ich wpływ z kablem i masztem; nie zakładaj, że za reflektorem są obojętne."))
    if any(c.rodzaj == "sruba" and c.material == "pa" for c in q.czesci):
        uwagi.append(T("Poliamidowe śruby, nakrętki i podkładki: sprawdź nośność, pełzanie, UV i temperaturę. Nie zastępuj stali w mocowaniu obciążonym bez oceny mechanicznej."))
    ryzyko = {}
    for c in metalowe:
        if c.ksztalt.isNull():
            continue
        bb = c.ksztalt.BoundBox
        dl = max(bb.XLength, bb.YLength, bb.ZLength)
        if blisko_pol_fali(dl, q.p["dol"], q.p["gora"]):
            ryzyko.setdefault(c.nazwa, dl)
    for nazwa, dl in ryzyko.items():
        uwagi.append(T("UWAGA RF: {0}, wymiar {1:.1f} mm bliski λ/2 ({2:.1f} mm). Możliwy element pasożytniczy; orientacja, połączenia i otoczenie wpływają na wynik. To kontrola przesiewowa, nie wyznaczony rezonans.").format(w_jezyku(nazwa), dl, fala(q.p['f'])/2))
    return uwagi
