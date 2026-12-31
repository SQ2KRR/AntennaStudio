"""Połączenie szkieletu z talerzem w bryłach: cztery konstrukcje, tabela gwintów, szczelność, przełączanie i wycofanie budowy.

Uruchom w Pythonie FreeCAD-a z katalogiem dodatku na ścieżce, na przykład:
    freecadcmd -c "import sys; sys.path.insert(0, '.'); exec(open('testy/polaczenia_freecad.py').read())"
Skrypt kończy się wyjątkiem przy pierwszej usterce i wypisuje jedną linię na każdą próbę. Całość trwa kilkanaście minut.
Zmienna PROBY zawęża próbę, na przykład PROBY=probek,aba; dostępne: wzorcow, konstrukcji, gwintow, odmow, probek, wymiany, aba, wycofania, eksportu.
"""
import itertools
import os
import tempfile
import time
from dataclasses import replace
from pathlib import Path

import FreeCAD
import Mesh
import Part

from qfh_studio import mechanika as mech, obiekty as b, projekt_json as pj, siatka, teren

V = FreeCAD.Vector
DODATEK = Path(globals().get("__file__", "testy/polaczenia_freecad.py")).resolve().parents[1]
OS_ANTENY = Part.makeLine(V(0, 0, -300), V(0, 0, 400))
USZCZELNIENIA = ("uszczelka_oslony", "uszczelka_komory", "oring_stopki", "oring_gniazda")


def wzorzec(nazwa):
    return pj.wczytaj((DODATEK / "qfh_studio" / "wzorce" / f"{nazwa}.json").read_text(encoding="utf-8"))


def zbuduj(p, m, s, projekt=None):
    projekt = b.buduj(p, m, s, projekt)
    return projekt, {c.Rodzaj: b.ksztalt_czesci(c) for c in b.czesci(projekt)}


def sprawdz_bryly(czesci):
    """Każda drukowana część to jedna poprawna bryła o czystej siatce, a sztywne części na siebie nie zachodzą."""
    for nazwa, ksztalt in czesci.items():
        if nazwa in b.METALOWE:
            continue
        assert ksztalt.isValid() and len(ksztalt.Solids) == 1, f"{nazwa}: brył {len(ksztalt.Solids)}, poprawna {ksztalt.isValid()}"
        assert siatka.czysta(ksztalt), f"{nazwa}: siatka z błędami"
    sztywne = [n for n in czesci if n not in b.METALOWE and n not in b.MIEKKIE and not n.startswith("probka")]
    for a, c in itertools.combinations(sztywne, 2):
        wspolna = czesci[a].common(czesci[c]).Volume
        assert wspolna < 0.01, f"kolizja {a} × {c}: {wspolna:.2f} mm³"


def kanal_drozny(czesci):
    """Kabel idzie osią przez szkielet i talerz, więc oś nie może trafić w plastik żadnej z tych części."""
    return all(sum(k.Length for k in czesci[n].common(OS_ANTENY).Edges) < 1e-6 for n in ("walec", "podstawa") if n in czesci)


def gwint_dziala(ruchoma, stala, skok):
    """Zwoje naprawdę się zazębiają: część schodzi ruchem śrubowym w prawo, a nie da się jej zsunąć prosto ani odkręcić w lewo.

    Sama poprawna siatka tego nie dowodzi. Nakrętka bez zwojów też ma czystą siatkę, a trzyma się tylko na rysunku.
    """
    def wspolna(obrot, przesuw, potwierdz=False):
        kopia = ruchoma.copy()
        kopia.rotate(V(0, 0, 0), V(0, 0, 1), obrot)
        kopia.translate(V(0, 0, przesuw))
        objetosc = kopia.common(stala).Volume
        # Jądro CAD potrafi dla dwóch gwintów zwrócić pustą część wspólną, choć bryły na siebie zachodzą (zmierzone dla M20).
        # Tam, gdzie oczekujemy zera, potwierdza je druga, niezależna operacja: po odjęciu objętość nie może się zmienić.
        return max(objetosc, abs(kopia.Volume - kopia.cut(stala).Volume)) if potwierdz else objetosc

    def najwieksza(*ruchy):
        # Tam, gdzie oczekujemy kolizji, pusty wynik w jednym położeniu nie może jej ukryć: liczy się większa z dwóch prób.
        return max(wspolna(*ruch) for ruch in ruchy)
    # Część opiera się kołnierzem albo czołem tylko z jednej strony, więc odkręcamy ją w tę stronę, w którą ma wolną drogę.
    # Gwint prawy nie zmienia się przy obrocie o +90° z przesunięciem o +1/4 skoku ani przy ruchu przeciwnym.
    zlozone = wspolna(0, 0, True)
    w_gore, w_dol = wspolna(90, skok / 4), wspolna(-90, -skok / 4)
    # Potwierdzamy tylko ten kierunek, w którym część ma wolną drogę.
    w_prawo = wspolna(90, skok / 4, True) if w_gore <= w_dol else wspolna(-90, -skok / 4, True)
    w_lewo = min(najwieksza((-90, skok / 4), (-90, 0.15 * skok)), najwieksza((90, -skok / 4), (90, -0.15 * skok)))
    prosto = min(najwieksza((0, skok / 2), (0, 0.35 * skok)), najwieksza((0, -skok / 2), (0, -0.35 * skok)))
    return (zlozone < 0.01 and w_prawo < 0.5 and w_lewo > 5 and prosto > 5), (round(zlozone, 3), round(w_prawo, 3), round(w_lewo, 1), round(prosto, 1))


