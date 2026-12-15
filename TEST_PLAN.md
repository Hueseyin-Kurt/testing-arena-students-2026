# Testplan – Weather Utilities

Grundlage: `SPECIFICATION.md`. Pro Funktion sind die Fälle nach Testklassen sortiert.
In der Spalte „Warum?“ steht, welchen möglichen Fehler der Test aufdecken soll.

---

## `parse_time(time_text)`

| Klasse | Eingabe | Erwartet | Warum? |
|---|---|---|---|
| Normal | `"14:21"` | `861` | Beispiel aus der Spezifikation |
| Normal | `"1:00"` | `60` | Stunden werden mit 60 multipliziert, nicht Minuten |
| Normal | `"0:01"` | `1` | Stunden und Minuten nicht vertauscht |
| Führende Nullen | `"9:05"`, `"09:05"`, `"9:5"` | jeweils `545` | alle drei Schreibweisen sind laut Vertrag gültig |
| Grenzwert | `"00:00"`, `"0:0"` | `0` | kleinster gültiger Wert |
| Grenzwert | `"23:59"` | `1439` | größter gültiger Wert |
| Grenzwert | `"23:00"`, `"0:59"` | `1380`, `59` | Stunde bzw. Minute einzeln am Rand |
| Ungültig (Wert) | `"24:00"` | `ValueError` | Stunde knapp zu groß (`<` vs. `<=`) |
| Ungültig (Wert) | `"12:60"` | `ValueError` | Minute knapp zu groß |
| Ungültig (Wert) | `"-1:30"`, `"12:-1"` | `ValueError` | negative Werte |
| Ungültig (Format) | `"1230"`, `""` | `ValueError` | kein Doppelpunkt |
| Ungültig (Format) | `"12:30:00"`, `"12::30"` | `ValueError` | mehr als ein Doppelpunkt |
| Ungültig (Format) | `":30"`, `"12:"` | `ValueError` | ein Bestandteil leer |
| Ungültig (Format) | `"ab:cd"`, `"12:3a"`, `"12.5:30"` | `ValueError` | nicht numerisch |

---

## `parse_measurement(line)`

| Klasse | Eingabe | Erwartet | Warum? |
|---|---|---|---|
| Normal | `"Köln;14:21;21.7"` | `("Köln", 861, 21.7)` | Beispiel aus der Spezifikation; Ergebnis ist ein Tupel |
| Normal | `"Bad Honnef;8:00;10.0"` | `("Bad Honnef", 480, 10.0)` | Leerzeichen *innerhalb* des Namens bleiben erhalten |
| Whitespace | `" Köln ; 14:21 ; 21.7 "` | `("Köln", 861, 21.7)` | alle drei Felder werden gestrippt |
| Typ | `"Köln;14:21;20"` | Temperatur ist `float` (`20.0`) | Umwandlung mit `float(...)`, nicht `int` |
| Sonderfall | `"Köln;14:21;-3.5"` | `-3.5` | negative Temperaturen |
| Sonderfall | `"Köln;14:21;-100"`, `"Köln;14:21;70"` | wird akzeptiert | keine Plausibilitätsprüfung |
| Ungültig (Felder) | `"Köln;14:21"` | `ValueError` | zu wenige Felder |
| Ungültig (Felder) | `"Köln;14:21;21.7;x"`, `"Köln;14:21;21.7;"` | `ValueError` | zu viele Felder |
| Ungültig (Felder) | `""` | `ValueError` | leere Zeile |
| Ungültig (Stadt) | `";14:21;21.7"`, `"   ;14:21;21.7"` | `ValueError` | Stadt leer bzw. nur Leerzeichen |
| Ungültig (Zeit) | `"Köln;24:00;21.7"`, `"Köln;1421;21.7"` | `ValueError` | Regeln von `parse_time` gelten |
| Ungültig (Temp.) | `"Köln;14:21;abc"`, `"Köln;14:21;"` | `ValueError` | keine Zahl / leer |
| Ungültig (Temp.) | `"Köln;14:21;21,7"` | `ValueError` | deutsches Komma ist für `float` ungültig |
| Ungültig (Typ) | `None`, `123`, `["Köln", "14:21", "21.7"]` | `ValueError` | Vertrag verlangt `ValueError`, **nicht** `TypeError`/`AttributeError` |

---

## `filter_by_temperature(measurements, lower, upper)`

Testdaten z. B.: `[("A", 60, 10.0), ("B", 120, 15.0), ("C", 180, 20.0), ("D", 240, 25.0)]`

