# D&D Story-Projekt: Der Schattendämon

Kampagnen-Projekt für Dungeons & Dragons. Synchronisiert über GitHub
(https://github.com/ChrisKoller35/D-D-Story) zwischen mehreren PCs.

> Hinweis: Ordner- und Dateinamen verwenden `ae/oe/ue` statt Umlauten,
> damit die Synchronisation zwischen verschiedenen PCs garantiert
> fehlerfrei läuft. In den Texten selbst stehen normale Umlaute.

## Ordnerstruktur

- **Story/** – Die Geschichte
  - `Story-Gesamt.md` – Die komplette Story mit Verweisen, welcher Block in welchem Ordner liegt
  - **Erzaehler/** – Kapitel für den Spielleiter (dich), je mit 3–4 Szenarien
    - **Karten/** – Bildkarten zu den Kapiteln (Hirsefurt, Thalendor) zum Herzeigen am Tisch
  - **Spieler/** – Handouts und Elemente, die die Spieler bekommen/spielen (Fest-Flyer auch als Bild `Festflyer-Thalendor.png`)
- **Landkarte/** – Übersichtskarte des Landes Valdoren (`Landkarte-Valdoren.png`, Legende und Entfernungen in `Landkarte.md`)
- **NPC/** – alle Nichtspielercharaktere (außer den Arena-Figuren), pro NPC ein Ordner mit `Beschreibung.md` (Bilder folgen später); Hauptfiguren zusätzlich mit
  - **Stats/** und **Faehigkeiten/**
  - **Uebersicht.md** – alle NPCs auf einen Blick: Bild, dann ein paar Sätze
- **Feinde/** – Gegner der Hauptstory, pro Feind ein Ordner mit
  - **Stats/**, **Faehigkeiten/** und bei starken Gegnern **Ultimative-Faehigkeiten/**
- **Dungeon/** – Der Dungeon „Hammerfeste im Grauhorn"
  - **Feinde/** – Dungeon-Gegner, gleiche Struktur wie oben
- **Stadt/** – Die beiden Städte
  - **Thalendor/** – Stadt des Fests, eine große Stadt mit runder Altstadt in der Flussschleife (mit Unterordner **Orte/**); unter **Stadtplan/** die Beschreibung der ganzen Stadt `Thalendor-Stadtplan.md`, die Skizze von oben `Thalendor-Skizze-von-oben.png` und die anklickbare Karte `Thalendor-Karte-anklickbar.html`, beides neu erzeugen mit `Stadtplan/Werkzeug/thalendor_karte.py`
  - **Baldir/** – Stadt am Meer, in den Hang über der Sichelbucht gebaut (mit Unterordner **Orte/**); Skizze von oben `Baldir-Skizze-von-oben.png`, anklickbare Karte `Baldir-Karte-anklickbar.html`, beides neu erzeugen mit `Werkzeug/baldir-erzeugen.py`
- **Quests/** – Haupt- und Nebenquests
- **Belohnungen/** – Belohnungen; seltene Gegenstände je mit Unterordner **Effekte/**
  - **Spezialausruestung/** – Ausrüstung aus Baldir für den Dungeon (nur auf Nachfrage), gleiche Struktur
- **Spezial-Event/** – Verstecktes Bonus-Event, das nicht ins Fantasy-Setting passt (mit Absicht)
  - **Sci-Fi-Arena/** – Spiegelportal beim Zirkus, Arena auf dem Planeten Rubian 5; Unterordner **NPC/** und **Kaempfer/** (je **Stats/** und **Faehigkeiten/**)
- **Sessions/** – Protokolle der Spielabende
- **Ideen/** – Lose Ideen und unsortiertes Material

## Die Story in einem Satz

Die Helden, auf der Durchreise nach Süden einen Monat nach der
Schlacht am Rabenpass, feiern auf einem großen Fest in Thalendor, als ein Ritualist einen unbesiegbaren Dämon beschwört –
erst durch einen prophetischen Traum, einen Hinweis eines magischen
Wesens und Ausrüstung aus der Hammerfeste im Grauhorn bei Baldir
können sie ihn besiegen.

→ Vollständige Story: [Story/Story-Gesamt.md](Story/Story-Gesamt.md)
