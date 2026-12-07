!// Raumparameter für den örtlichen Heizversuch ändern
!// Stand: 06.12.2026
!// TT:  2026-12-06 Faktoren von UG-Raum 2 und 3 sowie Vorheizzeit von UG-Raum 4 für den nächsten Heizversuch anpassen.
!//
!// Einmalig in der CCU-WebUI unter "Skript testen" ausführen.
!// UG-Raum 2: 570*2.8 -> 570*3.4
!// UG-Raum 3: 200*1.5 -> 200*1.9
!// UG-Raum 4: 670*3.2 -> 570*3.2
!// Status, Mindestvorlauf und alle übrigen Raumfelder bleiben erhalten.
!// Alle erwarteten Ausgangs- oder Zielwerte prüfen, bevor geschrieben wird.
!// Bereits geänderte Räume überspringen; wiederholte Ausführung ist möglich.
!// Die Ausgabe der bisherigen Werte für einen möglichen Rückwechsel aufheben.
!// Keine Aktorbefehle und keine neuen Systemvariablen.

object hkRaum2 = dom.GetObject("HKG-Raum-UG-Raum-2");
object hkRaum3 = dom.GetObject("HKG-Raum-UG-Raum-3-zum-Garten");
object hkRaum4 = dom.GetObject("HKG-Raum-UG-Raum-4");

if ((hkRaum2 && hkRaum3) && hkRaum4) {
  string hkAlt2 = hkRaum2.State();
  string hkAlt3 = hkRaum3.State();
  string hkAlt4 = hkRaum4.State();

  string hkParam2 = hkAlt2.StrValueByIndex(";",4);
  string hkParam3 = hkAlt3.StrValueByIndex(";",4);
  string hkParam4 = hkAlt4.StrValueByIndex(";",4);
  string hkBasis2 = hkParam2.StrValueByIndex("*",0) # "*" # hkParam2.StrValueByIndex("*",1);
  string hkBasis3 = hkParam3.StrValueByIndex("*",0) # "*" # hkParam3.StrValueByIndex("*",1);
  string hkBasis4 = hkParam4.StrValueByIndex("*",0) # "*" # hkParam4.StrValueByIndex("*",1);
  boolean hkGueltig2 = ((hkBasis2 == "570*2.8") || (hkBasis2 == "570*3.4"));
  boolean hkGueltig3 = ((hkBasis3 == "200*1.5") || (hkBasis3 == "200*1.9"));
  boolean hkGueltig4 = ((hkBasis4 == "670*3.2") || (hkBasis4 == "570*3.2"));

  string hkNeu2 = hkAlt2.Replace(";570*2.8;", ";570*3.4;");
  hkNeu2 = hkNeu2.Replace(";570*2.8*", ";570*3.4*");

  string hkNeu3 = hkAlt3.Replace(";200*1.5;", ";200*1.9;");
  hkNeu3 = hkNeu3.Replace(";200*1.5*", ";200*1.9*");

  string hkNeu4 = hkAlt4.Replace(";670*3.2;", ";570*3.2;");
  hkNeu4 = hkNeu4.Replace(";670*3.2*", ";570*3.2*");

  WriteLine("UG-Raum 2 bisher: " # hkAlt2);
  WriteLine("UG-Raum 3 bisher: " # hkAlt3);
  WriteLine("UG-Raum 4 bisher: " # hkAlt4);

  if (((!hkGueltig2) || (!hkGueltig3)) || (!hkGueltig4)) {
    WriteLine("Keine Änderung: Mindestens ein Raum hat unerwartete Vorheizparameter.");
  } else {
    if (hkNeu2 != hkAlt2) { hkRaum2.State(hkNeu2); }
    if (hkNeu3 != hkAlt3) { hkRaum3.State(hkNeu3); }
    if (hkNeu4 != hkAlt4) { hkRaum4.State(hkNeu4); }

    WriteLine("UG-Raum 2 jetzt: " # hkRaum2.State());
    WriteLine("UG-Raum 3 jetzt: " # hkRaum3.State());
    WriteLine("UG-Raum 4 jetzt: " # hkRaum4.State());
    WriteLine("Raumparameter gesetzt; bereits passende Werte unverändert gelassen.");
  }
} else {
  WriteLine("Keine Änderung: Mindestens eine Raumvariable fehlt.");
}
