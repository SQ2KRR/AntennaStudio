"""Zdania do rysunków i instrukcji: jak podłączyć i w jakiej kolejności składać. Bez FreeCAD-a."""
from qfh_studio.jezyk import T, znak

from .podstawy import fala


def _mm(x):
    return f"{x:.1f}".replace(".", znak())


def dlugosc_linii(q):
    """Długość ekranowanej części linii ćwierćfalowej."""
    return q.p["vf"] * fala(q.p["f"]) / 4


def _koncowka(q, gdzie):
    if q.linia:
        n, kabel = q.dopasowanie.kable, q.linia.nazwa.split(",")[0]
        ile = T("odcinek") if n == 1 else T("dwa równe odcinki")
        razem = "" if n == 1 else T(" Obie żyły złącz razem i oba ekrany razem, na każdym końcu.")
        return [T("Utnij {0} {1} (75 Ω): ekran po {2} mm, do tego po 5 mm żyły na każdym końcu.{3}").format(ile, kabel, _mm(dlugosc_linii(q)), razem),
                T("Jeden koniec linii: żyła do P1, ekran do P2, {0}. Drugi koniec: żyła do żyły i ekran do ekranu kabla 50 Ω.").format(gdzie)]
    return [T("Zdejmij płaszcz kabla na 12 mm, ekran skręć w jeden przewód, żyłę odizoluj na 4 mm. Żyła do P1, ekran do P2, {0}.").format(gdzie)]


def _prady_wspolne(q):
    if q.linia and q.dopasowanie.kable == 2:
        return T("Oba kable linii prowadź ciasno razem i zwiń w jeden zwój: to jednocześnie dławik prądów na ekranie.")
    return T("Tuż za skrzynką nałóż na kabel 3-5 koralików ferrytowych. Bez nich ekran kabla staje się częścią anteny.")


def zasilanie(q):
    """[zdanie] do rysunku zasilania wibratora."""
    klucz = q.rodzina.KLUCZ
    if klucz == "gp":
        return [T("Promiennik przylutuj do styku środkowego gniazda (P1), prosto w osi. Jego długość liczy się od izolatora, razem ze stykiem: po przylutowaniu zmierz i dotnij koniec."),
                T("Cztery przeciwwagi przylutuj w otworach kołnierza (P2) i zegnij w dół dopiero po ostygnięciu."),
                T("Wtyk dokręć od dołu, zanim nasadzisz głowicę na rurę. Potem nie będzie do niego dostępu."),
                T("Koraliki ferrytowe daj na kabel w rurze, tuż pod wtykiem.")]
    if klucz == "lpda":
        return [T("Kabel wsuń w dolną rurkę od tyłu i wyprowadź z przodu, w nosku."),
                T("Z przodu: ekran przylutuj do dolnej rurki (P2), żyłę poprowadź najkrótszą drogą do górnej (P1)."),
                T("Z tyłu ekran kabla łączy się tylko z gniazdem. Rurki zwiera mostek w odległości podanej na rysunku."),
                T("Kolejne elementy wychodzą na przemian z górnej i dolnej rurki. Pomylenie kolejności odwraca fazę i psuje całą antenę.")]
    if klucz in ("biquad", "double", "biquad_yagi"):
        lista = _osemka(q)
        if klucz == "double":
            lista.append(T("W obu skrzyżowaniach między pętlami druty mijają się w odstępie 2 mm. Włóż między nie skrawek teflonu."))
        return lista
    if q.gniazdo_w_skrzynce:
        lista = [T("Styk gniazda połącz z P1, a kołnierz z P2: oczko lutownicze pod jednym z wkrętów i najkrótszy drut."),
                 T("Kabel z wtykiem prowadź do tyłu wzdłuż nośnika. ") + _prady_wspolne(q)]
    else:
        lista = [*_koncowka(q, T("najkrótszymi wyprowadzeniami")), _prady_wspolne(q)]
    if klucz == "krzyzowa":
        lt = q.p["vf"] * fala(q.p["f"]) / 4
        lista += [T("Obie Yagi połącz dwoma równymi odcinkami kabla 75 Ω po {0} mm ekranu i trójnikiem; z trójnika idzie kabel 50 Ω. Wynik RF zakłada pierwszy odcinek λ/4 i idealne złącza.").format(_mm(lt)),
                  T("Dla {0} żyła idzie do P1 poziomej, a w pionowej do końca {1}. Zamiana odwraca skrętność.").format(q.p['skretnosc'], T('dolnego') if q.p['skretnosc'] == 'RHCP' else T('górnego'))]
    return lista


def _osemka(q):
    poczatek = T("Gniazdo przykręć od tyłu blachy; jego kołnierz musi mieć z nią czysty, metaliczny styk.") if q.gniazdo else T("Kabel przełóż przez otwór w środku blachy, a ekran przylutuj do niej dookoła.")
    odcinek = q.w["h"] - q.d / 2
    if q.linia:
        return [poczatek, T("Między gniazdem a ósemką jest tylko {0} mm, a linia λ/4 ma {1} mm. Zwiń ją w pętlę tuż przed blachą.").format(_mm(odcinek), _mm(dlugosc_linii(q))),
                *_koncowka(q, T("w środku ósemki: P1 u góry, P2 u dołu"))]
    return [poczatek, T("Od gniazda do ósemki idzie odcinek {0} długości {1} mm. Goły drut zamiast kabla psuje dopasowanie.").format(q.kabel.nazwa.split(',')[0], _mm(odcinek)),
            T("Żyła do P1 (górny punkt w środku ósemki), ekran do P2 (dolny). Drut zaczyna się w P1, obiega jedną pętlę do P2, potem drugą z powrotem do P1."),
            T("P1 i P2 nie mogą się stykać.")]


