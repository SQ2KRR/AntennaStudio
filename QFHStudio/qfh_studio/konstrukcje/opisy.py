"""Zdania do rysunków i instrukcji: jak podłączyć i w jakiej kolejności składać. Bez FreeCAD-a."""

from .podstawy import fala


def _mm(x):
    return f"{x:.1f}".replace(".", ",")


def dlugosc_linii(q):
    """Długość ekranowanej części linii ćwierćfalowej."""
    return q.p["vf"] * fala(q.p["f"]) / 4


def _koncowka(q, gdzie):
    if q.linia:
        n, kabel = q.dopasowanie.kable, q.linia.nazwa.split(",")[0]
        ile = "odcinek" if n == 1 else "dwa równe odcinki"
        razem = "" if n == 1 else " Obie żyły złącz razem i oba ekrany razem, na każdym końcu."
        return [f"Utnij {ile} {kabel} (75 Ω): ekran po {_mm(dlugosc_linii(q))} mm, do tego po 5 mm żyły na każdym końcu.{razem}",
                f"Jeden koniec linii: żyła do P1, ekran do P2, {gdzie}. Drugi koniec: żyła do żyły i ekran do ekranu kabla 50 Ω."]
    return [f"Zdejmij płaszcz kabla na 12 mm, ekran skręć w jeden przewód, żyłę odizoluj na 4 mm. Żyła do P1, ekran do P2, {gdzie}."]


def _prady_wspolne(q):
    if q.linia and q.dopasowanie.kable == 2:
        return "Oba kable linii prowadź ciasno razem i zwiń w jeden zwój: to jednocześnie dławik prądów na ekranie."
    return "Tuż za skrzynką nałóż na kabel 3-5 koralików ferrytowych. Bez nich ekran kabla staje się częścią anteny."


def zasilanie(q):
    """[zdanie] do rysunku zasilania wibratora."""
    klucz = q.rodzina.KLUCZ
    if klucz == "gp":
        return ["Promiennik przylutuj do styku środkowego gniazda (P1), prosto w osi. Jego długość liczy się od izolatora, razem ze stykiem: po przylutowaniu zmierz i dotnij koniec.",
                "Cztery przeciwwagi przylutuj w otworach kołnierza (P2) i zegnij w dół dopiero po ostygnięciu.",
                "Wtyk dokręć od dołu, zanim nasadzisz głowicę na rurę. Potem nie będzie do niego dostępu.",
                "Koraliki ferrytowe daj na kabel w rurze, tuż pod wtykiem."]
    if klucz == "lpda":
        return ["Kabel wsuń w dolną rurkę od tyłu i wyprowadź z przodu, w nosku.",
                "Z przodu: ekran przylutuj do dolnej rurki (P2), żyłę poprowadź najkrótszą drogą do górnej (P1).",
                "Z tyłu ekran kabla łączy się tylko z gniazdem. Rurki zwiera mostek w odległości podanej na rysunku.",
                "Kolejne elementy wychodzą na przemian z górnej i dolnej rurki. Pomylenie kolejności odwraca fazę i psuje całą antenę."]
    if klucz in ("biquad", "double", "biquad_yagi"):
        lista = _osemka(q)
        if klucz == "double":
            lista.append("W obu skrzyżowaniach między pętlami druty mijają się w odstępie 2 mm. Włóż między nie skrawek teflonu.")
        return lista
    if q.gniazdo_w_skrzynce:
        lista = ["Styk gniazda połącz z P1, a kołnierz z P2: oczko lutownicze pod jednym z wkrętów i najkrótszy drut.",
                 "Kabel z wtykiem prowadź do tyłu wzdłuż nośnika. " + _prady_wspolne(q)]
    else:
        lista = [*_koncowka(q, "najkrótszymi wyprowadzeniami"), _prady_wspolne(q)]
    if klucz == "krzyzowa":
        lt = q.p["vf"] * fala(q.p["f"]) / 4
        lista += [f"Obie Yagi połącz dwoma równymi odcinkami kabla 75 Ω po {_mm(lt)} mm ekranu i trójnikiem; z trójnika idzie kabel 50 Ω. Wynik RF zakłada pierwszy odcinek λ/4 i idealne złącza.",
                  f"Dla {q.p['skretnosc']} żyła idzie do P1 poziomej, a w pionowej do końca {'dolnego' if q.p['skretnosc'] == 'RHCP' else 'górnego'}. Zamiana odwraca skrętność."]
    return lista


def _osemka(q):
    poczatek = "Gniazdo przykręć od tyłu blachy; jego kołnierz musi mieć z nią czysty, metaliczny styk." if q.gniazdo else "Kabel przełóż przez otwór w środku blachy, a ekran przylutuj do niej dookoła."
    odcinek = q.w["h"] - q.d / 2
    if q.linia:
        return [poczatek, f"Między gniazdem a ósemką jest tylko {_mm(odcinek)} mm, a linia λ/4 ma {_mm(dlugosc_linii(q))} mm. Zwiń ją w pętlę tuż przed blachą.",
                *_koncowka(q, "w środku ósemki: P1 u góry, P2 u dołu")]
    return [poczatek, f"Od gniazda do ósemki idzie odcinek {q.kabel.nazwa.split(',')[0]} długości {_mm(odcinek)} mm. Goły drut zamiast kabla psuje dopasowanie.",
            "Żyła do P1 (górny punkt w środku ósemki), ekran do P2 (dolny). Drut zaczyna się w P1, obiega jedną pętlę do P2, potem drugą z powrotem do P1.",
            "P1 i P2 nie mogą się stykać."]


