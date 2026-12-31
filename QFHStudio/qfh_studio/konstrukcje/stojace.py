"""Złożenia anten stojących: J-pole, duża QFH na ramionach i karkas cewki dla 5/8 fali."""
from qfh_studio.jezyk import T

from math import atan2, cos, degrees, hypot, pi, radians, sin, tan

import Part

from . import bryly as b, nosnik

SZPARA = 0.8            # mm między połówkami podstawy, żeby śruby miały co ściskać
NAJCIENSZA_RURKA_J = 4.0


# --- J-pole --------------------------------------------------------------

def buduj_jpole(q):
    if q.d < NAJCIENSZA_RURKA_J:
        raise ValueError(T("J-pole stoi na własnych rurkach, więc potrzebuje średnicy co najmniej {0:g} mm.").format(NAJCIENSZA_RURKA_J))
    s, w = q.rodzina.odstep(q.p), q.w
    skrzynka = _SkrzynkaJ(q, s, w["h_Z"])
    gora_podstawy = min(45.0, w["h_Z"] - skrzynka.pol_z - 2.0)
    if gora_podstawy < 10:
        raise ValueError(T("Punkt zasilania wypada zbyt nisko, żeby pod skrzynką zmieściła się podstawa. Wybierz mniejsze złącze."))
    for nazwa, y, l in (("długa", 0.0, w["l_W"]), ("krótka", -s, w["l_S"])):
        q.dodaj(f"Rurka J, {nazwa}", b.walec(q.d / 2, (0, y, 2.0), (0, y, l)), "metal", T("Ø {0:g} mm, {1:.1f} mm; miedź, mosiądz albo aluminium").format(q.d, l - 2.0))
    q.dodaj("Mostek J", b.blok((-q.d / 2, q.d / 2), (-s - q.d / 2, q.d / 2), (-2.0, 2.0)), "metal", T("płaskownik 4 mm, łączy dół obu rurek"))
    for y in (0.0, -s):
        q.dodaj("Śruba mostka z łbem", b.walec(1.5, (0, y, -2), (0, y, 12)).fuse(b.walec(2.8, (0, y, -4.4), (0, y, -2))), "sruba", T("M3 × 14 w nagwintowany koniec rurki albo lut"))
    _podstawa_j(q, s, gora_podstawy)
    skrzynka.dodaj()
    _dystans_j(q, s, w["l_S"])


def _podstawa_j(q, s, gora):
    """Dwie połówki jak forma: ściskają naraz rurki, mostek i maszt."""
    fi, r, moc = q.p["maszt_fi"], q.r, q.moc
    m, plus = min(moc.sruba(4), 6), moc.scianka(0.0)
    y0, pol_x = -s / 2, max(fi / 2 + 5, q.d / 2 + 8) + plus
    pol_y = max(s / 2 + q.d / 2, fi / 2) + 8.0 + 1.5 * m + plus
    # Maszt wchodzi 46 mm w podstawę, a w mocniejszych głębiej.
    dol = -14.0 - moc.dlugosc(46.0)
    bryla = b.blok((-pol_x, pol_x), (y0 - pol_y, y0 + pol_y), (dol, gora))
    if moc.zebra:
        # Grzbiet na osi masztu biegnie w górę aż po rurki; drukuje się go na stojąco.
        bryla = bryla.fuse([b.grzbiet(pol_y - 2.5 * m - 3.0, moc.zebro[0], dol, gora, kat, (zn * pol_x, y0)) for kat, zn in ((0, 1), (180, -1))])
    wnetrze = [b.walec(r, (0, y, 0), (0, y, gora + 1)) for y in (0.0, -s)]
    wnetrze.append(b.blok((-r, r), (-s - r, r), (-2.2, 2.2)))
    wnetrze += [b.walec(3.2, (0, y, -6), (0, y, 0)) for y in (0.0, -s)]
    wnetrze.append(b.walec(fi / 2 + 0.1, (0, y0, dol - 1), (0, y0, -14)))
    wysokosci = [max(gora - 8, 2), -14.0 + 0.48 * (dol + 14.0)]
    if moc.sruby:
        wysokosci = [wysokosci[0], -16.0, dol + 8.0]
    miejsca = [(y0 + zn * (pol_y - 1.5 * m), z) for zn in (1, -1) for z in wysokosci]
    wnetrze += [b.walec(m / 2 + 0.2, (-pol_x - 1, y, z), (pol_x + 1, y, z)) for y, z in miejsca]
    for nazwa, x in (("tył", (-pol_x - 20, -SZPARA / 2)), ("przód", (SZPARA / 2, pol_x + 20))):
        polowka = b.scal([bryla.common(b.blok(x, (y0 - pol_y, y0 + pol_y), (dol, gora)))], wnetrze, b.Z if moc.zebra else b.X)
        q.druk(f"Podstawa J, {nazwa}", polowka, T("PETG albo ASA; trzyma rurki i maszt"))
    for y, z in miejsca:
        nazwa, sruba = b.sruba_przelotowa(m, (pol_x, y, z), (-pol_x, y, z))
        q.dodaj(nazwa, sruba, "sruba", T("skręca połówki podstawy"), q.material_srub_masztu())
    maszt = b.walec(fi / 2, (0, y0, -200), (0, y0, -14.5))
    q.dodaj_maszt("Rura masztu", maszt, T("rura Ø {0:g} mm").format(fi))


