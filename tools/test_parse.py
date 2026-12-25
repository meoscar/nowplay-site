import sys, pathlib, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from parse_title import split_raw, artists_of, orientation, names_station, stuck_titles


class P(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(split_raw("Metallica - Master Of Puppets"), ("Metallica", "Master Of Puppets", "dash"))

    def test_tilde(self):
        self.assertEqual(split_raw("BJORK~CRYSTALLINE [RADIO EDIT]~BIOPHILIA~2011~~226~2026-12-22T03:01:41")[:2],
                         ("BJORK", "CRYSTALLINE [RADIO EDIT]"))

    def test_text_attr(self):
        self.assertEqual(split_raw('Wham! - text="Last Christmas" song_spot="M" MediaBaseId="1"')[:2], ("Wham!", "Last Christmas"))

    def test_junk_is_dropped(self):
        for j in ("-", "Radio 105", "Advert: - Live365 - Advertisement", "PBS 106.7FM - Join today! | pbsfm.org.au", "RMF FM - FAKTY"[:0] or "x"):
            self.assertIsNone(split_raw(j), j)

    def test_prefix(self):
        self.assertEqual(split_raw("Schlagernacht :: Isabel Varell - Ich Mag Das")[:2], ("Isabel Varell", "Ich Mag Das"))
        self.assertEqual(split_raw("/ Gracie Abrams - That's So True")[:2], ("Gracie Abrams", "That's So True"))

    def test_credits(self):
        self.assertEqual(artists_of("Cody Johnson, Luke Combs"), ["Cody Johnson", "Luke Combs"])
        self.assertEqual(artists_of("Elvis Costello & the Attractions"), ["Elvis Costello & the Attractions"])

    def test_station_name_is_not_an_artist(self):
        self.assertTrue(names_station("RMF FM", "RMF FM"))
        self.assertFalse(names_station("Queen", "RMF FM"))

    def test_feat_parenthesis(self):
        self.assertEqual(artists_of("Without A Fight (feat. Demi Lovato)"), ["Without A Fight", "Demi Lovato"])
        self.assertEqual(artists_of("Traditional, Catrin Finch"), ["Catrin Finch"])

    def test_sponsors_and_placeholders_are_not_artists(self):
        for bad in ("Adwtag_60000", "Unknown Artist", "Unknown  Japan", "Artist", "2814", "2023 Udine Far East Film Festival", "大華建設", "首馥廣告有限公司"):
            self.assertEqual(artists_of(bad), [], bad)
        self.assertEqual(artists_of("Ken  Sekiguchi"), ["Ken Sekiguchi"])
        self.assertEqual(artists_of("x" * 80), [])

    def test_a_line_repeated_all_day_is_not_a_song(self):
        day = ["Airtime"] * 20 + ["Queen - Bicycle Race", "Abba - Waterloo"]
        self.assertEqual(stuck_titles(day), {"Airtime"})
        self.assertEqual(stuck_titles(["A - B"] * 5 + ["C - D"] * 5), set())

    def test_orientation(self):
        right = ["Somebody loves me - BUD POWELL", "Round Midnight - BUD POWELL", "Blue Monk - THELONIOUS MONK", "Epistrophy - THELONIOUS MONK", "Misterioso - THELONIOUS MONK"]
        self.assertEqual(orientation(right), "right")
        self.assertEqual(orientation(["Abba - Waterloo", "Abba - Fernando", "Queen - Bicycle Race"]), "left")


unittest.main()
