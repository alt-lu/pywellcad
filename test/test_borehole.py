import unittest
import pathlib
import re
import wellcad.com
from ._extra_asserts import ExtraAsserts
from ._sample_path import SamplePath


class TestBorehole(unittest.TestCase, ExtraAsserts, SamplePath):
    @classmethod
    def setUpClass(cls):
        cls.app = wellcad.com.Application()
        cls.fixture_path = pathlib.Path(__file__).parent / "fixtures"
        with open(cls.fixture_path / "database" / "database_open.sql.tmpl") as template_file, open(cls.fixture_path / "database" / "database_open.sql", "w") as script_file:
            template = template_file.read()
            script = re.sub(r"\{\{\s*fixtures_path\s*\}\}", str(cls.fixture_path).replace("\\", r"\\\\"), template)
            script_file.write(script)
        cls.sample_path = cls._find_sample_path()
        cls.borehole = cls.app.open_borehole(str(cls.fixture_path / "borehole/Well1.wcl"))
        cls.rop_borehole = cls.app.open_borehole(str(cls.fixture_path / "rop_average.wcl"))
        cls.elog_borehole = cls.app.open_borehole(str(cls.fixture_path / "borehole/ElogCorrection.wcl"))
        cls.classic_borehole = cls.app.open_borehole(str(cls.sample_path / "Classic Sample.wcl"))
        cls.survey_borehole = cls.app.open_borehole(str(cls.sample_path / "Borehole Survey (Deviation Module).wcl"))
        cls.rock_mechanics = cls.app.open_borehole(str(cls.fixture_path / "Rock Mechanics.WCL"))
        cls.rock_stress = cls.app.open_borehole(str(cls.fixture_path / "Rock Stress.wcl"))
        cls.app.show_window()


    @classmethod
    def tearDownClass(cls):
        cls.app.quit(False)
    
    def test_invalid_borehole(self):
        self.assertIsNone(wellcad.com.Borehole(None))
    
    def test_name(self):
        self.assertAttrEqual(self.borehole, "name", "Well1.wcl")
        self.assertAttrChange(self.borehole, "name", "Holey McHoleface")
    
    def test_borehole_version(self):
        self.assertIsInstance(self.borehole.version_major, int)
        self.assertIsInstance(self.borehole.version_minor, int)
        self.assertIsInstance(self.borehole.version_build, int)
        self.assertIsInstance(self.borehole.version_patch, int)

    def test_extents(self):
        self.assertIsInstance(self.borehole.bottom_depth, float)
        self.assertIsInstance(self.borehole.top_depth, float)

    def test_log_count(self):
        self.assertGreaterEqual(self.borehole.nb_of_logs, 0)
    
    def test_auto_update(self):
        self.borehole.auto_update = False
        self.assertEqual(self.borehole.auto_update, False)
        self.borehole.auto_update = True
        self.assertEqual(self.borehole.auto_update, True)
        self.assertAttrChange(self.borehole, "auto_update", False)
    
    def test_refresh_window(self):
        self.borehole.refresh_window()

    def test_show_window(self):
        self.borehole.show_window()

    def test_set_draft_mode(self):
        self.borehole.set_draft_mode(0)
        self.borehole.set_draft_mode(1)
        self.borehole.set_draft_mode(2)

    def test_set_draft_mode_wrong(self):
        self.borehole.set_draft_mode(4)
    
    def test_minimize_window(self):
        self.borehole.minimize_window()
    
    def test_maximize_window(self):
        self.borehole.maximize_window()

    def test_read_database(self):
        script = str(self.fixture_path / "database/load_header.sql")
        success = self.borehole.read_database(script)
        self.assertTrue(success)

    def test_write_database(self):
        script = str(self.fixture_path / "database/store_header.sql")
        success = self.borehole.write_database(script)
        self.assertTrue(success)
    
    def test_read_database_lf_endings(self):
        # The script below has <LF> instead of <CR><LF> line endings.
        script = str(self.fixture_path / "database/lf_line_endings.sql")
        success = self.borehole.read_database(script)
        self.assertTrue(success)
    
    def test_read_database_fail(self):
        # The script below *should* fail, but does not.
        script = str(self.fixture_path / "database/failing.sql")
        success = self.borehole.read_database(script)
        self.assertFalse(success)

    def test_set_visible_depth_range(self):
        self.borehole.set_visible_depth_range(10, 20)

    def test_get_depth(self):
        self.assertIsInstance(self.borehole.depth, wellcad.com.Depth)

    def test_get_header(self):
        self.assertIsInstance(self.borehole.header, wellcad.com.Header)

    def test_get_page(self):
        self.assertIsInstance(self.borehole.page, wellcad.com.Page)

    def test_workspace(self):
        config = str(self.fixture_path / "borehole/workspace_settings.ini")
        self.assertIsInstance(self.borehole.create_new_workspace(2, config), wellcad.com.Workspace)
        self.assertIsInstance(self.borehole.workspace(0), wellcad.com.Workspace)

    def test_check_formula(self):
        self.assertEqual(self.borehole.check_formula("({GR}-min({GR}))/(max({GR})- min({GR}))"), True)
        self.assertEqual(self.borehole.check_formula("bad formula"), False)

    def test_get_odbc(self):
        self.assertIsInstance(self.borehole.odbc, wellcad.com.Odbc)

    def test_connect_to(self):
        self.fail("test_connect_to not implemented")

    def test_disconnect_from(self):
        self.fail("test_disconnect_from not implemented")

    def test_save_as(self):
        output = str(self.fixture_path / "borehole/trashme.wcl")
        self.assertTrue(self.borehole.save_as(output))

    def test_file_export(self):
        output = str(self.fixture_path / "borehole/trashme.las")
        ini = str(self.fixture_path / "borehole/file_export.ini")
        self.assertTrue(self.borehole.file_export(output, False, ini))

    def test_do_print(self):
        """self.classic_borehole.do_print(False, 50.0, 60.0, 1)"""

    def test_log_by_name(self):
        self.assertIsInstance(self.borehole.get_log("GR"), wellcad.com.Log)

    def test_log_by_index(self):
        self.assertIsInstance(self.borehole.get_log(0), wellcad.com.Log)

    def test_get_log_by_name(self):
        self.assertIsInstance(self.borehole.get_log("GR"), wellcad.com.Log)
    
    def test_get_log_by_index(self):
        self.assertIsInstance(self.borehole.get_log(0), wellcad.com.Log)

    def test_get_title(self):
        self.assertIsInstance(self.borehole.title("GR"), wellcad.com.Title)

    def test_insert_new_log(self):
        self.assertIsInstance(self.borehole.insert_new_log(1), wellcad.com.Log)

    def test_convert_log_to(self):
        self.assertIsInstance(self.borehole.convert_log_to("GR", 3), wellcad.com.Log)

    def test_add_log(self):
        log = self.borehole.get_log("GR")
        duplicate = self.borehole.add_log(log)
        self.assertIsInstance(duplicate, wellcad.com.Log)

    def test_remove_log(self):
        log = self.borehole.get_log("GR")
        log_b = self.borehole.add_log(log)
        nb_of_logs = self.borehole.nb_of_logs
        self.borehole.remove_log(log_b.name)
        self.assertGreater(nb_of_logs, self.borehole.nb_of_logs)

    def test_clear_log_contents(self):
        log = self.borehole.get_log("GR")
        log_b = self.borehole.add_log(log)
        self.assertIsInstance(log_b, wellcad.com.Log)
        nb_of_data = log_b.nb_of_data
        self.borehole.clear_log_contents(log_b.name)
        self.assertGreater(nb_of_data, log_b.nb_of_data)

    def test_apply_template(self):
        self.assertTrue(self.borehole.apply_template(str(self.fixture_path / "borehole/Well1.wdt"), False, True))

    def test_slice_logs(self):
        nb_of_logs = self.borehole.nb_of_logs
        self.borehole.slice_log("GR", 10.0, True, True, True)
        self.assertGreater(self.borehole.nb_of_logs, nb_of_logs)

    def test_merge_logs(self):
        nb_of_logs = self.borehole.nb_of_logs
        self.borehole.merge_logs("GR#1", "GR#2", True, True)
        self.assertGreater(self.borehole.nb_of_logs, nb_of_logs)

    def test_merge_same_log_items(self):
        log = self.borehole.get_log("Litho")
        nb_of_data = log.nb_of_data
        self.borehole.merge_same_log_items(log.name)
        self.assertGreater(nb_of_data, log.nb_of_data)

    def test_extend_log(self):
        log = self.borehole.get_log("GR")
        nb_of_data = log.nb_of_data
        self.borehole.extend_log(log.name, top_depth=log.top_depth, bottom_depth=30.0)
        self.assertGreater(log.nb_of_data, nb_of_data)

    def test_depth_shift_log(self):
        self.borehole.depth_shift_log("GR", 2.0)

    def test_depth_match_log(self):
        self.borehole.depth_match_log("Litho", "DepthMatchLog")

    def test_fill_log(self):
        log = self.borehole.get_log("XSection")
        nb_of_data = log.nb_of_data
        self.borehole.fill_log("XSection", 0, 10, 2, 1)
        self.assertGreater(log.nb_of_data, nb_of_data)

    def test_filter_log(self):
        config = "FilterType=Median, FilterWidth=5, CircularData=false"
        self.assertIsInstance(self.borehole.filter_log("GR", False, config), wellcad.com.Log)

    def test_block_log(self):
        self.borehole.block_log("GR", False, "Average=yes, OutputLogAsText=yes")

    def test_extract_well_log_statistics(self):
        nb_of_logs = self.borehole.nb_of_logs
        self.borehole.extract_well_log_statistics("GR", False, "Average=yes")
        self.assertGreater(self.borehole.nb_of_logs, nb_of_logs)

    def test_normalize(self):
        nb_of_logs = self.borehole.nb_of_logs
        config = "NormalizeAt100=yes,  CreateNewLog=yes, ComponentsToDelete=VCLA"
        self.borehole.normalize("Volume", False, config)
        self.assertGreater(self.borehole.nb_of_logs, nb_of_logs)
        self.fail("NormalizeAt100 should be changed in the documentation")

    def test_tvd(self):
        config = "Output=TVD, ExtrapolateBack=no, TVDAtZero=0.0"
        log1 = self.survey_borehole.tvd("tvd", False, config)
        log2 = self.survey_borehole.tvd("tilt", False, config)
        self.assertIsInstance(log1, wellcad.com.Log)
        self.assertIsInstance(log2, wellcad.com.Log)

    def test_rop_average(self):
        log = self.rop_borehole.rop_average("ROP", False)
        self.assertIsInstance(log, wellcad.com.Log)

    def test_unit_conversion(self):
        self.assertEqual(self.elog_borehole.get_log("Diam").log_unit, "in")
        config = "Category=Length, FromUnit=in, ToUnit=mm, CreateNewLogs=False"
        self.elog_borehole.unit_conversion("Diam", False, config)
        self.assertEqual(self.elog_borehole.get_log("Diam").log_unit, "mm")
        config = "Category=Length, FromUnit=mm, ToUnit=in, CreateNewLogs=False"
        self.elog_borehole.unit_conversion("Diam", False, config)  # Undo changes
        self.assertEqual(self.elog_borehole.get_log("Diam").log_unit, "in")

    def test_zonation_single_log(self):
        nb_of_logs = self.classic_borehole.nb_of_logs
        logs = "GR"
        config = "NbOutputIntervals=2,IntervalMinThickness=1,UseIntervalThickness=false,UseLithoLogAsOutput=true"
        self.classic_borehole.zonation(logs, False, config)
        self.assertGreater(self.classic_borehole.nb_of_logs, nb_of_logs)

    def test_zonation_multiple_log(self):
        nb_of_logs = self.classic_borehole.nb_of_logs
        logs = ["GR", ]
        config = "NbOutputIntervals=2,IntervalMinThickness=1,UseIntervalThickness=false,UseLithoLogAsOutput=true"
        self.classic_borehole.zonation(logs, False, config)  # TODO figure out why it doesn't work with lists
        self.assertGreater(self.classic_borehole.nb_of_logs, nb_of_logs)

    def test_resample_log(self):
        config = "SamplingRate=0.05"
        self.assertIsInstance(self.borehole.resample_log("GR", False, config), wellcad.com.Log)

    def test_interpolate_log(self):
        config = "MaximumGap=0.25"
        self.assertIsInstance(self.borehole.interpolate_log("GR", False, config), wellcad.com.Log)

    def test_calculate_borehole_deviation(self):
        nb_of_logs = self.borehole.nb_of_logs
        config = "MagX=MX, MagY=MY, MagZ=MZ, InclX=AX, InclY=AY, InclZ=AZ, IsAccelerometer=yes,\
                 MagXPositive=yes,MagYPositive=yes,MagZPositive=yes,InclXPositive=yes,InclYPositive=yes,\
                 InclZPositive=yes,MarkerPosition=182.5"
        self.borehole.calculate_borehole_deviation(False, config)
        self.assertGreater(self.borehole.nb_of_logs, nb_of_logs)

    def test_calculate_borehole_coordinates(self):
        nb_of_logs = self.borehole.nb_of_logs
        config = "Method = Classic Tangential, Unit = m, AzimuthLog=Azimuth,TiltLog=Tilt"
        self.borehole.calculate_borehole_coordinates(False, config)
        self.assertGreater(self.borehole.nb_of_logs, nb_of_logs)

    def test_calculate_borehole_closure(self):
        nb_of_logs = self.borehole.nb_of_logs
        config = "AzimuthLog=Azimuth,TiltLog=Tilt,NorthingLog=Northing,EastingLog=Easting"
        self.borehole.calculate_borehole_closure(False, config)
        self.assertGreater(self.borehole.nb_of_logs, nb_of_logs)

    def test_calculate_borehole_volume(self):
        nb_of_logs = self.elog_borehole.nb_of_logs
        config = "InnerDiam1=Diam, OuterDiam1=Diam, DisplayNumerical=yes, NbDecimals=6"
        self.elog_borehole.calculate_borehole_volume(False, config)
        self.assertGreater(self.elog_borehole.nb_of_logs, nb_of_logs)

    def test_elog_correction(self):
        config = str(self.fixture_path / "borehole/AutoElogCorrection.ini")
        self.assertIsInstance(self.elog_borehole.elog_correction(False, config), wellcad.com.Log)

    def test_auto_joint_detection(self):
        nb_of_logs = self.elog_borehole.nb_of_logs
        self.classic_borehole.auto_joint_detection("Reflec", False, "Sensitivity = 5, TopAndBottom = yes")
        self.assertGreater(self.borehole.nb_of_logs, nb_of_logs)

    def test_metadata(self):
        self.assertEqual(self.classic_borehole.get_metadata("COMPANY"), "Advanced Logic Technology")
        self.classic_borehole.set_metadata("COMPANY", "ALT")
        self.assertEqual(self.classic_borehole.get_metadata("COMPANY"), "ALT")
        init_nb_metadata = self.classic_borehole.nb_metadata
        self.assertEqual(init_nb_metadata, len(self.classic_borehole.metadata_keys))
        self.assertTrue("COMPANY" in self.classic_borehole.metadata_keys)
        self.assertEqual(self.classic_borehole.get_metadata("DummyID"), "")
        self.classic_borehole.set_metadata("DummyID", "DummyValue")
        self.assertEqual(self.classic_borehole.get_metadata("DummyID"), "DummyValue")
        self.assertNotEqual(init_nb_metadata, self.classic_borehole.nb_metadata)
        self.classic_borehole.delete_metadata("DummyID")
        self.assertEqual(init_nb_metadata, self.classic_borehole.nb_metadata)
        self.assertEqual(self.classic_borehole.get_metadata("DummyID"), "")
        self.classic_borehole.delete_metadata("COMPANY")
        self.assertEqual(self.classic_borehole.get_metadata("COMPANY"), "")

    def test_fracture_length(self):
        # Select a structure log
        structure_log = self.survey_borehole.get_log("BH Azimuth & Tilt")

        # Create a copy of this structure log, select one attribute name and one attribute value
        structure_log_copy = self.survey_borehole.add_log(structure_log)
        self.addCleanup(self.survey_borehole.remove_log, structure_log_copy.name)
        attribute_name = structure_log_copy.get_attribute_name(0)
        structure = structure_log_copy.structure(3)
        attribute_value = structure.get_attribute_value(attribute_name)

        # Change the selected fracture into a partial fracture
        structure.visible_azimuth_ranges = "70.00-250.00"

        # Create configuration and test the function
        config_correct = "AttributeName1=" + attribute_name + ", AttributeValues1=" + attribute_value
        correct_log_length = self.survey_borehole.fracture_length(structure_log_copy.name, False, config_correct)
        self.assertIsInstance(correct_log_length, wellcad.com.Log)
        # Verify that we have a length ratio < 100% for the structure n°3
        self.assertGreater(1, correct_log_length.get_data(3))

        # Create incorrect configuration with an invalid attribute name and value
        attribute_name_invalid = "DoesNotExist"
        attribute_value_invalid = "DoesNotExist"
        config_incorrect = "AttributeName1=" + attribute_name_invalid + ", AttributeValues1=" + attribute_value_invalid
        incorrect_log_length = self.survey_borehole.fracture_length(structure_log_copy.name, False, config_incorrect)
        self.assertIsInstance(incorrect_log_length, wellcad.com.Log)
        # Since the attribute name and values are incorrect, the process will use all structures.
        self.assertEqual(incorrect_log_length.nb_of_data, structure_log_copy.nb_of_data)
        
    def test_create_linked_log(self):
        # Get an original log, then create two linked logs from them.
        original_log = self.borehole.get_log("Litho")
        linked_log = self.borehole.create_linked_log("Litho")
        linked_linked_log = self.borehole.create_linked_log(linked_log.name)
        self.assertIsInstance(linked_log, wellcad.com.Log)
        self.assertIsInstance(linked_linked_log, wellcad.com.Log)

        # Make sure the litho code of one of the beds matches across all.
        original_litho_code = original_log.get_litho_bed(3).litho_code
        self.assertEqual(linked_log.get_litho_bed(3).litho_code, original_litho_code)
        self.assertEqual(linked_linked_log.get_litho_bed(3).litho_code, original_litho_code)

        # Modify the litho code and make sure it changes across all.
        original_log.get_litho_bed(3).litho_code = "Foo"
        self.assertEqual(linked_log.get_litho_bed(3).litho_code, "Foo")
        self.assertEqual(linked_linked_log.get_litho_bed(3).litho_code, "Foo")

        # Delete the intermediate linked log and test to see if the link still exists.
        self.borehole.remove_log(linked_log.name)
        linked_linked_log.get_litho_bed(3).litho_code = "Bar"
        self.assertEqual(original_log.get_litho_bed(3).litho_code, "Bar")

        # Delete the original log.
        self.borehole.remove_log("Litho")
        self.assertEqual(linked_linked_log.get_litho_bed(3).litho_code, "Bar")

        # Reset the log and hope we haven't broken other tests from our manipulations
        linked_linked_log.get_litho_bed(3).litho_code = original_litho_code
        linked_linked_log.name = "Litho"

    def test_drift_correction(self):
        # Prepare the stations (temp, peak1, peak2) in the config
        config = "Stations=10.58, 125, 136, 12.24, 134, 184"
        nb_of_logs = self.classic_borehole.nb_of_logs

        # Apply the drift correction process
        corrected_log = self.classic_borehole.drift_correction("Sonic", "Sonic - E1", False, config)

        # Verify that a new log has been added to the borehole document
        self.assertIsNotNone(corrected_log)
        self.addCleanup(self.classic_borehole.remove_log, corrected_log.name)
        self.assertEqual(self.classic_borehole.nb_of_logs, nb_of_logs + 1)
        self.assertEqual(corrected_log.name, "Sonic - Drift Corrected")

    def test_drift_correction_invalid_stations(self):
        # 5 values: not a multiple of 3
        nb_of_logs = self.classic_borehole.nb_of_logs
        result = self.classic_borehole.drift_correction("Sonic", "Sonic - E1", False, "Stations=10, 125, 136, 12, 134")
        self.assertIsNone(result)
        self.assertEqual(self.classic_borehole.nb_of_logs, nb_of_logs)
    def test_spectrum(self):
        nb_of_logs = self.classic_borehole.nb_of_logs
        spectrum_log = self.classic_borehole.spectrum("Sonic")
        self.assertIsNotNone(spectrum_log)
        self.addCleanup(self.classic_borehole.remove_log, spectrum_log.name)
        self.assertIsInstance(spectrum_log, wellcad.com.Log)
        self.assertEqual(self.classic_borehole.nb_of_logs, nb_of_logs + 1)
        self.assertEqual(spectrum_log.name, "Sonic - Spectrum")

    def test_spectrum_invalid_input(self):
        nb_of_logs = self.classic_borehole.nb_of_logs
        self.assertIsNone(self.classic_borehole.spectrum("DoesNotExist"))
        self.assertIsNone(self.classic_borehole.spectrum("Sonic - E1"))                     # not an FWS log
        self.assertIsNone(self.classic_borehole.spectrum(self.classic_borehole.nb_of_logs))  # needs Blocker 2 fix
        self.assertEqual(self.classic_borehole.nb_of_logs, nb_of_logs)
        
    def test_fracture_height(self):
        # Select a structure log
        nb_of_logs = self.survey_borehole.nb_of_logs
        structure_log = self.survey_borehole.get_log("BH Azimuth & Tilt")
        attribute_name = structure_log.get_attribute_name(0)
        structure = structure_log.structure(3)
        attribute_value = structure.get_attribute_value(attribute_name)
        caliper = 110
        depth_of_img = 0

        # Create configuration and test the function
        config = ("Caliper=" + str(caliper) + ", DepthOfImage=" + str(depth_of_img) + ", CaliperUnit=mm, HeightUnit=mm, AttributeName1=" + attribute_name + ", AttributeValues1=" + attribute_value)
        log_height = self.survey_borehole.fracture_height(str(structure_log._dispatch), False, config)
        self.assertIsInstance(log_height, wellcad.com.Log)

        self.assertIsNotNone(log_height)
        self.addCleanup(self.survey_borehole.remove_log, log_height.name)
        self.assertIsInstance(log_height, wellcad.com.Log)
        self.assertEqual(self.survey_borehole.nb_of_logs, nb_of_logs + 1)
        self.assertGreater(log_height.nb_of_data, 0)

    def test_fracture_height_unknown_attribute(self):
        config = "AttributeName1=DoesNotExist"
        log_height = self.survey_borehole.fracture_height("BH Azimuth & Tilt", False, config)
        if log_height is not None:
            self.addCleanup(self.survey_borehole.remove_log, log_height.name)
            self.assertEqual(log_height.nb_of_data, self.survey_borehole.get_log("BH Azimuth & Tilt").nb_of_data)
    def test_snap_grid(self):
        # Verify that the property is initially set to False, then set it to True
        self.assertEqual(self.borehole.snap_grid, False)
        self.borehole.snap_grid = True
        # Verify that the property has been changed and turn it back to the original value
        self.assertNotEqual(self.borehole.snap_grid, False)
        self.borehole.snap_grid = False

    def test_ruler_unit(self):
        # Get the initial value in mm of the snap step
        snap_step_mm = self.borehole.snap_step

        # Verify that the property is initially set to mm (2), then set it to cm (3)
        self.assertEqual(self.borehole.ruler_unit, 2)
        self.borehole.ruler_unit = 3

        # Verify that the property has been changed
        self.assertNotEqual(self.borehole.ruler_unit, 2)

        # Verify that the value of the snap step has been correctly converted in cm
        self.assertAlmostEqual(self.borehole.snap_step, snap_step_mm * 0.1, 3)

        # Return to the original unit
        self.borehole.ruler_unit = 2

    def test_snap_step(self):
        # Verify that the property is initially set to 1 (mm), then set it to 2 (mm)
        init_value = self.survey_borehole.snap_step
        self.assertAlmostEqual(self.survey_borehole.snap_step, 1, 3)
        self.survey_borehole.snap_step = 2
        # Verify that the property has been changed and turn it back to the original value
        self.assertNotAlmostEqual(self.survey_borehole.snap_step, 1, 3)
        self.survey_borehole.snap_step = init_value

    def test_insert_title_after(self):
        # insert the "Tilt" log after the "TVD" log
        self.survey_borehole.insert_title_after("Tilt", "TVD")

    def test_insert_title_before(self):
        # insert the "Northing" log before the "Easting" log
        self.survey_borehole.insert_title_before("Northing", "Easting")

    def test_group(self):
        # Create an array of titles
        array = ["TVD","Tilt"]

        # Create a new group "New Group" from this array and verify that it belongs to the class Title
        group = self.survey_borehole.group(array)
        group.title_text = "New Group"
        self.assertIsInstance(group, wellcad.com.Title)

        # Create an additional array and add it to the existing group
        add_array = ["Northing"]
        self.survey_borehole.add_to_group("New Group", add_array)

        # Remove it from the group
        remove_array = ["TVD"]
        self.survey_borehole.remove_from_group(remove_array)

        # Ungroup
        group_array = ["New Group"]
        self.survey_borehole.ungroup(group_array)

    def test_same_height(self):
        # Create an array of titles
        array = ["TVD", "Tilt", "Northing"]
        # Make them share the same height as the "TVD" title
        self.survey_borehole.make_same_height(array)

    def test_move_left(self):
        self.survey_borehole.move_left()

    def test_autofit(self):
        self.survey_borehole.autofit()

    def test_move_up_down(self):
        # The move up/down function is not compatible with the snap grid, so we have to disable it first.
        self.survey_borehole.snap_grid = False

        # Move up then down the "BH Azimuth & Tilt" title
        self.survey_borehole.move_up("BH Azimuth & Tilt")
        self.survey_borehole.move_down("BH Azimuth & Tilt")

    def test_remove_group(self):
        # Create a copy of 2 log
        east_copy = self.survey_borehole.add_log(self.survey_borehole.get_log("Easting"))
        north_copy = self.survey_borehole.add_log(self.survey_borehole.get_log("Northing"))

        # Group them
        array = [east_copy.name, north_copy.name]
        grp = self.survey_borehole.group(array)
        grp.title_text = "Group"
        self.assertIsInstance(grp, wellcad.com.Title)

        # Remove the group
        self.survey_borehole.remove_group("Group")

    def test_align_left(self):
        names = ["TVD", "Tilt", "Northing"]
        logs = [self.survey_borehole.get_log(n) for n in names]
        saved = [(l.left_position, l.right_position) for l in logs]
        self.addCleanup(self._restore_positions, logs, saved)

        self.survey_borehole.align_left(names)
        for l in logs[1:]:
            self.assertAlmostEqual(l.left_position, logs[0].left_position, 3)

    def test_same_width(self):
        names = ["TVD", "Tilt", "Northing"]
        logs = [self.survey_borehole.get_log(n) for n in names]
        saved = [(l.left_position, l.right_position) for l in logs]
        self.addCleanup(self._restore_positions, logs, saved)

        self.survey_borehole.make_same_width(names)
        w0 = logs[0].right_position - logs[0].left_position
        for l in logs[1:]:
            self.assertAlmostEqual(l.right_position - l.left_position, w0, 3)

    def _restore_positions(self, logs, saved):
        for l, (left, right) in zip(logs, saved):
            l.left_position, l.right_position = left, right
            
    def test_d_exponent(self):
        nb_of_logs = self.rop_borehole.nb_of_logs
        config = ("RotarySpeed=100, RotarySpeedUnit=rpm, WOB=10000, WOBUnit=lb, "
                  "BitDiameter=10, BitDiameterUnit=inch")
        d_exp = self.rop_borehole.d_exponent("ROP", False, config)
        self.assertIsNotNone(d_exp)
        self.addCleanup(self.rop_borehole.remove_log, d_exp.name)
        self.assertEqual(self.rop_borehole.nb_of_logs, nb_of_logs + 1)
        self.assertGreater(d_exp.nb_of_data, 0)
        
    def test_UCS(self):
        p = "PSlowness=DTCO, PSlownessUnit=us/ft"
        e = "DynamicYoungModulus=E_DYN, DynamicYoungModulusUnit=Mpsi"
        phi = "Porosity=0.3"
        rho = "Density=RHOB, DensityUnit=g/cc"
        inputs = {
            0: "Constant=10000, ConstantUnit=psi",  # constant
            1: p, 2: e, 3: p, 4: e, 5: p,  # McNally, Bradford, Militzer, Plumb, Golubev
            6: p, 7: e, 8: p,  # Chang (1) shales, Horsud, Nygaard-Hareland shales
            9: phi, 10: phi,  # Edimann, Vernik
            11: p, 12: p, 13: e, 14: p, 15: p,
            # Freyburg, Chang (2) shales, Chang (1)/(2) sandstones, Nygaard-Hareland sandstones
            16: f"{p}, {rho}", 17: p,  # Chang (3) sandstones, Lal
            18: f"{p}, {rho}", 19: p,  # Moos, Horsud (2)
        }

        # Try compute the UCS with every method and verify the output
        for method, params in inputs.items():
            with self.subTest(method=method):
                output_log = self.rock_mechanics.UCS(f"Method={method}, OutputUnit=psi, {params}")
                self.assertIsNotNone(output_log)
                self.assertIsInstance(output_log, wellcad.com.Log)
                self.rock_mechanics.remove_log(output_log.name)
                
    def test_biot(self):
        configs = [
            "Method=0, ConstantOrLog=0.2",                                                                  # constant
            "Method=1, SSlowness=DTSM, SSlownessUnit=us/ft, Porosity=0.3, FluidDensity=1, FluidDensityUnit=g/cc, "
            "MatrixSSlowness=2000, MatrixSSlownessUnit=m/s, MatrixDensity=2.7, MatrixDensityUnit=g/cc",     # Zimmerman
            "Method=3, Porosity=0.3",                                                                       # Jizba
            "Method=4, Porosity=0.3",                                                                       # Krief
            "Method=5, Porosity=0.3",                                                                       # Lee
        ]
        for config in configs:
            with self.subTest(config=config):
                output_log = self.rock_mechanics.biot(config)
                self.assertIsNotNone(output_log)
                self.assertIsInstance(output_log, wellcad.com.Log)
                self.rock_mechanics.remove_log(output_log.name)
                
    def test_bulk_modulus(self):
        # Try to compute the bulk modulus using the constant method
        config = "Method=0, OutputUnit=GPa, ConstantOrLog=0.2, ConstantUnit=GPa"
        output_log = self.rock_mechanics.bulk_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the bulk modulus using the Khair method
        config = "Method=1, OutputUnit=GPa, Porosity=0.2"
        output_log = self.rock_mechanics.bulk_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the bulk modulus using the Abbas method
        config = "Method=2, OutputUnit=GPa, Porosity=0.2"
        output_log = self.rock_mechanics.bulk_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the bulk modulus using the elastic method
        config = "Method=3, OutputUnit=GPa, YoungModulus=9000, YoungModulusUnit=MPa, PoissonRatio=0.25"
        output_log = self.rock_mechanics.bulk_modulus(config)
        self.assertIsNotNone(output_log)
        self.assertAlmostEqual(output_log.get_data(0), 6.0, places=3)
        self.rock_mechanics.remove_log(output_log.name)

    def test_comp_wave_velocity(self):
        # Try to compute the compressional wave velocity using the constant method
        config = "Method=0, OutputUnit=m/s, ConstantOrLog=1700, ConstantUnit=m/s"
        output_log = self.rock_mechanics.comp_wave_velocity(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the compressional wave velocity using the Christensen and Stanley method
        config = "Method=1, OutputUnit=m/s, Density=RHOB, DensityUnit=g/cc"
        output_log = self.rock_mechanics.comp_wave_velocity(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the compressional wave velocity using the Lindseth method
        config = "Method=2, OutputUnit=m/s, Density=RHOB, DensityUnit=g/cc"
        output_log = self.rock_mechanics.comp_wave_velocity(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the compressional wave velocity using the Christensen method
        config = "Method=3, OutputUnit=m/s, Density=RHOB, DensityUnit=g/cc"
        output_log = self.rock_mechanics.comp_wave_velocity(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the compressional wave velocity using the Yasar and Erdogan method
        config = "Method=4, OutputUnit=m/s, Density=RHOB, DensityUnit=g/cc"
        output_log = self.rock_mechanics.comp_wave_velocity(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

    def test_friction_angle(self):
        # constant method: note the key is ConstantOrLog for this process
        output_log = self.rock_mechanics.friction_angle("Method=0, ConstantOrLog=20")
        self.assertIsNotNone(output_log)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.assertAlmostEqual(output_log.get_data(0), 20.0, places=3)
        self.rock_mechanics.remove_log(output_log.name)

        configs = [
            "Method=1, Porosity=0.3",                         # Weingarten and Perkins
            "Method=2, Porosity=0.3",                         # Ameen
            "Method=3, PSlowness=DTCO, PSlownessUnit=us/ft",  # Lal
        ]
        for config in configs:
            with self.subTest(config=config):
                output_log = self.rock_mechanics.friction_angle(config)
                self.assertIsNotNone(output_log)
                self.assertIsInstance(output_log, wellcad.com.Log)
                self.rock_mechanics.remove_log(output_log.name)
                
    def test_dynamic_poisson_ratio(self):
        # Try to compute the dynamic poisson ratio using the constant method
        config = "Method=0, Constant = 0.5"
        output_log = self.rock_mechanics.dynamic_poisson_ratio(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the dynamic poisson ratio using the classic slowness method
        config = "Method=1, PSlowness=DTCO, PSlownessUnit=us/ft, SSlowness=DTSM, SSlownessUnit=us/ft"
        output_log = self.rock_mechanics.dynamic_poisson_ratio(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the dynamic poisson ratio using the Abbas method
        config = "Method=2, PSlowness=DTCO, PSlownessUnit=us/ft"
        output_log = self.rock_mechanics.dynamic_poisson_ratio(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the dynamic poisson ratio using the Khandelwal method
        config = "Method=3, PSlowness=DTCO, PSlownessUnit=us/ft"
        output_log = self.rock_mechanics.dynamic_poisson_ratio(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the dynamic poisson ratio using the Edimann method
        config = "Method=4, Porosity=0.3"
        output_log = self.rock_mechanics.dynamic_poisson_ratio(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the dynamic poisson ratio using the Yale and Jamieson method
        config = "Method=5, Porosity=0.3"
        output_log = self.rock_mechanics.dynamic_poisson_ratio(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

    def test_shear_modulus(self):
        # Try to compute the shear modulus using the constant method
        config = "Method=0, OutputUnit=GPa, Constant=5, ConstantUnit=GPa"
        output_log = self.rock_mechanics.shear_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the shear modulus using the Khair method
        config = "Method=1, OutputUnit=GPa, Porosity=0.3"
        output_log = self.rock_mechanics.shear_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the shear modulus using the Horsud method
        config = "Method=2, OutputUnit=GPa, PSlowness=DTCO, PSlownessUnit=us/ft"
        output_log = self.rock_mechanics.shear_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the shear modulus using the elastic method
        config = "Method=3, OutputUnit=GPa, YoungModulus=E_DYN, YoungModulusUnit=psi, PoissonRatio=0.3"
        output_log = self.rock_mechanics.shear_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

    def test_shear_wave_velocity(self):
        # Try to compute the shear wave velocity using the constant method
        config = "Method=0, OutputUnit=m/s, Constant=2000, ConstantUnit=m/s"
        output_log = self.rock_mechanics.shear_wave_velocity_ex(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the shear wave velocity using the Greenberg and Castagna method (for sandstones)
        config = "Method=1, OutputUnit=m/s, PSlowness=DTCO, PSlownessUnit=us/ft"
        output_log = self.rock_mechanics.shear_wave_velocity_ex(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the shear wave velocity using the Brocher method
        config = "Method=2, OutputUnit=m/s, PSlowness=DTCO, PSlownessUnit=us/ft"
        output_log = self.rock_mechanics.shear_wave_velocity_ex(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the shear wave velocity using the Greenberg and Castagna method (for shales)
        config = "Method=3, OutputUnit=m/s, PSlowness=DTCO, PSlownessUnit=us/ft"
        output_log = self.rock_mechanics.shear_wave_velocity_ex(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

    def test_tensile_strength(self):
        # Try to compute the tensile strength using the constant method
        config = "Method=0, OutputUnit=psi, Constant=100, ConstantUnit=psi"
        output_log = self.rock_mechanics.tensile_strength(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the tensile strength using the Khandelwal method
        config = "Method=1, OutputUnit=psi, PSlowness=DTCO, PSlownessUnit=us/ft"
        output_log = self.rock_mechanics.tensile_strength(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the tensile strength using the Singh method
        config = "Method=2, OutputUnit=psi, PSlowness=DTCO, PSlownessUnit=us/ft"
        output_log = self.rock_mechanics.tensile_strength(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the tensile strength using the Li method
        config = "Method=3, OutputUnit=psi, PSlowness=DTCO, PSlownessUnit=us/ft"
        output_log = self.rock_mechanics.tensile_strength(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the tensile strength using the Zheng method
        config = "Method=4, OutputUnit=psi, PSlowness=DTCO, PSlownessUnit=us/ft"
        output_log = self.rock_mechanics.tensile_strength(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

    def test_static_young_modulus(self):
        # Try to compute the static Young modulus using the constant method
        config = "Method=0, OutputUnit=Mpsi, Constant=10, ConstantUnit=Mpsi"
        output_log = self.rock_mechanics.static_young_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the static Young modulus using the Lacy method (for sandstones)
        config = "Method=1, OutputUnit=Mpsi, DynamicYoungModulus=E_DYN, DynamicYoungModulusUnit=Mpsi"
        output_log = self.rock_mechanics.static_young_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the static Young modulus using the Lacy method (for sandstones)
        config = "Method=2, OutputUnit=Mpsi, DynamicYoungModulus=E_DYN, DynamicYoungModulusUnit=Mpsi"
        output_log = self.rock_mechanics.static_young_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the static Young modulus using the Ranjbar and Karami method (for carbonates)
        config = "Method=3, OutputUnit=Mpsi, DynamicYoungModulus=E_DYN, DynamicYoungModulusUnit=Mpsi"
        output_log = self.rock_mechanics.static_young_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the static Young modulus using the Christaras method (for all rocks)
        config = "Method=4, OutputUnit=Mpsi, DynamicYoungModulus=E_DYN, DynamicYoungModulusUnit=Mpsi"
        output_log = self.rock_mechanics.static_young_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

    def test_dynamic_young_modulus(self):
        # Try to compute the dynamic Young modulus using the constant method
        config = "Method=0, OutputUnit=Mpsi, Constant=10, ConstantUnit=Mpsi"
        output_log = self.rock_mechanics.dynamic_young_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the dynamic Young modulus using the slowness and density (Raw inputs) method
        config = "Method=1, OutputUnit=Mpsi, PSlowness=DTCO, PSlownessUnit=us/ft, SSlowness=DTSM, SSlownessUnit=us/ft, Density=RHOB, DensityUnit=g/cc"
        output_log = self.rock_mechanics.dynamic_young_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the dynamic Young modulus using the shear modulus and Poisson ratio method
        config = "Method=2, OutputUnit=Mpsi, ShearModulus=5, ShearModulusUnit=GPa, PoissonRatio=0.3"
        output_log = self.rock_mechanics.dynamic_young_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the dynamic Young modulus using the Horsud method
        config = "Method=3, OutputUnit=Mpsi, PSlowness=DTCO, PSlownessUnit=us/ft"
        output_log = self.rock_mechanics.dynamic_young_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the dynamic Young modulus using the Sabatakakis method (for limestones)
        config = "Method=4, OutputUnit=Mpsi, UCS=UCS, UCSUnit=psi"
        output_log = self.rock_mechanics.dynamic_young_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the dynamic Young modulus using the Sabatakakis method (for sandstones)
        config = "Method=5, OutputUnit=Mpsi, UCS=UCS, UCSUnit=psi"
        output_log = self.rock_mechanics.dynamic_young_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)

        # Try to compute the dynamic Young modulus using the Edimann method (for sandstones)
        config = "Method=6, OutputUnit=Mpsi, Porosity=0.3"
        output_log = self.rock_mechanics.dynamic_young_modulus(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_mechanics.remove_log(output_log.name)
        
    def test_density(self):
        # Try to compute the density using the constant method
        config = "Method=0, OutputUnit=g/cc, Constant=2.5, ConstantUnit=g/cc"
        output_log = self.rock_stress.density(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_stress.remove_log(output_log.name)

        # Try to compute the density using the Gardner method
        config = "Method=1, OutputUnit=g/cc, PSlowness=DTCO, PSlownessUnit=us/ft, VelocityFactor=0.23, VelocityExponent=0.25"
        output_log = self.rock_stress.density(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_stress.remove_log(output_log.name)

        # Try to compute the density using the extrapolation method
        config = "Method=2, OutputUnit=g/cc, ExtrapolationMethod=Polynomial, DensityAtTop=2.0, BackwardDepth=1000"
        output_log = self.rock_stress.density(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_stress.remove_log(output_log.name)

    def test_hydrostatic_pressure(self):
        # Try to compute the hydrostatic pressure using the constant method
        config = "Method=0, OutputUnit=psi, Constant=5000, ConstantUnit=psi"
        output_log = self.rock_stress.hydrostatic_pressure(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_stress.remove_log(output_log.name)

        # Try to compute the hydrostatic pressure using the fluid method
        config = "Method=1, OutputUnit=psi, Density=1.1, DensityUnit=g/cc"
        output_log = self.rock_stress.hydrostatic_pressure(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.assertGreater(output_log.get_data_at_depth(output_log.top_depth + 1), output_log.get_data_at_depth(output_log.top_depth))
        self.rock_stress.remove_log(output_log.name)

    def test_pore_pressure(self):
        # Try to compute the pore pressure using the constant method
        config = "Method=0, OutputUnit=psi, Constant=5000, ConstantUnit=psi"
        output_log = self.rock_stress.pore_pressure(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_stress.remove_log(output_log.name)

        # Try to compute the pore pressure using the Eaton sonic method
        config = "Method=1, OutputUnit=psi, PSlowness=DTCO, PSlownessUnit=us/ft, OverburdenPressure=OverburdenPressure, OverburdenPressureUnit=psi, HydrostaticPressure=HydroStaticPressure, HydrostaticPressureUnit=psi, NCTSonic=NCT_S, NCTSonicUnit = us/ft, ExponentSonic=1.2, ClayIndicator=Clay, Interpolate=True"
        output_log = self.rock_stress.pore_pressure(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_stress.remove_log(output_log.name)

        # Try to compute the pore pressure using the Eaton resistivity method
        config = "Method=2, OutputUnit=psi, Resistivity=100, ResistivityUnit=ohm.m, OverburdenPressure=OverburdenPressure, OverburdenPressureUnit=psi, HydrostaticPressure=HydroStaticPressure, HydrostaticPressureUnit=psi, NCTResistivity=100, NCTResistivityUnit=ohm.m, ExponentResistivity=1.5, ClayIndicator=Clay, Interpolate=True"
        output_log = self.rock_stress.pore_pressure(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_stress.remove_log(output_log.name)
        
    def test_overbuden_pressure(self):
        # Try to compute the overburden pressure using the constant method
        config = "Method=0, OutputUnit=MPa, Constant=100, ConstantUnit=MPa"
        output_log = self.rock_stress.overburden_pressure(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_stress.remove_log(output_log.name)

        # Try to compute the overburden pressure using the density method
        config = "Method=1, OutputUnit=MPa, Density=DENS_EST, DensityUnit=g/cc"
        output_log = self.rock_stress.overburden_pressure(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_stress.remove_log(output_log.name)
        
    def test_dip_trend(self):
        config = "Sensitivity=7, MinDipChange=5, MaxDepthGap=0, MinSize=4"
        stack_log = self.survey_borehole.dip_trend("BH Azimuth & Tilt", False, config)

        # verify that the stacking pattern log has been created
        self.assertIsInstance(stack_log, wellcad.com.Log)
      
    def test_min_horz_stress(self):
        # Try to compute the minimum horizontal stress using the constant method
        config = "Method=0, OutputUnit=psi, Constant=5000, ConstantUnit=psi"
        output_log = self.rock_stress.min_horz_stress(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.assertEqual(output_log.get_data(0), 5000)
        self.rock_stress.remove_log(output_log.name)

        # Try to compute the minimum horizontal stress using the poro-elastic method
        config = "Method=1, OutputUnit=psi, VerticalPressure=OverburdenPressure, VerticalPressureUnit=psi, PorePressure=PP, PorePressureUnit=psi, YoungModulus=E_DYN, YoungModulusUnit=psi, PoissonRatio=POISSON_DYN, BiotCoefficient=Biot, StrainMax=0.00015, StrainMin=0.00005"
        output_log = self.rock_stress.min_horz_stress(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_stress.remove_log(output_log.name)
        
    def test_max_horz_stress(self):
        # Try to compute the maximum horizontal stress using the constant method
        config = "Method=0, OutputUnit=psi, Constant=5000, ConstantUnit=psi"
        output_log = self.rock_stress.max_horz_stress(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.assertEqual(output_log.get_data(0), 5000)
        self.rock_stress.remove_log(output_log.name)

        # Try to compute the maximum horizontal stress using the poro-elastic method
        config = "Method=1, OutputUnit=psi, VerticalPressure=OverburdenPressure, VerticalPressureUnit=psi, PorePressure=PP, PorePressureUnit=psi, YoungModulus=E_DYN, YoungModulusUnit=psi, PoissonRatio=POISSON_DYN, BiotCoefficient=Biot, StrainMax=0.0007, StrainMin=0.00006"
        output_log = self.rock_stress.max_horz_stress(config)
        self.assertIsInstance(output_log, wellcad.com.Log)
        self.rock_stress.remove_log(output_log.name)


if __name__ == '__main__':
    unittest.main()