class _SkrzynkaJ:
    """Nasuwana na obie rurki. Śruba przez ściankę i rurkę ściska w środku oczko lutownicze."""

    def __init__(self, q, s, z):
        self.q, self.s, self.z, self.g = q, s, z, q.gniazdo
        r, plus = q.r, q.moc.scianka(0.0)
        self.przod, self.tyl = r + 4.0, -(r + 3.0) - nosnik.TYL_SKRZYNKI
        self.pol_z = max((self.g.obrys if self.g else q.kabel.srednica + 8) / 2 + 1.5, 15.0) + plus
        szerokosc = max(self.g.obrys if self.g else 0, s - 2 * r - 4)
        self.y = min(-s - r - 5, -s / 2 - szerokosc / 2 - 1.5) - plus, max(r + 5, -s / 2 + szerokosc / 2 + 1.5) + plus
        self.plus, self.pokrywa_g = plus, min(q.moc.grubosc(b.POKRYWA), b.POKRYWA + 1.0)
        self.wneka_y = -s + r + 2, -r - 2
        self.sruba = 4 if q.d >= 8 else 3 if q.d >= 6 else 2

    def rogi(self):
        srodek, pol = -self.s / 2, min(max((self.wneka_y[1] - self.wneka_y[0]) / 2, 4.0), 12.0)
        return [(srodek + zn * pol, self.z + a * (self.pol_z - 3.2)) for zn in (1, -1) for a in (1, -1)]

    def dodaj(self):
        q, z, x_tyl = self.q, self.z, self.tyl
        bryla = b.blok((x_tyl, self.przod), self.y, (z - self.pol_z, z + self.pol_z))
        dziury = [b.walec(q.r, (0, y, z - 50), (0, y, z + 50)) for y in (0.0, -self.s)]
        if self.wneka_y[1] - self.wneka_y[0] < 6:
            raise ValueError(T("Rurki są za blisko siebie na skrzynkę zasilania. Zwiększ odstęp osi albo zmniejsz średnicę."))
        dziury.append(b.blok((x_tyl + nosnik.TYL_SKRZYNKI, self.przod + 1), self.wneka_y, (z - self.pol_z + 6.4 + self.plus, z + self.pol_z - 6.4 - self.plus)))
        dziury += [b.wzdluz_x(b.PILOT_2 / 2, self.przod - 8.5, self.przod + 1, y, zr) for y, zr in self.rogi()]
        dziury += [b.walec(self.sruba / 2 + 0.2, (0, a, z), (0, c, z)) for a, c in ((self.y[1] + 1, self.wneka_y[1] - 1), (self.y[0] - 1, self.wneka_y[0] + 1))]
        if self.g:
            dziury += b.otwory_gniazda(self.g, x_tyl, -self.s / 2, z, nosnik.TYL_SKRZYNKI)
        else:
            dziury.append(b.wzdluz_x(q.kabel.srednica / 2 + 0.2, x_tyl - 1, x_tyl + 8, -self.s / 2, z))
        q.druk("Skrzynka zasilania J", b.scal([bryla], dziury))
        pokrywa = b.blok((self.przod, self.przod + self.pokrywa_g), self.y, (z - self.pol_z, z + self.pol_z))
        q.druk("Pokrywa skrzynki", b.scal([pokrywa], [b.wzdluz_x(b.PRZELOT_2 / 2, self.przod - 1, self.przod + 9, y, zr) for y, zr in self.rogi()]))
        for y, zr in self.rogi():
            q.dodaj("Wkręt 2 × 10", b.wkret(self.przod + self.pokrywa_g, y, zr), "sruba", T("samogwintujący"))
        self._zaciski()
        if self.g:
            q.dodaj_gniazdo(x_tyl, -self.s / 2, z, nosnik.TYL_SKRZYNKI)
        x = x_tyl - (self.g.grubosc + self.g.wtyk[1] if self.g else 0)
        q.dodaj_kabel([(x, -self.s / 2, z), (x - 15, -self.s / 2, z), (x - 15, -self.s / 2, z - 140)])

    def _zaciski(self):
        m, z = self.sruba, self.z
        dlugosc = 5 * round((self.y[1] - self.wneka_y[1] + 1.6 * m) / 5 + 0.49)
        for a, zn in ((self.y[1], -1), (self.y[0], 1)):
            leb = b.walec(m * 0.9, (0, a - zn * 0.7 * m, z), (0, a, z))
            self.q.dodaj(f"Śruba M{m} × {dlugosc} z nakrętką", b.walec(m / 2, (0, a, z), (0, a + zn * dlugosc, z)).fuse(leb), "sruba", T("nierdzewna, przez rurkę do oczka lutowniczego"))