def montaz(q):
    """Kolejność składania, od pustego stołu do pomiaru."""
    klucz, n = q.rodzina.KLUCZ, q.p.get("nosnik", "")
    dzielone = any(c.nazwa.startswith("Dolna obejma ") for c in q.czesci)
    kroki = ["Wydrukuj jeden uchwyt na próbę i sprawdź, czy drut oraz nośnik wchodzą z lekkim oporem. W razie potrzeby zmień luz.",
             "Utnij i zegnij elementy według rysunku „Elementy”. Długość mierz w osi drutu."]
    if klucz in ("biquad", "double", "biquad_yagi"):
        kroki += ["Wywierć blachę według szablonu 1:1. Najpierw sprawdź linijką, czy wydruk szablonu ma dobrą skalę."]
        if klucz == "biquad_yagi" and n == "szpilka":
            kroki += [f"Przełóż pręty M{q.p['szpilka_m']} przez blachę i skręć je nakrętkami od tyłu. Mają iść dokładnie przez środki pętli: wyżej albo niżej stal psuje SWR.",
                      "Nakładaj na przemian tulejki i uchwyty, od blachy do przodu. Długość tulejki jest w jej nazwie.", "Na końcu nałóż podkładki i nakrętki. Dokręć tyle, żeby nic się nie obracało."]
        elif klucz == "biquad_yagi":
            kroki += ["Wsuń nośnik w kołnierz i blachę. Nośnik pod środkiem ósemek musi być izolacyjny."]
            if not dzielone:
                kroki += ["Nałóż uchwyty z ósemkami i dociśnij je wkrętami."]
        else:
            kroki += ["Przykręć uchwyt ósemki do blachy i wciśnij drut w rowki. Zabezpiecz kroplą kleju."]
        kroki += ["Przykręć gniazdo, przylutuj kabel i dopiero wtedy przykręć wspornik masztu: zasłania dostęp do gniazda."]
    elif klucz == "gp":
        kroki += ["Włóż gniazdo z przeciwwagami w głowicę od góry, rowkami. Przykręć docisk czterema wkrętami 2 × 10.", "Nakręć wtyk, wsuń kabel do rury i nasadź głowicę."]
    elif klucz == "lpda":
        kroki += ["Przewierć obie rurki naraz, na jednej podporze. Otwory muszą leżeć w tej samej płaszczyźnie.", "Nałóż dystanse, potem wciśnij i przylutuj albo skręć elementy.",
                  "Załóż mostek zwierający, przeciągnij kabel i połącz go w nosku."]
    elif n == "szpilka":
        kroki += [f"Na pręty M{q.p['szpilka_m']} nakładaj od tyłu: obejmę, uchwyty i tulejki między nimi. Długość tulejki jest w jej nazwie.",
                  "Skręć całość nakrętkami, celując wzrokiem wzdłuż elementów: mają leżeć w jednej płaszczyźnie."]
    elif n and not dzielone:
        kroki += ["Zaznacz na nośniku położenia elementów z rysunku złożeniowego. Wsuń uchwyty w kolejności i dociśnij wkrętami 2 × 10 od spodu."]
    if dzielone:
        kroki += ["Zaznacz położenia elementów. Załóż korpusy i dolne obejmy promieniowo, skręć parami śrub nylonowych M3 × 12 z nakrętkami. Nie zgniataj rurki. Obejma masztu, kołnierz i osobna płytka złącza zachowują dotychczasowe mocowania."]
    if n in ("pret_izol", "rurka_izol"):
        kroki += ["Nie używaj włókna węglowego ani metalowych tulei w pobliżu elementów. Dociśnij uchwyty lekko; cienką rurkę łatwo zgnieść. Sprawdź obrót każdego uchwytu i wykonaj pomiar RF po montażu."]
    if q.p.get("pokrycie_w") == "tpu":
        kroki += ["Załóż płaską uszczelkę TPU i skręć pokrywę równomiernie. Uszczelnij osobno przepusty przewodów; sprawdź szczelność."]
    elif q.p.get("pokrycie_w") == "zatrzask":
        kroki += ["Załóż pokrywę ostrożnie, aż oba języki wejdą w kieszenie. Nie używaj siły; wydrukuj próbkę."]
    kroki += ["Połącz zasilanie według rysunku „Zasilanie”, załóż pokrywę.",
              "Zmierz SWR NanoVNA z dala od metalu. Jeżeli rezonans wypadł gdzie indziej, wpisz w „Skala wykonania” wynik dzielenia: zmierzony / projektowany.",
              "Po strojeniu zabezpiecz połączenia lakierem albo silikonem bezkwasowym (kwaśny koroduje miedź)."]
    return kroki
