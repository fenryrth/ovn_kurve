# Ovnindstillings-script

Et lille Python-script til at oprette ovnkurver til den lille ovn i HeySpace.

Scriptet understøtter:

- **Forskudt start** i timer.
- **Flere temperaturtrin** med rampetid, sluttemperatur og holdetid.
- **Opvarmning og nedkøling** med en altid positiv ramp-rate.
- **Valgfri afkøling før støbning** med fast ramp-rate på 100 °C/time.
- **Kontrolvisning før filen gemmes**.

Ovnprogrammet accepterer kun hele tal. Scriptet afrunder derfor ramp-rates og tider i minutter til nærmeste hele tal. Temperaturer indtastes som hele grader.

## Krav

- Python 3.10 eller nyere.
- Ingen eksterne Python-pakker.

## Kom hurtigt i gang

1. Klon eller download projektet.
2. Åbn en terminal i projektmappen.
3. Kør:

   ```sh
   python ovn_script.py
   ```

4. Følg spørgsmålene i terminalen.
5. Kontrollér den samlede ovnkurve.
6. Bekræft, at kurven skal gemmes.
7. Angiv et filnavn **uden punktum og uden extension**.

Timer kan indtastes med både dansk decimalkomma og punktum, eksempelvis `1,5` eller `1.5`.

## Filformat

Hver sektion skrives som tre linjer:

```text
Ramp-rate i °C/time
Sluttemperatur i °C
Holdetid i minutter
```

Alle tre linjer indeholder hele tal.

### Forskudt start

Forskudt start skrives som:

```text
9999
3
<Forskudt start i minutter>
```

### Afkøling før støbning

Den valgfri afsluttende afkøling bruger en fast, positiv ramp-rate på 100 °C/time:

```text
100
<Afkølingstemperatur>
<Holdetid i minutter>
```

## Eksempel

En session kan se sådan ud:

```text
Hvor lang tid (i timer) for forskudt start? (0 = ingen): 2
Indtast starttemperatur. Den temperatur som omgiver ovnen inden start (°C): 20
Hvor mange steps vil du indtaste? 2

--- Step 1 ---
Hvor lang tid (i timer) til at nå temperaturen? 2
Hvad er sluttemperaturen (°C)? 150
Hvor lang holdetid (i timer) ved denne temperatur? 1

--- Step 2 ---
Hvor lang tid (i timer) til at nå temperaturen? 1
Hvad er sluttemperaturen (°C)? 80
Hvor lang holdetid (i timer) ved denne temperatur? 0,5

Skal der være afkøling før støbning? (ja/nej): nej
```

Det andet trin er en nedkøling fra 150 °C til 80 °C. Ramp-raten beregnes som et positivt tal, så outputtet indeholder `70` og ikke `-70`.

Filoutputtet bliver:

```text
9999
3
120
65
150
60
70
80
30
```

Filen gemmes uden filendelse, eksempelvis som `min_ovnstyring`.

## Validering og sikkerhed

Scriptet:

- afviser ugyldige tal og spørger igen,
- afviser negative tider,
- kræver mindst ét temperaturtrin,
- advarer før en eksisterende fil overskrives,
- afviser filnavne med extension eller mappesti,
- viser hele kurven, før den kan gemmes.

Kontrollér altid den genererede kurve på ovnens display, før ovnen startes.

## Tests

Kør testene med:

```sh
python -m unittest discover -s tests -v
```

## Licens

Projektet er udgivet under CC0 1.0 Universal.