def _dystans_j(q, s, l_s):
    """Bez niego krótka rurka drży na wietrze, a od odstępu zależy dopasowanie."""
    wysokosci = [l_s - 14.0] + ([l_s * 0.55] if l_s > 400 else [])
    for z in wysokosci:
        pol, h = q.r + q.moc.scianka(4.0), q.moc.dlugosc(6.0)
        bryla = b.blok((-pol, pol), (-s - pol, pol), (z - h, z + h))
        dziury = [b.walec(q.r, (0, y, z - h - 1), (0, y, z + h + 1)) for y in (0.0, -s)]
        dziury.append(b.walec(b.PILOT_2 / 2, (0, 0, z), (0, pol + 1, z)))
        q.druk("Dystans rurek J", b.scal([bryla], dziury, b.Z), T("odstęp osi {0:.1f} mm").format(s))
        q.dodaj("Wkręt 2 × 10", Part.Shape(), "sruba", T("blokuje dystans na rurce"))


# --- Karkas cewki 5/8 ----------------------------------------------------

def dodaj_karkas(q, r_z, r_k, r_w, katy_wkretow, kat_osi, kolnierz, dziury_szpilek):
    """Zastępuje docisk kołnierza: przykręca gniazdo, niesie cewkę i trzyma promiennik."""
    g, d_c, fi_c = q.gniazdo, q.p["drut_cewki"], q.p["fi_cewki"]
    fi_p = q.p["fi_promiennika"]
    indukcyjnosc, zwoje, skok = q.rodzina.cewka(q.p, q.w)
    if not 0.5 < zwoje < 40:
        raise ValueError(T("Cewka miałaby {0:.1f} zwoju. Zmień średnicę karkasu albo pochylenie przeciwwag.").format(zwoje))
    z1 = 5.0 + kolnierz
    z2 = z1 + zwoje * skok + 6.0
    gniazdo_gora = z2 + q.moc.dlugosc(38.0)
    r_c, r_g = fi_c / 2, max(fi_p / 2 + 5.0, fi_c / 2 + 3.0) + q.moc.scianka(0.0)
    styk = g.przepust / 2 + 1.0
    dodaj = [b.walec(r_z, (0, 0, 0), (0, 0, kolnierz)), b.walec(r_c, (0, 0, 3.0), (0, 0, z2 + 1)), b.walec(r_g, (0, 0, z2), (0, 0, gniazdo_gora))]
    if q.moc.zebra:
        dodaj += b.pletwy(r_g - 1.0, r_g + q.moc.zebro[0], q.moc.zebro[1], z2, gniazdo_gora, (45, 135, 225, 315), 2 * q.moc.zebro[0])
    r_wneki = min(styk, r_c - 2.5)
    dziury = [b.walec(styk, (0, 0, -1), (0, 0, 2.5)), b.walec(r_wneki, (0, 0, 2.0), (0, 0, z1 + 2)),
              b.walec((fi_p + q.p["luz"]) / 2, (0, 0, z2 + 6), (0, 0, gniazdo_gora + 1)),
              b.walec(d_c / 2 + 0.3, (0, 0, z1), (r_c + 5, 0, z1)),
              b.walec(b.PILOT_3 / 2, (0, 0, z2 + 14), (r_g + 1, 0, z2 + 14))]
    dziury += [b.walec(g.otwor / 2 + 1.3, (r_k * cos(radians(k)), r_k * sin(radians(k)), -1), (r_k * cos(radians(k)), r_k * sin(radians(k)), 2.0)) for k in kat_osi]
    dziury += [b.walec(b.PRZELOT_2 / 2, (r_w * cos(radians(k)), r_w * sin(radians(k)), -1), (r_w * cos(radians(k)), r_w * sin(radians(k)), kolnierz + 1)) for k in katy_wkretow] + dziury_szpilek
    q.druk("Karkas cewki", b.scal(dodaj, dziury, b.Z), T("PETG albo ASA, drukuj stojący; trzyma cewkę i promiennik"))
    q.dodaj("Cewka", _cewka(r_c + d_c / 2 + 0.15, d_c, zwoje, skok, z1), "metal",
            T("{0:.2f} µH: {1:.1f} zwoju drutu Ø {2:g} mm na średnicy {3:g} mm, długość {4:.0f} mm").format(indukcyjnosc, zwoje, d_c, fi_c, zwoje * skok))
    q.dodaj("Wkręt M3 × 10", b.walec(1.35, (fi_p / 2, 0, z2 + 14), (r_g + 3, 0, z2 + 14)).fuse(b.walec(2.7, (r_g + 3, 0, z2 + 14), (r_g + 5, 0, z2 + 14))), "sruba",
            T("dociska oczko górnego końca cewki do promiennika"))
    dol = z2 + 6.0
    q.dodaj("W • promiennik", b.walec(fi_p / 2, (0, 0, dol), (0, 0, q.w["l_W"])), "metal", T("Ø {0:g} mm, {1:.1f} mm; rurka albo pręt aluminiowy").format(fi_p, q.w["l_W"] - dol))
    q.dlugosc_promiennika = q.w["l_W"] - dol


