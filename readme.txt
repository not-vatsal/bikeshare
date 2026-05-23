Bikeshare Data Explorer
=======================

This project was built as part of the Udacity Programming for Data Science nanodegree.
The script lets you explore bikeshare trip data for three US cities interactively
from the command line.


-- What it does --

You pick a city, an optional month filter, and an optional day of the week filter.
The script then loads the relevant data and prints out a bunch of stats like:

  - most common travel times (hour, day, month)
  - most popular stations and routes
  - total and average trip duration
  - user type and gender breakdown
  - birth year info where available

There's also a section with a few extra stats I added (top stations, longest trip, etc.)
and at the end it offers to show you the raw data 5 rows at a time if you want.


-- How to run it --

Make sure you have Python 3 installed, then just run:

    python bikeshare.py

You'll need the three csv files in the same folder as the script:
    chicago.csv
    new_york_city.csv
    washington.csv

The data files are not included in this repo because they're too large,
but you can get them from the Udacity project page.


-- Dependencies --

  pandas
  numpy

If you don't have them already:

    pip install pandas numpy


-- Notes --

Washington doesn't have gender or birth year data in the dataset,
so those sections are skipped automatically when you pick that city.

The input validation is case insensitive so typing "CHICAGO" or "chicago"
both work fine. If you enter something invalid it'll just ask again instead
of crashing.


-- Files --

  bikeshare.py   main script, run this
  README.txt     this file


-- Date --

May 2026