| Klasse | Fall | Erwartet | Warum? |
|---|---|---|---|
| Normal | `lower=12, upper=22` | `B`, `C` | gewöhnlicher Bereich |
| Grenzwert | `lower=15.0, upper=20.0` | `B` **und** `C` | Grenzen sind inklusiv (`<` statt `<=`) |
| Grenzwert | `lower=15.1, upper=19.9` | nur das, was echt dazwischen liegt | knapp außerhalb wird ausgeschlossen |
| Grenzwert | `lower == upper == 15.0` | nur `B` | gleiche Grenzen sind erlaubt, kein Fehler |
| Sonderfall | leere Liste | `[]` | kein Absturz |
| Sonderfall | kein Treffer | `[]` | |
| Sonderfall | negative Temperaturen, z. B. `lower=-10, upper=-5` | passende Messungen | |
| Reihenfolge | Eingabe *unsortiert* nach Temperatur | Ergebnis in Eingabereihenfolge | kein Sortieren |
| Duplikate | dieselbe Messung zweimal in der Liste | erscheint zweimal | keine Umwandlung in `set` |
| Ungültig | `lower=20, upper=10` | `ValueError` | `lower > upper` |
| Seiteneffekt | Kopie vor dem Aufruf mit Liste danach vergleichen | unverändert | Eingabe darf nicht verändert werden |
| Neue Liste | alle Messungen passen | `result == data` und `result is not data` | Ergebnis ist eine neue Liste |

---

## `average_temperature(measurements, city)`

| Klasse | Fall | Erwartet | Warum? |
|---|---|---|---|
| Normal | nur Messungen einer Stadt | Mittelwert (mit `pytest.approx`) | |
| Normal | eine einzige Messung | genau diese Temperatur | |
| Gemischt | mehrere Städte, z. B. Köln 10 & 20, Bonn 100 | Köln → `15.0` | nur passende Messungen zählen, auch beim **Teilen** |
| Gemischt | Stadt nicht am Anfang der Liste | korrekter Mittelwert | kein Abbruch nach dem ersten Treffer |
| Exakter Vergleich | `"Köln"` und `"Köln-Deutz"` in den Daten, Abfrage `"Köln"` | nur `"Köln"` zählt | kein `startswith`/`in` |
| Case-sensitive | nur `"Köln"` vorhanden, Abfrage `"köln"` | `ValueError` | keine `lower()`-Normalisierung |
| Case-sensitive | `"Köln"` und `"köln"` mit verschiedenen Werten | jeweils eigener Mittelwert | |
| Sonderfall | negative Temperaturen | korrekter Mittelwert | |
| Ungültig | Stadt kommt nicht vor | `ValueError` | |
| Ungültig | leere Liste | `ValueError` | nicht `ZeroDivisionError` |
| Seiteneffekt | Kopie vorher/nachher vergleichen | unverändert | |

---

## `hottest_measurement(measurements)`

| Klasse | Fall | Erwartet | Warum? |
|---|---|---|---|
| Normal | Maximum am Anfang / in der Mitte / am Ende | jeweils diese Messung | Schleife startet nicht falsch bzw. hört nicht zu früh auf |
| Normal | nur eine Messung | diese Messung | |
| Sonderfall | **alle Temperaturen negativ** | die am wenigsten kalte | Startwert `0` statt erste Messung |
| Gleichstand | gleiche Maximaltemperatur, die **spätere** Listenposition hat die **frühere** Uhrzeit | die mit der früheren Uhrzeit | Uhrzeit entscheidet, nicht Listenposition |
| Gleichstand | gleiche Maximaltemperatur, frühere Uhrzeit steht vorne | die vordere | |
| Gleichstand | gleiche Temperatur **und** gleiche Uhrzeit, verschiedene Städte (`"A"`, `"B"`) | die zuerst vorkommende (`"A"`) | `>` vs. `>=` |
| Gleichstand | eine *nicht maximale* Messung hat eine frühere Uhrzeit | trotzdem die heißeste | Uhrzeit nur bei Gleichstand relevant |
| Typ | Eingabe als Tupel statt Liste | funktioniert | „Sequenz“ |
| Ungültig | leere Liste | `ValueError` | nicht `IndexError` |
| Seiteneffekt | Kopie vorher/nachher vergleichen | unverändert | kein `sort()` auf der Eingabe |

---

## Allgemeine Hinweise zur Umsetzung

- Fehler mit `pytest.raises(ValueError)` prüfen, damit ein anderer Fehlertyp den Test nicht besteht.
- Viele ähnliche Eingaben mit `@pytest.mark.parametrize` zusammenfassen.
- Float-Ergebnisse mit `pytest.approx(...)` vergleichen.
- Seiteneffekte prüfen: `original = list(data)` vor dem Aufruf, danach `assert data == original`.
