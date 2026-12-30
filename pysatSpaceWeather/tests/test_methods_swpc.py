#!/usr/bin/env python
# Full license can be found in License.md
# Full author list can be found in .zenodo.json file
# DOI:10.5281/zenodo.3986138
# ----------------------------------------------------------------------------
"""Unit test suite for SWPC methods."""

import datetime as dt
import logging
import os
import pytest

from pysatSpaceWeather.instruments.methods import swpc
from pysatSpaceWeather import test_data_path


class TestSWPCMethods(object):
    """Unit tests for SWPC methods."""

    def setup_method(self):
        """Create a clean testing setup."""
        self.out = None
        return

    def teardown_method(self):
        """Clean up previous testing setup."""
        del self.out
        return

    @pytest.mark.parametrize('file_txt,expected', [
        (':Product: Daily Solar Data\n:Issued: 1425 UT 01 Nov 2023\n# Data\n',
         dt.datetime(2023, 11, 1, 14, 25)),
        (':Issued: 0000 UT 15 Mar 2024',
         dt.datetime(2024, 3, 15, 0, 0)),
        (':Issued: 0100 UT 01 Jan 2020\n:Issued: 2359 UT 31 Dec 2022\n',
         dt.datetime(2022, 12, 31, 23, 59)),
    ])
    def test_find_issue_date_default_format(self, file_txt, expected, caplog):
        """Test finding issue dates with the default SWPC format.

        Parameters
        ----------
        file_txt : str
            Input SWPC file text containing an issue date line.
        expected : dt.datetime
            Expected parsed issue datetime.
        caplog : pytest.LogCaptureFixture
            Pytest logging capture fixture.

        """
        with caplog.at_level(logging.CRITICAL, logger='pysat'):
            self.out = swpc.find_issue_date(file_txt)

        assert self.out == expected
        assert caplog.text == ''
        return

    @pytest.mark.parametrize('file_txt,date_fmt,expected', [
        (':Product: Forecast\n:Issued: 2023 Oct 31 2205 UTC\n# Body\n',
         '%Y %b %d %H%M UTC',
         dt.datetime(2023, 10, 31, 22, 5)),
        (':Issued: 2024-06-15 08:30\n',
         '%Y-%m-%d %H:%M',
         dt.datetime(2024, 6, 15, 8, 30)),
    ])
    def test_find_issue_date_custom_format(self, file_txt, date_fmt, expected,
                                           caplog):
        """Test finding issue dates with custom datetime formats.

        Parameters
        ----------
        file_txt : str
            Input SWPC file text containing an issue date line.
        date_fmt : str
            Expected datetime format string.
        expected : dt.datetime
            Expected parsed issue datetime.
        caplog : pytest.LogCaptureFixture
            Pytest logging capture fixture.

        """
        with caplog.at_level(logging.CRITICAL, logger='pysat'):
            self.out = swpc.find_issue_date(file_txt, date_fmt=date_fmt)

        assert self.out == expected
        assert caplog.text == ''
        return

    @pytest.mark.parametrize('filename,date_fmt,expected', [
        ('2009_DSD.txt', None, dt.datetime(2010, 1, 7, 21, 0)),
        ('daily-solar-indices.txt', None, dt.datetime(2023, 11, 1, 14, 25)),
        ('daily-geomagnetic-indices.txt', None,
         dt.datetime(2023, 11, 1, 15, 30)),
        ('3-day-geomag-forecast.txt', '%Y %b %d %H%M UTC',
         dt.datetime(2023, 10, 31, 22, 5)),
        ('3-day-solar-geomag-predictions.txt', '%Y %b %d %H%M UTC',
         dt.datetime(2023, 10, 31, 22, 0)),
    ])
    def test_find_issue_date_test_data_files(self, filename, date_fmt,
                                             expected, caplog):
        """Test finding issue dates from bundled SWPC test data files.

        Parameters
        ----------
        filename : str
            Name of sample SWPC file in ``test_data_path``.
        date_fmt : str or NoneType
            Format string to pass to ``find_issue_date``, or None to use the
            default format.
        expected : dt.datetime
            Expected parsed issue datetime.
        caplog : pytest.LogCaptureFixture
            Pytest logging capture fixture.

        """
        fpath = os.path.join(test_data_path, filename)
        with open(fpath, 'r') as fpin:
            raw_txt = fpin.read()

        with caplog.at_level(logging.CRITICAL, logger='pysat'):
            if date_fmt is None:
                self.out = swpc.find_issue_date(raw_txt)
            else:
                self.out = swpc.find_issue_date(raw_txt, date_fmt=date_fmt)

        assert self.out == expected
        assert caplog.text == ''
        return

    @pytest.mark.parametrize('file_txt', [
        '',
        ':Product: Daily Solar Data\n# No issue line here\n',
        ':issued: 1425 UT 01 Nov 2023\n',
    ])
    def test_find_issue_date_missing_issue_line(self, file_txt, caplog):
        """Test None return and critical log when the issue line is absent.

        Parameters
        ----------
        file_txt : str
            Input text without a matching ``:Issued:`` line.
        caplog : pytest.LogCaptureFixture
            Pytest logging capture fixture.

        """
        with caplog.at_level(logging.CRITICAL, logger='pysat'):
            self.out = swpc.find_issue_date(file_txt)

        assert self.out is None
        assert 'Unable to find issue line in file' in caplog.text
        return

    @pytest.mark.parametrize('file_txt,date_fmt', [
        (':Issued: 2023 Oct 31 2205 UTC\n', '%H%M UT %d %b %Y'),
        (':Issued: 1425 UT 01 Nov 2023\n', '%Y %b %d %H%M UTC'),
        (':Issued: not a valid date\n', '%H%M UT %d %b %Y'),
        (':Issued: 1200 UT 31 Feb 2023\n', '%H%M UT %d %b %Y'),
        (':Issued:1425 UT 01 Nov 2023\n', '%H%M UT %d %b %Y'),
    ])
    def test_find_issue_date_unexpected_format(self, file_txt, date_fmt,
                                               caplog):
        """Test None return and critical log for unparseable issue dates.

        Parameters
        ----------
        file_txt : str
            Input text with an issue line that does not match ``date_fmt``.
        date_fmt : str
            Expected datetime format string.
        caplog : pytest.LogCaptureFixture
            Pytest logging capture fixture.

        """
        with caplog.at_level(logging.CRITICAL, logger='pysat'):
            self.out = swpc.find_issue_date(file_txt, date_fmt=date_fmt)

        assert self.out is None
        assert 'Unexpected issued date format' in caplog.text
        assert date_fmt in caplog.text
        return