def zamknieta_pustka(czesci):
    """Objętość największej pustki zamkniętej ze wszystkich stron po złożeniu części z uszczelnieniami; 0, gdy wnętrze jest otwarte."""
    skladniki = [czesci[n] for n in czesci if n not in ("druty", "przewod", "elektronika") and not n.startswith("probka")]
    calosc = skladniki[0].fuse(skladniki[1:])
    pustki = [abs(Part.Solid(powloka).Volume) for bryla in calosc.Solids
              for powloka in sorted(bryla.Shells, key=lambda x: -x.BoundBox.DiagonalLength)[1:]]
    return max(pustki, default=0.0)


def dno_bez_otworow(komora):
    """Pionowe sondy przez całą komorę wszędzie trafiają w plastik dna. Zamkniętego dna program nie przewierca pod kabel ani pod odpływ.

    Gwint do masztu pod dnem jest ślepy, więc sonda w osi też musi przejść przez pełne dno nad nim.
    """
    skrzynka = komora.BoundBox
    promien = min(skrzynka.XMax, skrzynka.YMax) - 8
    for r in (0.0, 2.0, promien / 3, 2 * promien / 3, promien):
        for kat in range(0, 360, 30):
            sonda = Part.makeLine(V(0, 0, skrzynka.ZMin - 1), V(0, 0, skrzynka.ZMax + 1))
            sonda.translate(FreeCAD.Rotation(V(0, 0, 1), kat).multVec(V(r, 0, 0)))
            if sum(k.Length for k in komora.common(sonda).Edges) < 1.0:
                return False
    return True


def proba(nazwa, p, m, s, sprawdzenia=()):
    dokument, start = FreeCAD.newDocument("Proba"), time.time()
    try:
        _, czesci = zbuduj(p, m, s)
        sprawdz_bryly(czesci)
        wyniki = [f(czesci) for f in sprawdzenia]
        print(f"OK  {nazwa}: {time.time() - start:.0f} s, części {len(czesci)}" + "".join(f"; {w}" for w in wyniki if w), flush=True)
        return czesci
    finally:
        FreeCAD.closeDocument(dokument.Name)


def odmowa(nazwa, p, m, s, fragment):
    dokument = FreeCAD.newDocument("Odmowa")
    try:
        b.buduj(p, m, s)
    except ValueError as blad:
        assert fragment in str(blad), f"{nazwa}: inny powód odmowy: {blad}"
        assert not dokument.Objects and not dokument.HasPendingTransaction, f"{nazwa}: po odmowie został częściowy model"
        print(f"OK  {nazwa}: odmowa z powodem „{str(blad)[:90]}”, dokument pusty", flush=True)
    else:
        raise AssertionError(f"{nazwa}: budowa powinna zostać odrzucona")
    finally:
        FreeCAD.closeDocument(dokument.Name)


def z_gwintem(ruchoma, stala):
    def sprawdzenie(czesci):
        skok = teren.ROZMIARY[round(sprawdzenie.gwint)]
        dobrze, liczby = gwint_dziala(czesci[ruchoma], czesci[stala], skok)
        assert dobrze, f"gwint {ruchoma} na {stala} nie pracuje: złożone, w prawo, w lewo, prosto = {liczby} mm³"
        assert kanal_drozny(czesci), "kanał kabla jest zatkany"
        return f"gwint {ruchoma}/{stala} pracuje {liczby}, kanał drożny"
    return sprawdzenie