def montaz(q):
    """Kolejność składania, od pustego stołu do pomiaru."""
    klucz, n = q.rodzina.KLUCZ, q.p.get("nosnik", "")
    dzielone = any(c.nazwa.startswith("Dolna obejma ") for c in q.czesci)
    kroki = [T("Wydrukuj jeden uchwyt na próbę i sprawdź, czy drut oraz nośnik wchodzą z lekkim oporem. W razie potrzeby zmień luz."),
             T("Utnij i zegnij elementy według rysunku „Elementy”. Długość mierz w osi drutu.")]
    if klucz in ("biquad", "double", "biquad_yagi"):
        kroki += [T("Wywierć blachę według szablonu 1:1. Najpierw sprawdź linijką, czy wydruk szablonu ma dobrą skalę.")]
        if klucz == "biquad_yagi" and n == "szpilka":
            kroki += [T("Przełóż pręty M{0} przez blachę i skręć je nakrętkami od tyłu. Mają iść dokładnie przez środki pętli: wyżej albo niżej stal psuje SWR.").format(q.p['szpilka_m']),
                      T("Nakładaj na przemian tulejki i uchwyty, od blachy do przodu. Długość tulejki jest w jej nazwie."), T("Na końcu nałóż podkładki i nakrętki. Dokręć tyle, żeby nic się nie obracało.")]
        elif klucz == "biquad_yagi":
            kroki += [T("Wsuń nośnik w kołnierz i blachę. Nośnik pod środkiem ósemek musi być izolacyjny.")]
            if not dzielone:
                kroki += [T("Nałóż uchwyty z ósemkami i dociśnij je wkrętami.")]
        else:
            kroki += [T("Przykręć uchwyt ósemki do blachy i wciśnij drut w rowki. Zabezpiecz kroplą kleju.")]
        kroki += [T("Przykręć gniazdo, przylutuj kabel i dopiero wtedy przykręć wspornik masztu: zasłania dostęp do gniazda.")]
    elif klucz == "gp":
        kroki += [T("Włóż gniazdo z przeciwwagami w głowicę od góry, rowkami. Przykręć docisk czterema wkrętami 2 × 10."), T("Nakręć wtyk, wsuń kabel do rury i nasadź głowicę.")]
    elif klucz == "lpda":
        kroki += [T("Przewierć obie rurki naraz, na jednej podporze. Otwory muszą leżeć w tej samej płaszczyźnie."), T("Nałóż dystanse, potem wciśnij i przylutuj albo skręć elementy."),
                  T("Załóż mostek zwierający, przeciągnij kabel i połącz go w nosku.")]
    elif n == "szpilka":
        kroki += [T("Na pręty M{0} nakładaj od tyłu: obejmę, uchwyty i tulejki między nimi. Długość tulejki jest w jej nazwie.").format(q.p['szpilka_m']),
                  T("Skręć całość nakrętkami, celując wzrokiem wzdłuż elementów: mają leżeć w jednej płaszczyźnie.")]
    elif n and not dzielone:
        kroki += [T("Zaznacz na nośniku położenia elementów z rysunku złożeniowego. Wsuń uchwyty w kolejności i dociśnij wkrętami 2 × 10 od spodu.")]
    if dzielone:
        kroki += [T("Zaznacz położenia elementów. Załóż korpusy i dolne obejmy promieniowo, skręć parami śrub nylonowych M3 × 12 z nakrętkami. Nie zgniataj rurki. Obejma masztu, kołnierz i osobna płytka złącza zachowują dotychczasowe mocowania.")]
    if n in ("pret_izol", "rurka_izol"):
        kroki += [T("Nie używaj włókna węglowego ani metalowych tulei w pobliżu elementów. Dociśnij uchwyty lekko; cienką rurkę łatwo zgnieść. Sprawdź obrót każdego uchwytu i wykonaj pomiar RF po montażu.")]
    if q.p.get("pokrycie_w") == "tpu":
        kroki += [T("Załóż płaską uszczelkę TPU i skręć pokrywę równomiernie. Uszczelnij osobno przepusty przewodów; sprawdź szczelność.")]
    elif q.p.get("pokrycie_w") == "zatrzask":
        kroki += [T("Załóż pokrywę ostrożnie, aż oba języki wejdą w kieszenie. Nie używaj siły; wydrukuj próbkę.")]
    kroki += [T("Połącz zasilanie według rysunku „Zasilanie”, załóż pokrywę."),
              T("Zmierz SWR NanoVNA z dala od metalu. Jeżeli rezonans wypadł gdzie indziej, wpisz w „Skala wykonania” wynik dzielenia: zmierzony / projektowany."),
              T("Po strojeniu zabezpiecz połączenia lakierem albo silikonem bezkwasowym (kwaśny koroduje miedź).")]
    return kroki