def _cewka(r, d, zwoje, skok, z):
    """Łamana zamiast gładkiej śruby: do podglądu wystarczy, a liczy się od razu."""
    ile = max(8, round(16 * zwoje))
    katy = [2 * pi * zwoje * n / ile for n in range(ile + 1)]
    # Cięciwy wchodzą w karkas głębiej niż łuk, więc promień rośnie o strzałkę.
    r /= cos(pi * zwoje / ile)
    punkty = [(r * cos(k), r * sin(k), z + skok * zwoje * n / ile) for n, k in enumerate(katy)]
    return Part.makeCompound([b.walec(d / 2, p, c) for p, c in zip(punkty, punkty[1:])])


# --- QFH na ramionach ----------------------------------------------------

class _Ramiona:
    """Wspólne wymiary ramion. Drut leży na końcówce, więc ramię biegnie o `odsuniecie` niżej."""

    def __init__(self, q):
        self.q = q
        self.fi, self.rura = q.p["fi_ramienia"], q.p["maszt_fi"]
        self.pol_koncowki = self.fi / 2 + 2.95 + q.moc.scianka(0.0) / 2
        self.odsuniecie = q.d / 2 + self.pol_koncowki + 0.05
        self.r, self.petle = q.rodzina.wymiary(q.p, q.w)
        self.lustro = 1 if q.p["skretnosc"] == "RHCP" else -1
        self.moc = q.moc
        self.r_piasty = self.rura / 2 + self.moc.dlugosc(22.0)
        # Piasta rośnie tylko do drutu nad ramieniem i do szpary między piastami obu pętli.
        self.pol_piasty = max(self.fi / 2 + 2.5, min(self.fi / 2 + self.moc.scianka(2.5), self.pol_koncowki - 0.2, (self.petle[0][2] - self.petle[1][2]) / 4 - 0.5 - (3.0 if self.moc.sruby else 0.0)))
        self.r_otworu = (self.fi + q.p["luz"]) / 2

    def kierunek(self, kat):
        return cos(kat), self.lustro * sin(kat)

    def pret(self, kat, z, r1):
        """Ramię i jego końcówka."""
        (c, s), r2 = self.kierunek(kat), self.r - self.q.d / 2 - 10.5
        self.q.dodaj("Ramię", b.walec(self.fi / 2, (r1 * c, r1 * s, z), (r2 * c, r2 * s, z)), "nosnik",
                     T("pręt z laminatu lub drewna Ø {0:g} mm, {1:.1f} mm; nie metal").format(self.fi, r2 - r1), "izolator")
        self.q.druk("Końcówka ramienia", self._koncowka(kat, z), T("drut przywiąż opaską zaciskową 2,5 mm"))

    def _koncowka(self, kat, z):
        pol = self.pol_koncowki
        dlugosc = self.moc.dlugosc(18.0)
        # Łamana udająca łuk zbliża się do osi po obu stronach węzła, w którym drut dotyka końcówki.
        x2 = self.r - self.q.d / 2 - 0.2 - pol * tan(pi / 2 / self.q.rodzina.ZWOJ)
        bryla = b.srodkowy((x2 - 8 - dlugosc, x2), 0, 0, 2 * pol, 2 * pol)
        # Dwa otwory na opaski: pionowy trzyma drut leżący na wierzchu, poziomy drut biegnący po czole.
        opaski = [b.blok((x2 - 6, x2 - 3), (zn * (pol - 2.2) - 0.7, zn * (pol - 2.2) + 0.7), (-pol - 1, pol + 1)) for zn in (1, -1)]
        k = b.scal([bryla], [b.wzdluz_x(self.r_otworu, x2 - 9 - dlugosc, x2 - 8, 0, 0), *opaski])
        c, s = self.kierunek(kat)
        k.rotate(b.V(), b.Z, degrees(atan2(s, c)))
        k.translate(b.V(0, 0, z))
        return k

    def piasta(self, kat, z):
        """Dwa ramiona naprzeciw siebie, poza rurą, żeby w środku został przelot na kabel."""
        c, s = self.kierunek(kat)
        r1 = self.rura / 2 + 3.0
        dziury = [b.walec((self.rura + self.q.p["luz"]) / 2, (0, 0, z - 20), (0, 0, z + 20))]
        dziury += [b.walec(self.r_otworu, (zn * r1 * c, zn * r1 * s, z), (zn * (self.r_piasty + 1) * c, zn * (self.r_piasty + 1) * s, z)) for zn in (1, -1)]
        dziury += [b.walec(b.PILOT_2 / 2, (0, 0, z), (-zn * (self.r_piasty + 1) * s, zn * (self.r_piasty + 1) * c, z)) for zn in (1, -1)]
        gora, spod = z + self.pol_piasty, z - self.pol_piasty
        dodaj = [b.walec(self.r_piasty, (0, 0, spod), (0, 0, gora))]
        katy = [degrees(atan2(s, c)) + 45 + 90 * n for n in range(4)]
        # Kołnierz pod tarczą obejmuje rurę na dłuższym odcinku, a żebra go podpierają. Kończy się nad piastą drugiej pętli.
        r_k, h = self.rura / 2 + self.moc.scianka(3.0), min(self.moc.dlugosc(12.0), (self.petle[0][2] - self.petle[1][2]) / 2 - 2 * self.pol_piasty - 1.0)
        if self.moc.zebra and h > 3:
            dodaj += [b.walec(r_k, (0, 0, spod - h), (0, 0, spod + 1)), *b.pletwy(r_k - 1.0, self.r_piasty - 2.0, self.moc.zebro[1], spod + 0.5, spod - h, [k + 45 * n for k in katy for n in (0, 1)], h - 1.0)]
            dziury[0] = b.walec((self.rura + self.q.p["luz"]) / 2, (0, 0, z - 80), (0, 0, z + 20))
        if self.moc.sruby:
            r_s = self.rura / 2 + 11.0
            for k in katy:
                x, y = r_s * cos(radians(k)), r_s * sin(radians(k))
                dziury.append(b.walec(b.PRZELOT_3 / 2, (x, y, spod - 1), (x, y, gora + 1)))
                self.q.skrec(3, (x, y, gora), (x, y, spod))
        self.q.druk("Piasta ramion", b.scal(dodaj, dziury, b.Z), T("PETG albo ASA; nasuwana na rurę"))
        for _ in (1, 2):
            self.q.dodaj("Wkręt 2 × 10", Part.Shape(), "sruba", T("blokuje piastę na rurze"))
        for n in (0, 1):
            self.pret(kat + n * pi, z, r1)