def szczelna_komora(czesci):
    pustka = zamknieta_pustka(czesci)
    assert pustka > 50_000, f"wnętrze nie jest zamknięte, największa pustka {pustka:.0f} mm³"
    assert dno_bez_otworow(czesci["komora"]), "w zamkniętym dnie komory jest otwór"
    # O-ring pod kołnierzem jest tylko tam, gdzie szkielet jest osobną częścią przykręcaną do talerza.
    for nazwa in USZCZELNIENIA:
        assert nazwa in czesci or (nazwa == "oring_stopki" and "docisk" not in czesci), f"brak uszczelnienia {nazwa}"
    scisk = {n: round(sum(czesci[n].common(czesci[c]).Volume for c in ("podstawa", "komora", "oslona", "walec") if c in czesci), 1) for n in ("uszczelka_oslony", "uszczelka_komory")}
    assert all(v > 1 for v in scisk.values()), f"uszczelka nie jest ściskana: {scisk}"
    return f"zamknięta pustka {pustka / 1000:.0f} cm³, dno pełne, ścisk uszczelek {scisk} mm³"


def otwarta_komora(czesci):
    """Komora bez uszczelki ma w dnie otwór na kabel do masztu, więc wnętrze z definicji nie jest zamknięte."""
    assert zamknieta_pustka(czesci) < 50_000, "komora bez uszczelki wyszła zamknięta: zmienił się układ dna"
    return "wnętrze otwarte przez kanał kabla w dnie, zgodnie z projektem"


NAKRETKA, W_TALERZU = z_gwintem("docisk", "walec"), z_gwintem("podstawa", "walec")


def proba_wzorcow():
    """Modele z paczki: trzy Teren z nakrętką i RTK z gwintem w talerzu."""
    NAKRETKA.gwint = W_TALERZU.gwint = 20
    for procent in (95, 100, 105):
        proba(f"Teren_{procent}: nakrętka od spodu M20", *wzorzec(f"Teren_{procent}"), (NAKRETKA, szczelna_komora))
    proba("RTK_100: szkielet wkręcany M20", *wzorzec("RTK_100"), (W_TALERZU, otwarta_komora))


def proba_konstrukcji():
    p, m, s = wzorzec("Teren_100")
    jedna = proba("szkielet i talerz w jednej bryle", p, replace(m, **teren.pola_konstrukcji(teren.JEDNA)), s, (szczelna_komora,))
    assert "podstawa" not in jedna and kanal_drozny(jedna), "jedna bryła: została osobna podstawa albo kanał jest zatkany"
    wsuwana = proba("wsuwana, dwa wkręty", p, replace(m, **teren.pola_konstrukcji(teren.WSUWANA)), s)
    assert "oring_stopki" not in wsuwana and "docisk" not in wsuwana


def proba_gwintow():
    p, m, s = wzorzec("Teren_100")
    rtk = wzorzec("RTK_100")[1]
    for d in (12, 16, 24, 30):
        W_TALERZU.gwint = d
        proba(f"szkielet wkręcany M{d}", p, replace(rtk, stopka_m=d), s, (W_TALERZU,))
    for d in (16, 24):
        NAKRETKA.gwint = d
        proba(f"nakrętka od spodu M{d}", p, replace(m, stopka_m=d), s, (NAKRETKA,))
    W_TALERZU.gwint = 10
    proba("szkielet wkręcany M10 z kablem 1,8 mm", replace(p, kabel=1.8), replace(rtk, stopka_m=10), s, (W_TALERZU,))


def proba_odmow():
    p, m, s = wzorzec("Teren_100")
    rtk = wzorzec("RTK_100")[1]
    odmowa("M10 z kablem 2,5 mm", p, replace(rtk, stopka_m=10), s, "kabel")
    odmowa("M36 pod drutami Ø 50", p, replace(rtk, stopka_m=36), s, "Kołnierz")
    odmowa("nakrętka M12", p, replace(m, stopka_m=12), s, "M16, M20 i M24")
    odmowa("nakrętka M30", p, replace(m, stopka_m=30), s, "M16, M20 i M24")


