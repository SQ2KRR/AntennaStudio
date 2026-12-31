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
    if q.dopasowanie.toroid:
        return _rdzen(q)
    if klucz in _WLASNE:
        return _WLASNE[klucz](q)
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


def _rdzen(q):
    a, c = q.dopasowanie.toroid
    nawijanie = (T("Nawiń {0} zwojów kabla RG-316 na rdzeń FT240-43, równo po całym obwodzie. Każde przejście przez środek to jeden zwój.").format(a) if q.dopasowanie.klucz == "tor1" else
                 T("Nawiń na rdzeń FT240-43 dwa osobne uzwojenia drutem emaliowanym 1 mm: {0} zwojów od gniazda i {1} zwojów od anteny. Każde przejście przez środek to jeden zwój.").format(a, c))
    od_gniazda = (T("Od strony gniazda: żyła do styku, ekran do kołnierza. Od strony anteny: żyła do jednej śruby M5 (P1), ekran do drugiej (P2).") if q.dopasowanie.klucz == "tor1" else
                  T("Uzwojenie od gniazda: jeden koniec do styku, drugi do kołnierza. Uzwojenie od anteny: końce do obu śrub M5 (P1 i P2)."))
    return [nawijanie, od_gniazda, T("Załóż rdzeń na słupek w puszce i przykręć docisk. Nie dokręcaj mocno: ferryt jest kruchy."),
            T("Drut anteny przewlecz przez ucho, owiń na sobie 5-6 razy i dopiero jego koniec zaprowadź pod śrubę M5. Ciężar trzyma ucho, a nie śruba."),
            T("Zanim zamkniesz puszkę, sprawdź omomierzem, czy każde uzwojenie ma przejście. Potem włóż torebkę żelu krzemionkowego i załóż uszczelkę.") if q.p.get("pokrycie_w") == "tpu"
            else T("Dolny otwór Ø 3 mm zostaw drożny: tędy wycieka skroplona woda.")]


def _petlowy(q):
    lt = q.kabel.vf * fala(q.p["f"]) / 2
    kabel = q.kabel.nazwa.split(",")[0]
    return [T("Utnij odcinek {0}: ekran {1} mm i po 5 mm żyły na obu końcach. To jest symetryzator 4:1.").format(kabel, _mm(lt)),
            T("Żyłę jednego końca połącz z P1 i ze stykiem gniazda, a żyłę drugiego końca z P2."),
            T("Ekrany obu końców połącz razem i z kołnierzem gniazda. Ekran nie dotyka P1 ani P2."),
            T("Kabel zwiń w luźną pętlę za skrzynką i przypnij opaską. Nie prowadź go wzdłuż prętów."),
            T("Odbiornik radiowy z wejściem 75 Ω pasuje do tej anteny jeszcze lepiej niż 50 Ω.")]


def _jpole(q):
    return [T("Żyłę (P1) połącz z długą rurką, a ekran (P2) z krótką. Oczka lutownicze ściskają w środku skrzynki śruby przechodzące przez rurki."),
            T("Skrzynkę ustaw tak, żeby śruby były {0} mm nad górną krawędzią mostka.").format(_mm(q.w["h_Z"] - 2)),
            T("Na kablu tuż pod skrzynką zwiń 5 ciasnych zwojów o średnicy ok. 10 cm albo nałóż 5 koralików ferrytowych. Bez dławika kabel promieniuje razem z anteną."),
            T("Dopasowanie poprawiasz przesuwając skrzynkę po rurkach: najpierw zmierz, potem przewierć rurki.")]


def _piec_osmych(q):
    indukcyjnosc, zwoje, _ = q.rodzina.cewka(q.p, q.w)
    return [T("Nawiń {0} zwoju drutu Ø {1} mm na karkasie, ok. {2} µH. Zostaw odstęp między zwojami równy średnicy drutu.").format(_mm(zwoje), _mm(q.p["drut_cewki"]), f"{indukcyjnosc:.2f}".replace(".", znak())),
            T("Dolny koniec drutu przełóż przez otwór do środka karkasu i przylutuj do styku gniazda (P1)."),
            T("Górny koniec zakończ oczkiem i przykręć wkrętem M3, który dociska promiennik."),
            T("Cztery przeciwwagi przylutuj w otworach kołnierza (P2) i zegnij w dół dopiero po ostygnięciu."),
            T("Przy strojeniu ściskaj albo rozciągaj zwoje. Gdy SWR jest dobry, zalej je klejem.")]


def _qfh(q):
    return [T("Na kabel nałóż 5 koralików ferrytowych i wciągnij go rurą od dołu do głowicy. Koraliki mają zostać tuż pod głowicą: to dławik."),
            T("Żyłę połącz z P1, a ekran z P2. W każdym punkcie spotykają się po dwa końce drutu: jeden z dużej pętli, jeden z małej."),
            T("Pary sprawdź na rysunku. Zamiana jednej pary odwraca skrętność i satelita prawie znika."),
            T("Na dole drut każdej pętli przechodzi na wylot przez otwory w rurze i nigdzie nie styka się z drugą pętlą ani z kablem.")]