def buduj_qfh(q):
    ramiona = _Ramiona(q)
    (_, kat_a, h_a), (_, kat_b, h_b) = ramiona.petle
    if (h_a - h_b) / 2 < 2 * ramiona.pol_piasty + 1:
        raise ValueError(T("Piasty obu pętli zachodzą na siebie. Wybierz cieńsze ramiona."))
    if q.kabel.srednica > ramiona.rura - 6:
        raise ValueError(T("Kabel nie zmieści się w rurze nośnej. Wybierz grubszą rurę."))
    q.dodaj_przewody()
    z_rury = _glowica_qfh(q, ramiona)
    for kat, h in ((kat_a, h_a), (kat_b, h_b)):
        # W połowie wysokości drut jest obrócony o 90°, a na dole o 180° względem góry; tam leży na ramieniu.
        ramiona.piasta(kat + pi / 2, -h / 2)
        ramiona.piasta(kat, -h - ramiona.odsuniecie)
    z_zlacza = -h_a - ramiona.odsuniecie - ramiona.pol_piasty - 70.0
    rura = b.walec(ramiona.rura / 2, (0, 0, z_zlacza - 250), (0, 0, z_rury)).cut(b.walec(ramiona.rura / 2 - 2, (0, 0, z_zlacza - 251), (0, 0, z_rury + 1)))
    q.dodaj("Rura nośna", rura, "nosnik", T("rura PVC Ø {0:g} mm, co najmniej {1:.0f} mm i zapas na mocowanie; nie metal").format(ramiona.rura, z_rury - z_zlacza + 60), "izolator")
    _kostka_zlacza(q, ramiona.rura / 2, z_zlacza)


