"""Begrenzte ausführbare HSC-Quellblock-Mocks, kein CCU-Laufzeittest."""
import hashlib
import importlib.util
import re
from datetime import datetime, timezone
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "mock", "Tests/Skript3-Schalterfolg/test_schalterfolg.py")
mock = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mock)
SOURCE = mock.SOURCE


class Text(str):
    def __add__(self, value):
        return Text(str(self) + str(value))

    def __radd__(self, value):
        return Text(str(value) + str(self))

    def Split(self, sep):
        return [Text(x) for x in self.split(sep)]

    def StrValueByIndex(self, sep, index):
        values = self.split(sep)
        return Text(values[index] if index < len(values) else "")

    def Replace(self, old, new):
        return Text(self.replace(old, new))

    def Contains(self, value):
        return value in self

    def Find(self, value):
        return self.find(value)

    def Length(self):
        return len(self)

    def Substr(self, start, length=None):
        return Text(self[start:] if length is None else self[start:start+length])

    def ToInteger(self):
        return int(float(self or 0))

    def ToFloat(self):
        return float(self or 0)

    def ToUpper(self):
        return Text(self.upper())

    def ToTime(self):
        return Time(datetime.strptime(self, "%Y-%m-%d %H:%M:%S").replace(
            tzinfo=timezone.utc).timestamp())