_WLASNE = {"petlowy": _petlowy, "jpole": _jpole, "piec_osmych": _piec_osmych, "qfh_ramiona": _qfh}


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
    if q.rodzina.wisi(q.p, q.w):
        kroki += [T("Izolatory i puszkę drukuj z PETG albo ASA, z wypełnieniem 100%. Jajko stawiaj na płaskim końcu, płytkę i izolator żebrowany kładź płasko. PLA mięknie na słońcu, więc się nie nadaje."),
                  T("Zanim zawiesisz antenę, powieś na każdym izolatorze i uchu puszki ok. {0:.0f} kg na dobę, tuż nad ziemią. To dwa razy więcej, niż pociągnie drut przy silnym wietrze.").format(2 * q.sila / 9.81),
                  T("Zmontuj puszkę: gniazdo od dołu, rdzeń na słupek, śruby M5 w boczne ściany, łbem do środka. Koniec drutu zaciśnij między dwiema nakrętkami."),
                  T("Przewlecz drut przez kanały w uchach i izolatorach, a wolny koniec owiń co najmniej pięć razy wokół drutu. Linka idzie przez drugi kanał. Naciągaj stopniowo i zostaw zwis.")]
    elif klucz == "jpole":
        kroki += [T("Skręć albo zlutuj rurki z mostkiem w literę J. Ustaw równy odstęp osi: {0} mm.").format(_mm(q.rodzina.odstep(q.p))),
                  T("Od góry nasuń na obie rurki skrzynkę zasilania, a potem dystans."),
                  T("Włóż dół litery J i koniec masztu w tylną połówkę podstawy, przyłóż przednią i skręć śrubami, po trochu każdą.")]
    elif klucz == "qfh_ramiona":
        kroki += [T("Nasuń na rurę kostkę złącza, dwie dolne piasty, dwie środkowe i głowicę. Wysokości odmierz z rysunku złożeniowego."),
                  T("Wklej ramiona w piasty, a na ich końce nałóż końcówki. Środkowe ramiona są obrócone o 90° względem górnych i dolnych."),
                  T("Prowadź drut od głowicy po ramieniu, w dół po końcówkach, na wylot przez rurę i z powrotem do głowicy. Każdą końcówkę zwiąż opaską.")]
    elif klucz == "piec_osmych":
        kroki += [T("Włóż gniazdo z przeciwwagami w głowicę od góry i przykręć karkas cewki czterema wkrętami 2 × 10."), T("Nawiń cewkę, wsuń promiennik w karkas i dociśnij go wkrętem M3. Nakręć wtyk, wsuń kabel do rury i nasadź głowicę.")]
    elif klucz in ("biquad", "double", "biquad_yagi"):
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
        kroki += [T("Przewierć obie rurki naraz, na jednej podporze. Otwory muszą leżeć w tej samej płaszczyźnie."), (T("Nasuń na rurki kostki dipoli i dystanse. Każdą połówkę elementu wsuń w kostkę i przykręć śrubą przez rurkę. Kostki lewe i prawe idą na przemian.")
                                                                                                                         if hasattr(q, "kostki") else T("Nałóż dystanse, potem wciśnij elementy w otwory rurek i przylutuj.")),
                  T("Załóż mostek zwierający, przeciągnij kabel i połącz go w nosku.")]
    elif n == "szpilka":
        kroki += [T("Na pręty M{0} nakładaj od tyłu: obejmę, uchwyty i tulejki między nimi. Długość tulejki jest w jej nazwie.").format(q.p['szpilka_m']),
                  T("Skręć całość nakrętkami, celując wzrokiem wzdłuż elementów: mają leżeć w jednej płaszczyźnie.")]
    elif n and not dzielone:
        kroki += [T("Zaznacz na nośniku położenia elementów z rysunku złożeniowego. Wsuń uchwyty w kolejności i dociśnij wkrętami 2 × 10 od spodu.")]
    if q.moc.stopien:
        kroki.insert(0, T("Mocniejsze części drukuj z co najmniej 5 obrysami i wypełnieniem od 40%. Bez tego grubsza ściana jest w środku prawie pusta."))
    if q.moc.sruby:
        kroki += [T("Śruby na wylot dokręcaj z podkładkami, po trochu i na krzyż. Plastik siada, więc dociągnij je po dobie.")]
    if dzielone:
        kroki += [T("Zaznacz położenia elementów. Załóż korpusy i dolne obejmy promieniowo, skręć parami śrub nylonowych M3 z nakrętkami. Nie zgniataj rurki. Obejma masztu, kołnierz i osobna płytka złącza zachowują dotychczasowe mocowania.")]
    if n in ("pret_izol", "rurka_izol"):
        kroki += [T("Nie używaj włókna węglowego ani metalowych tulei w pobliżu elementów. Dociśnij uchwyty lekko; cienką rurkę łatwo zgnieść. Sprawdź obrót każdego uchwytu i wykonaj pomiar RF po montażu.")]
    if q.p.get("pokrycie_w") == "tpu" and q.rodzina.wisi(q.p, q.w):
        kroki += [T("Załóż pierścienie z TPU: jeden pod kołnierz gniazda i po jednym pod szeroką podkładkę każdej śruby M5. Włóż do środka torebkę żelu krzemionkowego."),
                  T("Ułóż uszczelkę w rowku, szerokim spodem w dół, na sucho, bez silikonu. Śruby pokrywy dokręcaj na krzyż i po trochu, aż pokrywa dotknie korpusu na całym obwodzie.")]
    elif q.p.get("pokrycie_w") == "tpu":
        kroki += [T("Załóż płaską uszczelkę TPU i skręć pokrywę równomiernie. Uszczelnij osobno przepusty przewodów; sprawdź szczelność.")]
    elif q.p.get("pokrycie_w") == "zatrzask":
        kroki += [T("Załóż pokrywę ostrożnie, aż oba języki wejdą w kieszenie. Nie używaj siły; wydrukuj próbkę.")]
    kroki += [T("Połącz zasilanie według rysunku „Zasilanie”, załóż pokrywę."),
              T("Zmierz SWR NanoVNA z dala od metalu. Jeżeli rezonans wypadł gdzie indziej, wpisz w „Skala wykonania” wynik dzielenia: zmierzony / projektowany."),
              T("Po strojeniu zabezpiecz połączenia lakierem albo silikonem bezkwasowym (kwaśny koroduje miedź).")]
    return kroki
