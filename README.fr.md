<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/GeneratorAnten.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Generator Anten"></p>

# Generator Anten (Générateur d'antennes) 13.0

[Polski](README.md) · [English](README.en.md) · [Deutsch](README.de.md) · **Français** · [Русский](README.ru.md)

**Conception d'antennes : cotes, simulation et pièces à imprimer en 3D.**

Indiquez une fréquence et un type d'antenne. L'extension calcule les cotes et les performances, puis construit le modèle avec ses fixations. Elle fonctionne hors ligne. Elle s'appelait auparavant Antenna Studio et QFH Studio.

| Version | État | Prérequis | Licence |
|:---:|:---:|:---:|:---:|
| 13.0 | pour essais | FreeCAD 1.0+ | [MIT](LICENSE) |

### [⬇ Télécharger la version 13.0](https://github.com/SQ2KRR/GeneratorAnten/raw/main/wydania/GeneratorAnten-13.0.zip)

<table>
<tr>
<td width="33%" align="center"><img src="grafiki/prototyp/qfh-rtk-fix.webp" alt="Antenne QFH imprimée avec récepteur RTK"><br><sub>Antenne QFH imprimée avec récepteur RTK</sub></td>
<td width="33%" align="center"><img src="grafiki/prototyp/qfh-oslona-statyw-marmur.webp" alt="Antenne QFH sous son radôme, sur trépied, arrière-plan remplacé"><br><sub>Antenne QFH sous son radôme, sur trépied, arrière-plan remplacé</sub></td>
<td width="33%" align="center"><img src="QFHStudio/docs/obrazy/n5_zlozenie.png" alt="Plan d'assemblage"><br><sub>Plan d'assemblage</sub></td>
</tr>
</table>

## Fonctions

- Dipôle, dipôle replié, boucle, GP, 5/8 λ, J-pole, QFH, Delta Loop, quad, Yagi, Moxon, LPDA, biquad, hélice et Wi-Fi
- Formules avec leurs sources, dimensionnement et simulation des performances
- Fixations pour boom et mât, connecteurs, boîtes de jonction et capots
- Trois niveaux de résistance et trois styles de renfort pour les pièces, isolateurs solides pour antennes filaires
- Boîtier d'alimentation robuste à joint TPU pour dipôles filaires et Delta Loops
- QFH RTK d'après des cotes prises au pied à coulisse : quatre liaisons cadre-plaque, chambre à joint TPU, projet enregistré en JSON
- Plans d'assemblage et fiche « Imprimer et acheter »
- Export STL, 3MF, STEP, PDF, SVG et CSV
- Mode simple et mode avancé, une description de chaque réglage et la documentation du modèle : plan d'assemblage avec numéros de pièces, vue éclatée et coupe, enregistrés en PDF ou HTML

## Installation

**Depuis le gestionnaire d'extensions de FreeCAD.** Supprimez du dossier `Mod` toute copie installée à la main. Dans les réglages du gestionnaire, sous **Custom repositories**, ajoutez l'adresse `https://github.com/SQ2KRR/GeneratorAnten` et la branche `main`. Trouvez ensuite l'extension dans la liste et installez-la.

**À la main depuis le paquet :**

1. Téléchargez le paquet et extrayez-en `QFHStudio/Instaluj.FCMacro`.
2. Lancez la macro dans FreeCAD et choisissez le fichier ZIP téléchargé.
3. Redémarrez FreeCAD et choisissez l'atelier **Generator Anten (Antenna Generator)**.

## Premiers pas

1. Dans l'onglet **Design**, choisissez un type d'antenne, par exemple **Classic QFH, one cable**, puis saisissez la bande et le diamètre du fil.
2. Cliquez sur **Build antenna**. Vérifiez les résultats et la fenêtre **Theory and formulas**.
3. Enregistrez les pièces en STL ou 3MF, le plan d'assemblage et la liste de pièces en PDF.
4. Construisez l'antenne d'après la liste, puis mesurez-la. Un exemple avec longueurs de fil : [antenne QFH pas à pas (en polonais)](dokumentacja/ANTENA_QFH_KROK_PO_KROKU.md).

## Avant l'utilisation

- Les résultats RF viennent d'un modèle de calcul. L'antenne terminée doit être mesurée.
- La résistance des pièces et des isolateurs est calculée. Mettez-les en charge au sol avant de suspendre l'antenne.
- Le prototype QFH a atteint RTK FIX, mais son gain et son diagramme de rayonnement n'ont pas été mesurés.
- Les modèles RTK et Teren QFH de la version 12.0 n'ont été vérifiés qu'en CAO. Personne ne les a encore imprimés ni mesurés.
- Le dossier `QFHStudio` garde son ancien nom pour que les projets antérieurs s'ouvrent toujours.
- L'interface de cette version existe en anglais, polonais et russe. Une interface française est prévue ; en attendant, cette page donne les noms anglais des boutons.

## Documentation

- [Antenne QFH pas à pas (en polonais)](dokumentacja/ANTENA_QFH_KROK_PO_KROKU.md)
- [Construire la station de base RTK (en polonais)](QFHStudio/docs/STACJA_BS.md)
- [RTK et Teren QFH : assemblage (en polonais)](QFHStudio/docs/RTK_TEREN.md)
- [Manuel d'utilisation, PDF (en polonais)](QFHStudio/docs/INSTRUKCJA.pdf)
- [Liste des antennes (en polonais)](QFHStudio/README.md)
- [Rapport d'essais (en polonais)](QFHStudio/RAPORT_TESTOW.md)
- [Galerie de la station de base (en polonais)](https://github.com/SQ2KRR/GeneratorPudelek/blob/main/grafiki/prototyp/bs/README.md)
- [Historique des versions (en polonais)](QFHStudio/CHANGELOG.md)
- [Description détaillée (en polonais)](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Signaler un problème](https://github.com/SQ2KRR/GeneratorAnten/issues)

## Licence

Code et documentation du projet : [MIT](LICENSE). Les bibliothèques et éléments d'autres auteurs gardent leurs propres licences.

---

<p align="center"><a href="https://github.com/SQ2KRR">Tous les projets</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Norme des projets (en polonais)</a></p>
