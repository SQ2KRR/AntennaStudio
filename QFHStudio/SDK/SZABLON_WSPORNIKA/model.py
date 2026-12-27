"""Najprostszy niezależny moduł API 1."""
import Part

def buduj(p):
    promien = p['otwor'] / 2
    wysokosc = p['dlugosc']
    zewnetrzny = Part.makeCylinder(promien + p['scianka'], wysokosc)
    otwor = Part.makeCylinder(promien, wysokosc)
    return [('Dystans', zewnetrzny.cut(otwor), True)], [f'Tuleja o długości {wysokosc:g} mm']