class Time:
    def __init__(self, value):
        self.value = value

    def ToInteger(self):
        return int(self.value)

    def Format(self, fmt):
        return Text(datetime.fromtimestamp(self.value, timezone.utc).strftime(fmt))

    def __str__(self):
        return datetime.fromtimestamp(self.value, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def compile_hsc(block):
    """Begrenzte HSC-Teilmenge für Builder und die drei Schaltphasen übersetzen.

    continue bleibt in echten Python-Schleifen: ein geschützter Kanal darf
    weder weitere eigene Aktoren noch den abschließenden Raumstatus überspringen.
    """
    block = "\n".join(line.split("!//", 1)[0] for line in block.splitlines())
    tokens, current, quoted, escaped, depth = [], "", False, False, 0
    for char in block:
        if char == '"' and not escaped:
            quoted = not quoted
        if not quoted:
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
            if char in "{};" and depth == 0:
                if current.strip():
                    tokens.append(current.strip())
                if char != ";":
                    tokens.append(char)
                current = ""
                continue
        current += char
        escaped = char == "\\" and not escaped
    lines, indent = [], 0
    for token in tokens:
        if token == "}":
            indent -= 1
            continue
        if token == "{":
            indent += 1
            continue
        parts = re.split(r'("(?:\\.|[^"\\])*")', token)
        for i in range(0, len(parts), 2):
            part = parts[i].replace("&&", " and ").replace("||", " or ")
            part = re.sub(r"!(?!=)", "not ", part)
            part = re.sub(r"\b(true|false)\b", lambda m: m[0].title(), part)
            parts[i] = re.sub(r"\s*#\s*", " + ", part)
        token = "".join(parts)
        token = re.sub(r"(\w+)\.ToString\(1\)", r'format(\1, ".1f")', token)
        # Numerische Zeitpunkte und boolesche Werte sind im Mock Python-Werte.
        token = re.sub(r"\b(\w+)\.ToTime\(\)", r"Time(\1)", token)
        token = token.replace("istZustand.ToInteger()", "int(istZustand)")
        token = token.replace("SDFlag.ToFloat()", "float(SDFlag)")
        token = re.sub(r"^(real|boolean|string|integer|object|var)\s+", "", token)
        if re.fullmatch(r"\w+", token) and token not in ("else", "continue", "break"):
            token += " = None"
        if token.startswith("foreach("):
            name, values = token[8:-1].split(",", 1)
            # HSC foreach ohne Split iteriert standardmäßig über Tab-getrennte Einträge.
            if values.strip() == "RaumAktorenListe":
                values = 'RaumAktorenListe.Split("\\t")'
            token = f"for {name} in {values}:"
        elif token.startswith("elseif"):
            token = "elif " + token[6:] + ":"
        elif token.startswith("if"):
            token = "if " + token[2:] + ":"
        elif token.startswith("while"):
            token = "while " + token[5:] + ":"
        elif token == "else":
            token = "else:"
        token = re.sub(r'"(?:\\.|[^"\\])*"', lambda m: "Text(" + m[0] + ")", token)
        lines.append("    " * indent + token)
    return compile("\n".join(lines), "<Gemeinsame-Aktoren HSC-Mock>", "exec")


CANDIDATES = compile_hsc(SOURCE[SOURCE.index("string gsKandidaten ="):
                               SOURCE.index("!// Beginn aussere Schleife")])
FROST_READ = compile_hsc(SOURCE[SOURCE.index("object objFrostschutz="):
                                SOURCE.index("string AktAktor;")])
FROST_SWITCH = compile_hsc(SOURCE.split("!// HK4-Frostbedarf schalten", 1)[1].split(
    "!// Ende HK4-Frostbedarf schalten", 1)[0].split("\n", 1)[1])
PREPARATION = compile_hsc('string RVNListe = VarNamen.Replace("+", ";");' + SOURCE.split(
    'string RVNListe = VarNamen.Replace("+", ";");', 1)[1].split(
    "!// Hilfswerte für die direkte Prüfung", 1)[0])
NORMAL = compile_hsc('string RVNListeAn = "";\nstring SLEintrag;\n'
                    'foreach(SLEintrag,SListe.Split("#")){' + SOURCE.split(
    'foreach(SLEintrag,SListe.Split("#")){', 1)[1].split(
    "!// Ende äußere Schleife", 1)[0])
NORMAL_LOOKUP = compile_hsc('string RaumSchluessel = "\\t" # RVN # "#";'
    'iPos = RaumAktorenListe.Find(RaumSchluessel);'
    'AktorenListe = "";'
    'if (iPos>=0){iPos = iPos+RaumSchluessel.Length();' + SOURCE.split(
    '  iPos = iPos+RaumSchluessel.Length();', 1)[1].split(
    '  object objRVN = dom.GetObject(RVN);', 1)[0] + '}')
SWITCH = compile_hsc("foreach(testOnce, testLoop){\n" + SOURCE.split(
    "  !//Ausschalten (Status ==> 0)", 1)[1].split(
    "\n}\n!// Ende äußere Schleife", 1)[0] + "\n}")
FALLBACK = compile_hsc(SOURCE.split(
    "!// Schaltlistenprüfung", 1)[1].split("\n", 1)[1].split(
    "!// -----------------------------------------------------------------", 1)[0])
night = SOURCE.split("    if (aktuellerSchaltZustand!=1){", 1)[1].split(
    '\n  if(log){logObj.State("Ende Nachtabschaltung', 1)[0]
NIGHT = compile_hsc("foreach(testOnce, testLoop){\nif (aktuellerSchaltZustand!=1){"
                    + night.rsplit("}", 1)[0] + "\n}")
NIGHT_ROOMS = compile_hsc('string RaumEintrag;foreach(RaumEintrag,RaumAktorenListe){' + SOURCE.split(
    'foreach(RaumEintrag,RaumAktorenListe){', 1)[1].split(
    '\n  if(log){logObj.State("Ende Nachtabschaltung', 1)[0])


class Number(float):
    def ToInteger(self):
        return int(self)


class Point(mock.DP):
    def State(self, *args):
        value = super().State(*args)
        return Number(value) if isinstance(value, (int, float)) else value


class Channel(mock.Channel):
    def __init__(self, identity, point):
        super().__init__({"STATE": point, "SET_POINT_TEMPERATURE": point})
        self.identity = identity

    def ID(self):
        return self.identity


class System:
    def IsVar(self, name):
        return False


def entry(room, start=0, end=2000, sd=0):
    return Text(f"{room};s;e;{sd};{Time(start)};{Time(end)}")


class Scenario:
    def __init__(self, rooms=None, entries=None, now=1200, configured=None, requests=None):
        self.writes = []
        rooms = rooms or {"A": (1, "S", ["X"]), "B": (1, "S", ["X"])}
        objects = {}
        for name, (status, mode, actors) in rooms.items():
            objects[name] = Point(self.writes, name, Text(
                ";".join([str(status), mode, "SW", "20/12", "60", "0"] + actors)))
            for actor in actors:
                if actor and actor not in objects:
                    objects[actor] = Channel(len(objects) + 100,
                                              Point(self.writes, actor, 1))
        if "Alias" in objects and "X" in objects:
            objects["Alias"] = objects["X"]
        if requests is not None:
            objects["HK4-Frostschutz"] = Point([], "HK4-Frostschutz", Text(requests))
        self.dom = mock.Dom(objects)
        entries = entries if entries is not None else [entry("A", end=1200), entry("B")]
        self.env = dict(dom=self.dom, VarNamen=Text(";".join(rooms) if configured is None else configured),
                        SListe=Text("#".join(entries)), NOW=now,
                        Text=Text, Time=Time, int=int, float=float, testLoop=[0],
                        log=False, DEBUG=False, RVNListeAn=Text(""),
                        Flag_Hand_Temp=False, GTStandard=12, vrp=Text(""),
                        system=System(), AGFParamIP=Text("SET_POINT_TEMPERATURE"),
                         logObj=Point([], "Log", Text("")), WriteLine=lambda text: None)
        self.prepare()

    def prepare(self, now=None, entries=None):
        """Neuer Skriptlauf: eigene Aktorzuordnungen mit der Originalvorbereitung lesen."""
        if now is not None:
            self.env["NOW"] = now
        if entries is not None:
            self.env["SListe"] = Text("#".join(entries))
        exec(FROST_READ, self.env)
        exec(PREPARATION, self.env)
        exec(CANDIDATES, self.env)

    def records(self):
        return [record for record in self.env["RaumAktorenListe"].Split("\t") if record]

    def switch(self, name, row=None, night=False):
        rvi = self.dom.objects[name].State()
        mode = rvi.StrValueByIndex(";", 1)
        row = row or entry(name, end=1200)
        self.env.update(RVN=Text(name), RVI=rvi, HSFlag=mode,
                        aktuellerSchaltZustand=rvi.StrValueByIndex(";", 0).ToInteger(),
                        SLEintrag=row, SDFlag=row.StrValueByIndex(";", 3).ToFloat(),
                        EIN=row.StrValueByIndex(";", 4).ToTime().ToInteger(),
                        AUS=row.StrValueByIndex(";", 5).ToTime().ToInteger(),
                        Param=Text("SET_POINT_TEMPERATURE" if mode == "H" else "STATE"),
                        GT=12, RTemp=20, RaumLogName=Text(name))
        exec(NORMAL_LOOKUP, self.env)
        exec(NIGHT if night else SWITCH, self.env)

    def off(self):
        return [name for name, value in self.writes if value == 0]


class SharedTests(unittest.TestCase):
    def test_foreign_frost_protects_all_off_paths_before_status_switch(self):
        for path in ("normal", "night", "fallback"):
            for status in (0, 2):
                with self.subTest(path=path, status=status):
                    s = Scenario({"A": (0 if path == "night" else 1, "S", ["X", "Y"]),
                                  "B": (status, "HS", ["Sensor", "X"])},
                                 entries=[entry("A", end=1200)], requests="B")
                    self.assertEqual(s.env["FrostschutzGueltig"], ";B;")
                    if path == "fallback":
                        exec(FALLBACK, s.env)
                    else:
                        s.switch("A", night=path == "night")
                    self.assertNotIn("X", s.off())
                    self.assertIn("Y", s.off())
                    self.assertTrue(s.dom.objects["A"].State().startswith("0;"))
                    self.assertTrue(s.dom.objects["B"].State().startswith(str(status) + ";"))

    def test_frost_alias_channel_ids_and_invalid_requests(self):
        for other, protected in (("Alias", True), ("X11", False)):
            s = Scenario({"A": (1, "S", ["X"]), "B": (0, "HS", ["Sensor", other])},
                         entries=[entry("A", end=1200)], requests="B")
            if other == "Alias":
                original = s.dom.objects["X"]
                s.dom.objects["Alias"] = Channel(original.ID(), original.points["STATE"])
                self.assertIsNot(s.dom.objects["Alias"], original)
            s.switch("A")
            self.assertEqual(s.off(), [] if protected else ["X"])
        for mode, configured, request in (("H", "A;B", "B"), ("S", "A;B", "B"),
                                           ("V", "A;B", "B"), ("HS", "A", "B"),
                                           ("HS", "A;B", "BB")):
            s = Scenario({"A": (1, "S", ["X"]), "B": (0, mode, ["Sensor", "X"])},
                         entries=[entry("A", end=1200)], configured=configured, requests=request)
            s.switch("A")
            self.assertEqual(s.off(), ["X"])

    def test_full_prefixed_frost_names_are_exact_in_all_off_paths(self):
        for path in ("normal", "night", "fallback"):
            for request, protected in (("P-HKG-Raum-B", True), ("P-HKG-Raum-BB", False)):
                s = Scenario({"P-HKG-Raum-A": (0 if path == "night" else 1, "S", ["X"]),
                              "P-HKG-Raum-B": (0, "HS", ["Sensor", "Alias"])},
                             entries=[entry("P-HKG-Raum-A", end=1200)], requests=request)
                s.env["vrp"] = Text("P-")
                # Die HK4-Variable trägt denselben Präfix wie alle Systemvariablen.
                s.dom.objects["P-HK4-Frostschutz"] = s.dom.objects.pop("HK4-Frostschutz")
                s.prepare()
                if path == "fallback":
                    exec(FALLBACK, s.env)
                else:
                    s.switch("P-HKG-Raum-A", night=path == "night")
                self.assertEqual(s.off(), [] if protected else ["X"])

    def test_removed_foreign_frost_last_need_switches_off(self):
        s = Scenario({"A": (1, "S", ["X"]), "B": (0, "HS", ["Sensor", "X"])},
                     entries=[entry("A", end=1200)], requests="B")
        s.switch("A")
        self.assertEqual(s.off(), [])
        exec(FROST_SWITCH, s.env)
        self.assertTrue(s.dom.objects["B"].State().startswith("1;"))
        s.dom.objects["HK4-Frostschutz"].value = Text("")
        s.prepare()
        s.env["RVNListeAn"] = Text("")
        exec(FALLBACK, s.env)
        self.assertEqual(s.off(), ["X"])

    def test_normal_prepared_actor_hash_and_trailing_empty_fields(self):
        s = Scenario({"A": (1, "S", ["X#Relais", "", "Y", ""])},
                     entries=[entry("A", end=1200)])
        exec(NORMAL, s.env)
        self.assertEqual(s.off(), ["X#Relais", "Y"])
        self.assertEqual(s.env["AktorenListe"], "X#Relais;;Y;")

    def test_foreign_mode_live_in_full_normal_loop(self):
        for before, after, protected in (("S", "H", False), ("H", "S", True)):
            s = Scenario({"A": (1, "S", ["X"]), "B": (3, before, ["X"])})
            s.dom.objects["B"].value = Text(f"3;{after};SW;20/12;60;0;X")
            exec(NORMAL, s.env)
            self.assertEqual(s.off(), [] if protected else ["X"])

    def test_full_normal_trace_original_order_and_live_special_status(self):
        rows = [entry("A", end=1200), entry("B", start=1200, sd=-2),
                entry("C", end=1200), entry("B", start=1200, sd=-1),
                entry("D", end=1200)]
        s = Scenario({"A": (1, "S", ["X"]), "B": (0, "S", ["X"]),
                      "C": (1, "S", ["X", "Y"]),
                      "D": (1, "S", ["X", "Z"])}, entries=rows)
        messages = []
        s.env.update(DEBUG=True, log=True, WriteLine=messages.append)
        exec(NORMAL, s.env)
        actors = [(name, value) for name, value in s.writes if name in ("X", "Y", "Z")]
        self.assertEqual(actors, [("X", 0), ("X", 1), ("Y", 0),
                                  ("X", 0), ("X", 0), ("Z", 0)])
        self.assertEqual([message for message in messages if message.startswith("SLEintrag=")],
                         ["SLEintrag=" + row for row in rows])
        self.assertTrue(s.dom.objects["B"].State().startswith("2;"))
        self.assertTrue(any("Raum B benötigt Schaltaktor" in message for message in messages))
        # Sonder-AUS ignoriert fremden normalen Bedarf ausdrücklich.
        s = Scenario({"A": (0, "S", ["X"]), "B": (3, "S", ["X"])},
                     entries=[entry("A"), entry("B", start=1200, sd=-1)])
        exec(NORMAL, s.env)
        self.assertEqual([(name, value) for name, value in s.writes if name == "X"],
                         [("X", 1), ("X", 0)])

    def test_full_normal_missing_objects_partial_actors(self):
        for missing_dp in (False, True):
            s = Scenario({"A": (1, "S", ["X", "Y"])},
                         entries=[entry("A", end=1200), entry("Fehlt", end=1200)],
                         configured="A;Fehlt")
            if missing_dp:
                s.dom.objects["X"].points = {}
            else:
                del s.dom.objects["X"]
            s.prepare()
            self.assertEqual([record.StrValueByIndex("#", 0) for record in s.records()], ["A"])
            messages = []
            s.env.update(DEBUG=True, WriteLine=messages.append)
            exec(NORMAL, s.env)
            self.assertEqual(s.off(), ["Y"])
            self.assertTrue(any("Raumvariable Fehlt wurde nicht gefunden" in m for m in messages))

    def test_preparation_modes_empty_fields_and_exact_room_keys(self):
        s = Scenario({"Raum1": (1, "S", ["X", "", "Y"]),
                      "Raum11": (1, "HS", ["Sensor", "Z"]),
                      "H": (1, "H", ["Thermostat"]),
                      "V": (1, "V", ["Variable"]),
                      "Leer": (1, "S", []),
                      "HSLeer": (1, "HS", ["Sensor"])}, entries=[])
        expected = {"Raum1": "X;;Y", "Raum11": "Z", "H": "Thermostat",
                    "V": "Variable", "Leer": "", "HSLeer": "", "Fehlt": ""}
        actual = {record.StrValueByIndex("#", 0): record.StrValueByIndex("#", 1)
                  for record in s.records()}
        del expected["Fehlt"]
        self.assertEqual(actual, expected)
        # Leere Pflichtfelder und ein leerer HS-Sensor sind echte Feldtrenner.
        s.dom.objects["Raum1"].value = Text("1;S;;;;;X;;Y")
        s.dom.objects["Raum11"].value = Text("1;HS;;;;;;Z")
        exec(PREPARATION, s.env)
        self.assertEqual([record.StrValueByIndex("#", 1)
                          for record in s.records()][:2], ["X;;Y", "Z"])

    def test_preparation_dedup_and_missing_objects(self):
        s = Scenario(entries=[entry("A"), entry("A"), entry("B"), entry("Fehlt")],
                     configured="A+B;A;;Fehlt")
        self.assertEqual([record.StrValueByIndex("#", 0)
                          for record in s.records()], ["A", "B"])
        self.assertEqual(s.env["VarNamen"], "A+B;A;;Fehlt")

    def test_switch_list_only_room_skipped_but_foreign_shared_protection(self):
        for foreign_status in (1, 3):
            s = Scenario({"A": (1, "S", ["X", "Y"]),
                          "B": (foreign_status, "S", ["X"])}, configured="B")
            exec(NORMAL, s.env)
            self.assertEqual(s.off(), [])
            self.assertTrue(s.dom.objects["A"].State().startswith("1;"))
        # Auch ein fremder, nur in der Schaltliste vorhandener Raum schützt.
        s = Scenario(configured="A")
        exec(NORMAL, s.env)
        self.assertEqual(s.off(), [])

    def test_night_and_fallback_only_visit_configured_rooms(self):
        for path in (NIGHT_ROOMS, FALLBACK):
            s = Scenario({"A": (0 if path is NIGHT_ROOMS else 1, "S", ["Y"]),
                          "B": (0 if path is NIGHT_ROOMS else 1, "S", ["X"])},
                         entries=[entry("B", end=500)], configured="A+A;A")
            exec(path, s.env)
            self.assertNotIn("X", s.off())
            self.assertIn("Y", s.off())
            if path is NIGHT_ROOMS:
                self.assertEqual(s.off().count("Y"), 1)

    def test_own_assignment_prepared_foreign_assignment_live(self):
        s = Scenario()
        s.dom.objects["A"].value = Text("1;S;SW;20/12;60;0;Z")
        s.dom.objects["B"].value = Text("2;S;SW;20/12;60;0;X")
        s.switch("A")
        self.assertEqual(s.off(), ["X"])
        s = Scenario({"A": (1, "S", ["X"]), "B": (1, "S", ["Y"])})
        s.dom.objects["B"].value = Text("3;S;SW;20/12;60;0;X")
        s.switch("A")
        self.assertEqual(s.off(), [])

    def test_early_shared_end_multiple_runs_really_turns_relay_off(self):
        for second_end in (1200, 1250):
            for now in (1100, 1150):
                for reverse in (False, True):
                    with self.subTest(second_end=second_end, now=now, reverse=reverse):
                        rows = [entry("A", end=1200), entry("B", end=second_end)]
                        ordered = rows[::-1] if reverse else rows
                        s = Scenario(entries=ordered, now=now)
                        for run_now in (now, now+300):
                            s.prepare(now=run_now)
                            s.env["RVNListeAn"] = Text("")
                            for row in ordered:
                                s.switch(row.StrValueByIndex(";", 0), row)
                            exec(FALLBACK, s.env)
                        self.assertEqual(s.dom.objects["X"].points["STATE"].State(), 0)
                        self.assertTrue(s.dom.objects["A"].State().startswith("0;"))
                        self.assertTrue(s.dom.objects["B"].State().startswith("0;"))

    def test_later_overlap_still_protects_in_both_orders(self):
        for extra_room in ("A", "B"):
            for reverse in (False, True):
                rows = [entry("A", end=1200), entry("B", end=1250), entry(extra_room, end=2000)]
                ordered = rows[::-1] if reverse else rows
                s = Scenario(entries=ordered, now=1150)
                for run_now in (1150, 1450):
                    s.prepare(now=run_now)
                    s.env.update(RVNListeAn=Text(""))
                    for row in ordered:
                        s.switch(row.StrValueByIndex(";", 0), row)
                    exec(FALLBACK, s.env)
                    self.assertEqual(s.dom.objects["X"].points["STATE"].State(), 1)
                s.prepare(now=2000)
                s.env.update(RVNListeAn=Text(""))
                for row in ordered:
                    s.switch(row.StrValueByIndex(";", 0), row)
                exec(FALLBACK, s.env)
                self.assertEqual(s.dom.objects["X"].points["STATE"].State(), 0)

    def test_foreign_end_window_boundary_and_new_status_zero(self):
        for reverse in (False, True):
            for foreign_end, protected in ((1359, False), (1360, True), (1361, True)):
                # Mindestdauer separat erfüllen, damit diese Prüfung nur das AUS-Fenster trifft.
                rows = [entry("A", end=1200), entry("B", start=900, end=foreign_end)]
                s = Scenario(entries=rows[::-1] if reverse else rows)
                s.switch("A", rows[0])
                self.assertEqual(s.off(), [] if protected else ["X"])
            rows = [entry("A", end=1200), entry("B", start=1200, end=2000)]
            ordered = rows[::-1] if reverse else rows
            s = Scenario({"A": (1, "S", ["X"]), "B": (0, "S", ["X"])}, entries=ordered)
            for row in ordered:
                s.switch(row.StrValueByIndex(";", 0), row)
            self.assertEqual(s.off(), [])
            self.assertEqual(s.dom.objects["X"].points["STATE"].State(), 1)

    def test_overlap_orders_and_last_end(self):
        for reverse in (False, True):
            rows = [entry("A", end=1200), entry("B")]
            s = Scenario(entries=rows[::-1] if reverse else rows)
            for row in (rows[::-1] if reverse else rows):
                s.switch(row.StrValueByIndex(";", 0), row)
            self.assertEqual(s.off(), [])
            self.assertTrue(s.dom.objects["A"].State().startswith("0;"))
            s.prepare(now=2000)
            s.switch("B", rows[1])
            self.assertEqual(s.off(), ["X"])

    def test_subset_alias_channels_sensor_and_empty(self):
        for actors, expected in ((["Alias"], ["Y"]), (["Z"], ["X", "Y"]),
                                 (["X", "Z"], ["X", "Y"])):
            mode = "HS" if len(actors) == 2 else "S"
            s = Scenario({"A": (1, "S", ["X", "", "Y"]), "B": (1, mode, actors)})
            s.switch("A")
            self.assertEqual(s.off(), expected)

    def test_non_active_invalid_short_and_boundaries(self):
        for start, end in ((1201, 2200), (0, 1199), (0, 1200), (2000, 1000),
                           (1200, 1500), (1200, 1499)):
            s = Scenario(entries=[entry("A", end=1200), entry("B", start, end)])
            s.switch("A")
            self.assertEqual(s.off(), ["X"], (start, end))
        s = Scenario(entries=[entry("A", end=1200), entry("B", 1200, 1501)])
        s.switch("A")
        self.assertEqual(s.off(), [])
        for delta in (-159, 0, 159):
            s = Scenario(rooms={"A": (1, "S", ["X"])},
                         entries=[entry("A", end=1200)], now=1200+delta)
            s.switch("A")
            self.assertEqual(s.off(), ["X"])
        for delta in (-160, 160):
            s = Scenario(rooms={"A": (1, "S", ["X"])}, now=1200+delta)
            s.switch("A")
            self.assertEqual(s.off(), [])

    def test_different_channels_of_same_device_and_no_name_prefix_match(self):
        for other in ("Device:2", "Device:11"):
            s = Scenario({"A": (1, "S", ["Device:1"]), "B": (1, "S", [other])})
            self.assertNotEqual(s.dom.objects["Device:1"].ID(),
                                s.dom.objects[other].ID())
            s.switch("A")
            self.assertEqual(s.off(), ["Device:1"])

    def test_short_changed_status_one_is_also_cleaned_by_fallback(self):
        s = Scenario(entries=[entry("A", end=1200), entry("B", 1200, 1500)])
        s.switch("A")
        s.switch("B", entry("B", 1200, 1500))
        self.assertEqual(s.env["RVNListeAn"], "")
        exec(FALLBACK, s.env)
        self.assertEqual(s.off(), ["X"])
        self.assertTrue(s.dom.objects["B"].State().startswith("0;"))

    def test_status_live_and_special_flags(self):
        for status, sd, protected in ((2, 0, False), (3, -1, True),
                                      (0, 0, True), (1, -1, False), (1, -2, False),
                                      (1, -3, False), (1, -0.5, False)):
            s = Scenario({"A": (1, "S", ["X"]), "B": (status, "S", ["X"])},
                         entries=[entry("A", end=1200), entry("B", sd=sd)])
            s.switch("A")
            self.assertEqual(s.off(), [] if protected else ["X"])
        s = Scenario()
        s.dom.objects["B"].value = Text("2;S;SW;20/12;60;0;X")
        s.switch("A")
        self.assertEqual(s.off(), ["X"])
        # Konfigurierter Dauer-Ein-Raum schützt auch vollständig ohne eigenen Termin.
        s = Scenario({"A": (1, "S", ["X"]), "B": (3, "S", ["X"])},
                     entries=[entry("A", end=1200)])
        s.switch("A")
        self.assertEqual(s.off(), [])
        # Umgekehrt genügt ein normaler Termin trotz inzwischen fehlender Zuordnung.
        s = Scenario()
        s.env["VarNamen"] = Text("A")
        s.switch("A")
        self.assertEqual(s.off(), [])

    def test_night_fallback_and_h_v(self):
        s = Scenario({"A": (0, "S", ["X", "Y"]), "B": (1, "S", ["X"])})
        s.switch("A", night=True)
        self.assertEqual(s.off(), ["Y"])
        for rows in ([entry("B")], [entry("A", end=500), entry("B")]):
            s = Scenario(entries=rows)
            s.env["RVNListeAn"] = Text("B;")
            exec(FALLBACK, s.env)
            self.assertEqual(s.off(), [])
            self.assertTrue(s.dom.objects["A"].State().startswith("0;"))
        for mode in ("H", "V"):
            s = Scenario({"A": (1, mode, ["X"]), "B": (1, "S", ["X"])})
            if mode == "V":
                s.dom.objects["X"] = Point(s.writes, "X", 1)
                s.dom.objects["B"].value = Text("1;V;SW;20/12;60;0;X")
            s.switch("A")
            self.assertIn(("X", 12 if mode == "H" else 0), s.writes)

    def test_missing_actor_and_data_point_keep_single_actor_behavior(self):
        for missing_dp in (False, True):
            s = Scenario({"A": (1, "S", ["X", "Y"]), "B": (1, "S", ["Z"])})
            if missing_dp:
                s.dom.objects["X"].points = {}
            else:
                del s.dom.objects["X"]
            s.switch("A")
            self.assertEqual(s.off(), ["Y"])
            self.assertTrue(s.dom.objects["A"].State().startswith("0;"))

    def test_debug_and_log_channel_protection(self):
        for path in ("normal", "night", "fallback"):
            with self.subTest(path=path):
                s = Scenario()
                messages = []
                s.env.update(log=True, DEBUG=True, WriteLine=messages.append)
                if path == "night":
                    s.dom.objects["A"].value = Text("0;S;SW;20/12;60;0;X")
                    s.switch("A", night=True)
                elif path == "fallback":
                    s.env["RVNListeAn"] = Text("B;")
                    exec(FALLBACK, s.env)
                else:
                    s.switch("A")
                self.assertIn("Raum B benötigt Schaltaktor", messages[-1])
                self.assertIn("Raum B benötigt Schaltaktor", s.env["logObj"].State())
        s = Scenario({"P-HKG-Raum-A": (1, "S", ["X"]),
                      "P-HKG-Raum-B": (1, "S", ["X"])},
                     entries=[entry("P-HKG-Raum-A", end=1200), entry("P-HKG-Raum-B")])
        messages = []
        s.env.update(vrp=Text("P-"), DEBUG=True, WriteLine=messages.append)
        s.switch("P-HKG-Raum-A")
        self.assertIn("Raum B benötigt Schaltaktor", messages[-1])

    def test_special_block_unchanged(self):
        special = SOURCE.split("  !// Sonderbefehl: -1", 1)[1].split(
            "  !//Ausschalten (Status ==> 0)", 1)[0]
        # SHA256 des unveränderten Sonderblocks aus feat/heizkalender vor dem Fix.
        self.assertEqual(hashlib.sha256(special.encode()).hexdigest(),
                         "e8f1b321305bfa145424c4224b6742a9092efd568249c5e8d771d6221991a898")


if __name__ == "__main__":
    unittest.main()