def _glowica_qfh(q, a):
    """Górne cztery ramiona i suche miejsce na lutowanie. Zwraca wysokość końca rury."""
    moc = q.moc
    r_g, z_a = max(a.rura / 2 + 20.0, 36.0) + moc.scianka(0.0), -a.odsuniecie
    z_rury = z_a - a.fi / 2 - 3.0
    gora, r_komory = q.d / 2 + 5.0, 15.0
    spod, g_pokrywy = z_rury - moc.dlugosc(32.0), min(moc.grubosc(3.0), 4.0)
    bryla = [b.walec(r_g, (0, 0, spod), (0, 0, gora))]
    dziury = [b.walec((a.rura + q.p["luz"]) / 2, (0, 0, spod - 1), (0, 0, z_rury)), b.walec(r_komory, (0, 0, -q.d / 2 - 1.2), (0, 0, gora + 1)),
              b.walec(max(q.kabel.srednica / 2 + 0.6, 3.0), (0, 0, z_rury - 1), (0, 0, 1))]
    katy = [k + n * pi for _, k, _ in a.petle for n in (0, 1)]
    for k in katy:
        c, s = a.kierunek(k)
        dziury.append(b.walec(a.r_otworu, (r_komory * c, r_komory * s, z_a), ((r_g + 1) * c, (r_g + 1) * s, z_a)))
    for os in q.zasilany.osie:
        for poczatek, koniec in ((os[0], os[1]), (os[-1], os[-2])):
            dziury.append(_rowek_w_gore(poczatek, koniec, r_g + 2, q.r + 0.1, gora + 1))
    wkrety = [((r_g - 4.8) * cos(radians(k)), (r_g - 4.8) * sin(radians(k))) for k in (45, 135, 225, 315)]
    if moc.sruby:
        dziury += [b.walec(2.25, (x, y, spod - 1), (x, y, gora + 1)) for x, y in wkrety]
    else:
        dziury += [b.walec(b.PILOT_2 / 2, (x, y, gora - 8.5), (x, y, gora + 1)) for x, y in wkrety]
    if moc.zebra:
        bryla += b.pletwy(r_g - 1.0, r_g + moc.zebro[0], moc.zebro[1], z_a - a.fi, spod, [22.5 + 45 * n for n in range(8)], 2 * moc.zebro[0])
    dziury.append(b.walec(b.PILOT_2 / 2, (0, 0, z_rury - 18), (r_g + 1, 0, z_rury - 18)))
    q.druk("Głowica zasilania QFH", b.scal(bryla, dziury, b.Z), T("PETG albo ASA; nasuwana na koniec rury"))
    q.druk("Pokrywa głowicy", b.scal([b.walec(r_g, (0, 0, gora), (0, 0, gora + g_pokrywy))], [b.walec(2.25 if moc.sruby else b.PRZELOT_2 / 2, (x, y, gora - 1), (x, y, gora + 5)) for x, y in wkrety], b.Z), T("PETG albo ASA; brzeg uszczelnij silikonem"))
    for x, y in wkrety:
        if moc.sruby:
            q.skrec(4, (x, y, gora + g_pokrywy), (x, y, spod))
            continue
        w = b.wkret(0, 0, 0)
        w.rotate(b.V(), b.Y, -90)
        w.translate(b.V(x, y, gora + g_pokrywy))
        q.dodaj("Wkręt 2 × 10", w, "sruba", T("samogwintujący"))
    q.dodaj("Wkręt 2 × 10", Part.Shape(), "sruba", T("blokuje głowicę na rurze"))
    for k in katy:
        a.pret(k, z_a, r_komory + 0.5)
    return z_rury