def proba_probek():
    """Próbki pasowania dla każdego rozmiaru z tabeli: trzpień i pierścień mają ten sam gwint i luz co części właściwe."""
    p, m, s = wzorzec("Teren_100")
    w_modelu = proba("próbki pasowania M20 w modelu", p, replace(m, probka=True), s)
    assert {"probka_trzpienia", "probka_pierscienia"} <= set(w_modelu), "model z próbkami nie ma próbki trzpienia albo nakrętki"
    for d, skok in teren.ROZMIARY.items():
        # Tak jak wychodzą z generatora, próbki są na wspólnej osi i w tej samej fazie gwintu; na stół rozkłada je dopiero model.
        trzpien, pierscien = teren.probki(replace(m, stopka_m=d))
        for nazwa, bryla in (("trzpienia", trzpien), ("nakrętki", pierscien)):
            assert bryla.isValid() and len(bryla.Solids) == 1 and siatka.czysta(bryla), f"próbka {nazwa} M{d}: zła bryła albo siatka"
        # Pierścień powstaje dosunięty do kołnierza trzpienia. Odsuwamy go o cały skok, żeby próba dotyczyła samych zwojów.
        pierscien.translate(V(0, 0, -skok))
        dobrze, liczby = gwint_dziala(pierscien, trzpien, skok)
        assert dobrze, f"próbki M{d} do siebie nie pasują: {liczby}"
        print(f"OK  próbka M{d} × {skok:g}: pierścień wkręca się na trzpień {liczby}", flush=True)


def proba_wymiany():
    """Wymienne szkielety: szkielet 95% i 100% wkręcony w talerz wzorca 105% mieści się pod jego osłoną i pracuje na tej samej nakrętce.

    To podstawa strojenia mechanicznego przez wymianę szkieletu. Próba mówi tylko o geometrii, nie o powtarzalności po wydruku.
    """
    def czesci_wzorca(nazwa):
        dokument = FreeCAD.newDocument("Wymiana")
        try:
            return zbuduj(*wzorzec(nazwa))[1]
        finally:
            FreeCAD.closeDocument(dokument.Name)
    baza = czesci_wzorca("Teren_105")
    for procent in (95, 100):
        szkielet = czesci_wzorca(f"Teren_{procent}")["walec"]
        for nazwa in ("podstawa", "oslona", "komora"):
            wspolna = szkielet.common(baza[nazwa]).Volume
            assert wspolna < 0.01, f"szkielet {procent}% koliduje z częścią „{nazwa}” wzorca 105%: {wspolna:.2f} mm³"
        dobrze, liczby = gwint_dziala(baza["docisk"], szkielet, teren.ROZMIARY[20])
        assert dobrze, f"nakrętka wzorca 105% nie pracuje na szkielecie {procent}%: {liczby}"
        zapas = min(baza["oslona"].distToShape(szkielet)[0], 99)
        print(f"OK  szkielet {procent}% na talerzu i pod osłoną wzorca 105%: bez kolizji, gwint pracuje {liczby}, najmniejszy odstęp od osłony {zapas:.1f} mm", flush=True)


def proba_aba():
    """A, potem B w tym samym projekcie, potem znowu A. Drugie A ma być tym samym modelem co pierwsze, bez resztek po B."""
    dokument = FreeCAD.newDocument("ABA")
    try:
        a, bb = wzorzec("RTK_100"), wzorzec("Teren_100")
        projekt, pierwsze = zbuduj(*a)
        ile = len(dokument.Objects)
        _, srodkowe = zbuduj(*bb, projekt)
        assert "docisk" in srodkowe and "docisk" not in pierwsze
        _, drugie = zbuduj(*a, projekt)
        assert sorted(pierwsze) == sorted(drugie), f"inne części po powrocie: {sorted(set(pierwsze) ^ set(drugie))}"
        assert len(dokument.Objects) == ile, f"w dokumencie zostały obiekty po wariancie B: {ile} -> {len(dokument.Objects)}"
        for nazwa in pierwsze:
            assert abs(pierwsze[nazwa].Volume - drugie[nazwa].Volume) < 1e-6 * max(1.0, pierwsze[nazwa].Volume), f"{nazwa} ma inną objętość po powrocie do A"
        assert b.odczytaj(projekt) == a[0] and b.odczytaj_mechanike(projekt) == a[1], "FCStd nie wrócił do parametrów A"
        print(f"OK  A-B-A: {len(pierwsze)} części, te same objętości i parametry, {ile} obiektów w dokumencie", flush=True)
    finally:
        FreeCAD.closeDocument(dokument.Name)


