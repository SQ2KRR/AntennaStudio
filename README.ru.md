<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/GeneratorAnten.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Generator Anten"></p>

# Generator Anten (Генератор антенн) 13.0

[Polski](README.md) · [English](README.en.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · **Русский**

**Проектирование антенн: размеры, моделирование и детали для 3D-печати.**

Укажите частоту и тип антенны. Дополнение подберёт размеры, рассчитает параметры и построит модель с креплениями. Работает без интернета. Прежние названия — Antenna Studio и QFH Studio.

| Версия | Состояние | Требования | Лицензия |
|:---:|:---:|:---:|:---:|
| 13.0 | для испытаний | FreeCAD 1.0+ | [MIT](LICENSE) |

### [⬇ Скачать версию 13.0](https://github.com/SQ2KRR/GeneratorAnten/raw/main/wydania/GeneratorAnten-13.0.zip)

<table>
<tr>
<td width="33%" align="center"><img src="grafiki/prototyp/qfh-rtk-fix.webp" alt="Напечатанная антенна QFH с приёмником RTK"><br><sub>Напечатанная антенна QFH с приёмником RTK</sub></td>
<td width="33%" align="center"><img src="grafiki/prototyp/qfh-oslona-statyw-marmur.webp" alt="Антенна QFH в обтекателе на штативе, фон заменён"><br><sub>Антенна QFH в обтекателе на штативе, фон заменён</sub></td>
<td width="33%" align="center"><img src="QFHStudio/docs/obrazy/n5_zlozenie.png" alt="Сборочный чертёж"><br><sub>Сборочный чертёж</sub></td>
</tr>
</table>

## Возможности

- Диполь, петлевой вибратор, рамка, GP, 5/8 λ, J-pole, QFH, Delta Loop, квадрат, Уда — Яги, Moxon, LPDA, биквадрат, спиральные и Wi-Fi
- Формулы с источниками, подбор размеров и моделирование параметров
- Крепления к траверсе и мачте, разъёмы, коробки и кожухи
- Три уровня прочности и три способа усиления деталей, прочные изоляторы для проволочных антенн
- Полевая коробка питания с прокладкой из TPU для проволочного диполя и Delta Loop
- QFH RTK по размерам со штангенциркуля: четыре соединения каркаса с тарелкой, камера с уплотнением TPU, проект в файле JSON
- Сборочные чертежи и лист «Печать и покупка»
- Экспорт в STL, 3MF, STEP, PDF, SVG и CSV
- Простой и расширенный режим, описание каждого параметра и документация модели: сборочный чертёж с номерами деталей, разнесённый вид и разрез, в PDF или HTML

## Установка

**Через менеджер дополнений FreeCAD.** Удалите из папки `Mod` копию, установленную вручную. В настройках менеджера, в таблице **Custom repositories**, добавьте адрес `https://github.com/SQ2KRR/GeneratorAnten` и ветку `main`. Затем найдите дополнение в списке и установите его.

**Вручную из пакета:**

1. Скачайте архив и извлеките из него `QFHStudio/Instaluj.FCMacro`.
2. Запустите макрос в FreeCAD и укажите скачанный ZIP-файл.
3. Перезапустите FreeCAD и выберите верстак **Generator Anten (Генератор антенн)**.

## Первые шаги

1. На вкладке **Проект** выберите тип антенны, например **Классическая QFH, один кабель**, и введите диапазон и диаметр провода.
2. Нажмите **Построить антенну**. Проверьте результаты и окно **Теория и формулы**.
3. Сохраните детали в STL или 3MF, а сборочный чертёж и перечень деталей в PDF.
4. Соберите антенну по перечню и измерьте её. Пример с длинами проводов: [антенна QFH шаг за шагом (на польском)](dokumentacja/ANTENA_QFH_KROK_PO_KROKU.md).

## Перед использованием

- Радиочастотные параметры получены расчётом. Готовую антенну нужно измерить.
- Прочность деталей и изоляторов рассчитана. Перед подвесом антенны нагрузите их на земле.
- Прототип QFH получил RTK FIX, но его усиление и диаграмма направленности не измерены.
- Модели QFH RTK и Teren выпуска 12.0 проверены только в CAD. Их ещё никто не печатал и не измерял.
- Папка `QFHStudio` сохраняет старое имя, чтобы открывались прежние проекты.

## Документация

- [Антенна QFH шаг за шагом (на польском)](dokumentacja/ANTENA_QFH_KROK_PO_KROKU.md)
- [Как собрать базовую станцию RTK (на польском)](QFHStudio/docs/STACJA_BS.md)
- [QFH RTK и Teren: сборка (на польском)](QFHStudio/docs/RTK_TEREN.md)
- [Инструкция, PDF (на польском)](QFHStudio/docs/INSTRUKCJA.pdf)
- [Список антенн (на польском)](QFHStudio/README.md)
- [Отчёт об испытаниях (на польском)](QFHStudio/RAPORT_TESTOW.md)
- [Галерея базовой станции (на польском)](https://github.com/SQ2KRR/GeneratorPudelek/blob/main/grafiki/prototyp/bs/README.md)
- [История изменений (на польском)](QFHStudio/CHANGELOG.md)
- [Подробное описание (на польском)](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Сообщить об ошибке](https://github.com/SQ2KRR/GeneratorAnten/issues)

## Лицензия

Код и документация проекта: [MIT](LICENSE). Библиотеки и материалы других авторов сохраняют свои лицензии.

---

<p align="center"><a href="https://github.com/SQ2KRR">Все проекты</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Правила проектов (на польском)</a></p>