def _rowek_w_gore(a, c, zasieg, r, gora):
    """Prosty kanał od punktu lutowania na zewnątrz, otwarty od góry."""
    dl = hypot(c[0] - a[0], c[1] - a[1])
    kanal = b.blok((-1, zasieg), (-r, r), (-r, gora))
    kanal.rotate(b.V(), b.Z, degrees(atan2(c[1] - a[1], c[0] - a[0])))
    kanal.translate(b.V(a[0], a[1], 0))
    return kanal if dl > 1 else kanal.copy()


def _kostka_zlacza(q, r, z):
    g = q.gniazdo
    if not g:
        q.dodaj_kabel([(0, 0, z - 240), (0, 0, -6)], T("50 Ω, w rurze aż do głowicy"))
        return
    sc = q.moc.scianka(5.0)
    pol_y, pol_z = max(g.obrys / 2 + 2, r + sc), q.moc.dlugosc(max(g.obrys / 2 + 2, 18.0))
    wneka = max(g.koncowka[1] + 12.0, 16.0)
    tyl = -(r + wneka + nosnik.TYL_SKRZYNKI)
    pol_w = min(pol_y - 4, r - 1)
    dziury = [b.walec(r + q.p["luz"] / 2, (0, 0, z - 40), (0, 0, z + 40)), b.blok((tyl + nosnik.TYL_SKRZYNKI, 0), (-pol_w, pol_w), (z - pol_z + 4, z + pol_z - 4)),
              *b.otwory_gniazda(g, tyl, 0, z, nosnik.TYL_SKRZYNKI), b.walec(b.PILOT_2 / 2, (0, 0, z), (r + sc + 1, 0, z))]
    q.druk("Kostka złącza", b.scal([b.blok((tyl, r + sc), (-pol_y, pol_y), (z - pol_z, z + pol_z))], dziury), T("PETG albo ASA; kabel wchodzi do rury przez otwór Ø 8 mm"))
    q.dodaj("Wkręt 2 × 10", Part.Shape(), "sruba", T("blokuje kostkę na rurze"))
    q.dodaj_gniazdo(tyl, 0, z, nosnik.TYL_SKRZYNKI)
    q.dodaj_kabel([(tyl + nosnik.TYL_SKRZYNKI + g.koncowka[1], 0, z), (0, 0, z), (0, 0, -6)], T("50 Ω, w rurze aż do głowicy; pod nią 5 koralików ferrytowych"))
