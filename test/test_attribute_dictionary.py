import unittest
import pathlib
import wellcad.com
from ._extra_asserts import ExtraAsserts
from ._sample_path import SamplePath


class TestAttributeDictionary(unittest.TestCase, ExtraAsserts, SamplePath):
    @classmethod
    def setUpClass(cls):
        cls.app = wellcad.com.Application()
        cls.sample_path = cls._find_sample_path()
        cls.borehole = cls.app.open_borehole(str(cls.sample_path / "FMI and Net Sand Estimation.wcl"))
        cls.structure_log = cls.borehole.get_log("Structure")
        cls.attrib_name = cls.structure_log.get_attribute_name(0)
        cls.dictionary = cls.structure_log.get_attribute_dictionary(cls.attrib_name)

    @classmethod
    def tearDownClass(cls):
        cls.app.quit(False)

    def test_name(self):
        self.assertAttrEqual(self.dictionary, "name", 'Sort')
        self.assertAttrChange(self.dictionary, 'name', 'new_name')

    def test_nb_of_categories(self):
        self.assertAttrEqual(self.dictionary, "nb_of_categories", 4)

    def test_is_category_not_present(self):
        self.assertFalse(self.dictionary.is_category('Wrong_Name'))

    def test_is_category(self):
        self.assertTrue(self.dictionary.is_category('3 - Parting'))

    def test_attribute_category(self):
        self.assertIsInstance(self.dictionary.attribute_category(0), wellcad.com.AttributeCategory)
        self.assertIsNotNone(self.dictionary.attribute_category(0))
        self.assertIsInstance(self.dictionary.attribute_category('3 - Parting'), wellcad.com.AttributeCategory)
        self.assertIsNotNone(self.dictionary.attribute_category('3 - Parting'))
        self.assertIsNone(self.dictionary.attribute_category(self.dictionary.nb_of_categories))
        self.assertIsNone(self.dictionary.attribute_category('code_not_present'))

    def test_add_category(self):
        # get the number of categories in the dictionary
        nb_init = self.dictionary.nb_of_categories

        # add the new category
        new_category = self.dictionary.add_category()

        # verify that the new category has been created, is a AttributeCategory object and has been added to the dictionary
        self.assertIsNotNone(new_category)
        self.assertIsInstance(new_category, wellcad.com.AttributeCategory)
        self.assertGreater(self.dictionary.nb_of_categories, nb_init)

        # remove it from the dictionary
        self.dictionary.remove_category(new_category.code)

    def test_remove_category(self):
        # add a new category
        new_category = self.dictionary.add_category()
        self.assertIsNotNone(new_category)

        # get the number of categories in the dictionary
        nb_init = self.dictionary.nb_of_categories

        # remove the newly created category (last position in the dictionary)
        removed = self.dictionary.remove_category(self.dictionary.nb_of_categories - 1)
        self.assertTrue(removed)
        self.assertEqual(self.dictionary.nb_of_categories, nb_init - 1)

if __name__ == '__main__':
    unittest.main()