def proba_wycofania():
    """Błąd w połowie budowy nie zostawia częściowego modelu ani otwartej transakcji, a projekt daje się potem zbudować."""
    dokument = FreeCAD.newDocument("Wycofanie")
    p, m, s = wzorzec("Teren_100")
    prawdziwa = b.WPROST_Z_MECHANIKI.get("oslona"), mech.oslona
    try:
        projekt, przed = zbuduj(p, m, s)
        ile = len(dokument.Objects)

        def zepsuta(*_):
            raise RuntimeError("celowy błąd próby")
        mech.oslona = zepsuta
        if prawdziwa[0]:
            b.WPROST_Z_MECHANIKI["oslona"] = zepsuta
        try:
            b.buduj(replace(p, scianka=2.5), replace(m, oslona_luz=m.oslona_luz + 2), s, projekt)
        except Exception as blad:
            assert "Poprzedni model został przywrócony" in str(blad), f"komunikat nie mówi o przywróceniu: {blad}"
        else:
            raise AssertionError("zepsuta budowa przeszła bez błędu")
        finally:
            mech.oslona = prawdziwa[1]
            if prawdziwa[0]:
                b.WPROST_Z_MECHANIKI["oslona"] = prawdziwa[0]
        assert not dokument.HasPendingTransaction, "po błędzie została otwarta transakcja"
        assert len(dokument.Objects) == ile, "po błędzie zmieniła się liczba obiektów"
        assert b.odczytaj(projekt) == p and b.odczytaj_mechanike(projekt) == m, "po błędzie w projekcie zostały nowe parametry"
        po = {c.Rodzaj: b.ksztalt_czesci(c) for c in b.czesci(projekt)}
        assert all(abs(przed[n].Volume - po[n].Volume) < 1e-6 for n in przed), "po błędzie bryły są inne niż przed nim"
        _, ponownie = zbuduj(p, m, s, projekt)
        sprawdz_bryly(ponownie)
        print("OK  wycofanie: po błędzie budowy parametry, bryły i liczba obiektów bez zmian, transakcja zamknięta, ponowna budowa działa", flush=True)
    finally:
        FreeCAD.closeDocument(dokument.Name)


def proba_eksportu():
    dokument = FreeCAD.newDocument("Eksport")
    try:
        projekt, czesci = zbuduj(*wzorzec("Teren_100"))
        with tempfile.TemporaryDirectory() as katalog:
            stl, mf, step = b.eksportuj_stl(projekt, katalog), b.eksportuj_3mf(projekt, katalog), b.eksportuj_step(projekt, katalog)
            step = step if isinstance(step, (list, tuple)) else [step]
            for plik in (*stl, *mf, *step):
                assert os.path.getsize(plik) > 500, f"pusty plik {plik}"
            nazwy = " ".join(os.path.basename(x) for x in stl)
            for metal in ("druty", "oring", "zlacze", "przewod"):
                assert metal not in nazwy, f"część kupna albo drut trafiły do STL: {nazwy}"
            assert len(mf) == 2 and "TPU" in os.path.basename(mf[1]), "uszczelki TPU nie mają osobnego pliku 3MF"
            for plik in stl:
                siatka_z_pliku = Mesh.Mesh(plik)
                assert siatka_z_pliku.isSolid() and not siatka_z_pliku.hasSelfIntersections(), f"STL z błędami: {os.path.basename(plik)}"
            brył_w_step = len(Part.read(step[0]).Solids)
            assert brył_w_step >= len([n for n in czesci if n not in b.METALOWE]), f"w STEP jest tylko {brył_w_step} brył"
            print(f"OK  eksport: {len(stl)} plików STL o zamkniętych siatkach, 3MF osobno dla TPU, STEP z {brył_w_step} bryłami", flush=True)
    finally:
        FreeCAD.closeDocument(dokument.Name)


start = time.time()
WYBRANE = [x for x in os.environ.get("PROBY", "").split(",") if x]
for proba_ in (proba_wzorcow, proba_konstrukcji, proba_gwintow, proba_odmow, proba_probek, proba_wymiany, proba_aba, proba_wycofania, proba_eksportu):
    if not WYBRANE or proba_.__name__.removeprefix("proba_") in WYBRANE:
        proba_()
print(f"Próby połączeń przeszły ({', '.join(WYBRANE) or 'wszystkie'}), {time.time() - start:.0f} s.", flush=True)
