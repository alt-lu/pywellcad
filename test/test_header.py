import unittest
import pathlib

import pywintypes

import wellcad.com
from ._sample_path import SamplePath


class TestHeader(unittest.TestCase, SamplePath):
    @classmethod
    def setUpClass(cls):
        cls.app = wellcad.com.Application()
        cls.sample_path = cls._find_sample_path()
        cls.borehole = cls.app.open_borehole(str(cls.sample_path / "Classic Sample.wcl"))
        cls.header = cls.borehole.header
        cls.sample_path = cls._find_sample_path()
        cls.fixture_path = pathlib.Path(__file__).parent / "fixtures"
        cls.header_name = str(cls.fixture_path / "Default.wch")
        cls.trailer_name = str(cls.fixture_path / "API default.wch")

    @classmethod
    def tearDownClass(cls):
        cls.app.quit(False)

    def test_nb_of_items(self):
        self.assertGreater(self.header.nb_of_items, 0)

    def test_get_wrong_item_text(self):
        self.assertEqual(self.header.get_item_text("wrong name"), '')

    def test_get_item_text(self):
        self.assertEqual(self.header.get_item_text("COMPANY"), 'Advanced Logic Technology')

    def test_case_get_item_text(self):
        self.assertEqual(self.header.get_item_text("company"), '')

    def test_set_item_text(self):
        self.header.set_item_text("COMPANY", "ALT")

    def test_get_wrong_item_name(self):
        self.assertEqual(self.header.item_name(-1), '')

    def test_get_item_name(self):
        self.assertEqual(self.header.item_name(5), 'email')

    def test_allow_export_header(self):
        self.header.allow_export_header(0, False, "Alt123")

    def test_invalid_allow_export_trailer(self):
        with self.assertRaises(pywintypes.com_error):
            self.header.allow_export_trailer(0, False, "Alt123")  # Doesn't raise an exception

    def test_nb_of_header_forms(self):
        self.assertGreater(self.header.nb_of_header_forms, 0)

    def test_nb_of_trailer_forms(self):
        self.assertEqual(self.header.nb_of_trailer_forms, 1)

    def test_add_header_form(self):
        nb_init = self.header.nb_of_header_forms
        self.header.add_header_form(self.header_name)
        nb_final = self.header.nb_of_header_forms
        self.assertGreater(nb_final, nb_init)

    def test_add_trailer_form(self):
        nb_init = self.header.nb_of_trailer_forms
        self.header.add_trailer_form(self.trailer_name)
        nb_final = self.header.nb_of_trailer_forms
        self.assertGreater(nb_final, nb_init)

    def test_delete_header_forms(self):
        # add an additional header form
        self.header.add_header_form(self.header_name)
        nb_init = self.header.nb_of_header_forms

        # delete it
        self.header.delete_header_form(nb_init - 1)

        # verify that the number of header forms decreased
        self.assertGreater(nb_init, self.header.nb_of_header_forms)

    def test_delete_trailer_forms(self):
        # add an additional trailer form
        self.header.add_trailer_form(self.trailer_name)
        nb_init = self.header.nb_of_trailer_forms

        # delete it
        self.header.delete_trailer_form(nb_init - 1)

        # verify that the number of trailer forms decreased
        self.assertGreater(nb_init, self.header.nb_of_trailer_forms)

    def test_add_header_form_invalid_file(self):
        nb_init = self.header.nb_of_header_forms
        self.assertEqual(self.header.add_header_form("does_not_exist.wch"), -1)
        self.assertEqual(self.header.nb_of_header_forms, nb_init) # Fails as expected

    def test_delete_header_form_out_of_range(self):
        nb_init = self.header.nb_of_header_forms
        self.header.delete_header_form(-1)
        self.header.delete_header_form(nb_init)
        self.assertEqual(self.header.nb_of_header_forms, nb_init) # Fails as expected

if __name__ == '__main__':
    unittest.main()
