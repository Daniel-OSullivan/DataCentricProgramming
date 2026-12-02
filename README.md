# Data Centric Programming Assignment 2026

Name: Daniel O'Sullivan

Student Number: A00034166

# Assignment Proposal
My assignment will be collcting data on playing guitar and bass. I will record the date, time of day, minutes played, if I learned a new song or made one of my own, how many songs were played, if it was actual practice or just riffing


# Questions
1. Which days do i get the most practice in on
2. How does learning a new song or creating an original affect productivity and enjoyment
3. What time of day is mose common/most productive
# Data Dictionary

| Column Name | Data Type | Units | How It Is Measured |
|---|---|---|---|
| Date | Date | YYYY-MM-DD | The date on which the activity data was recorded. |
| Time of Day | String (Categorical) | None | The part of the day the session took place in: morning, afternoon or evening.|
| Day Type | String (Categorical) | None | The type of day: Work, college, or rest day |
| Instrument | String (Categorical)	| None | The instrument played during the session: guitar or bass.|
| Minutes Played | Integer | Minutes | The total time spent playing during the session, timed by me with a stopwatch or clock. |
| New Song or Original | String (Categorical) | None | Whether I learned a new song, wrote an original piece, or did neither during the session.|
| Songs Played | Integer | Songs | The number of songs I played all the way through during the session, counted by me. |
| Practice or Riffing | String (Categorical) | None | Whether the session was structured practice or casual riffing, as judged by me at the time.|
| Productivity | Integer | Rating (1-5) | My own rating of how productive the session felt, where 1 is not productive at all and 5 is extremely productive. |
| Enjoyment	| Integer | Rating (1-5) | My own rating of how much I enjoyed the session, where 1 is not enjoyable at all and 5 is extremely enjoyable. |

# Description of my project
A Python command line interface for cleaning, loading, querying, inserting and visualising music practice data using SQLite (music_data.db), CSV source data (Music_Practice.csv) and matplotlib.

# Instructions for use
Run the file and choose options 1 to 5:

## 1. Required setup 
Ensure python is downloaded alongside required libaries 'Pandas' and 'matplotlib'

## 2.Project Setup
Place the following files in the same project direactory
* music_practice.py
* Music_Practice.csv

# Navigating the Program

## 1: Data Cleanup info
* See what the cleaning step did (rows read, duplicates dropped, rows flagged, rows loaded)
* Also lists any flagged rows and the reason they were flagged

## 2: SQL questions
* Press 1 for: Which days do I get the most practice in on?
* Press 2 for: How does learning a new song or creating an original affect productivity and enjoyment?
* Press 3 for: What time of day is most common / most productive?
* The SQL is shown on screen along with its result table

## 3: Graph Data
* Press 1 to plot total and average minutes played for each type of day (bar charts)
* Press 2 to plot average productivity and enjoyment for new song / original / neither (grouped bar chart)
* Press 3 to plot how often I play at each time of day and how productive each time of day is (bar charts)
* Close the chart window to return to the menu

## 4: Input new data
* Follow the prompts to enter the date, time of day, day type, instrument, minutes played, new song or original, songs played, practice or riffing, productivity and enjoyment
* Each answer is checked and re-asked if it is invalid (wrong date format, a choice that isn't in the list, or a number out of range)
* The new row is added to the end of Music_Practice.csv and the database is reloaded straight away

## 5: Quit
* Press 5 to exit the application

# List of files in the project

## Files & description
| File | Description |
| `music_practice.py` | Main Python script allowing forcleaning, querying, graphing and inserting practice data. |
| `Music_Practice.csv` | CSV file containing the practice sessions. New rows added from the menu are saved here. |
| `music_data.db` | SQLite database file storing the sessions table. Created automatically when the program runs. |
| `README.md` | Project documentation for the assignment. |



# References
- [Item 1](https://www.youtube.com/watch?v=vvKMxsee5uo) 
* Error checking tutorial 
- [Item 2](https://www.youtube.com/watch?v=-Wvt7lWxzf4)
* Installing and setting up matplotlib
- [Item 3](https://www.youtube.com/watch?v=D4VlmL3G4_o)
* Basic matplotlib function and uses

# What I am most proud of in the assignment
Im most proud of my progress in learning how to code and build projects with python, being able to use an SQLite3 database `music_data.db`, `pandas` for filtering and cleaning data, and `matplotlib` for visualising my data, all inside a an easy to use and navigate menu. This is a project ive showed off to my older brother who is aslo in a computer science adjacent course and told me i should be very proud of it. Also, I showed 2 of the new songs I created while making this project and are now part of our setlist

# What I learned
Completing this project helped me build practical skills working with SQLite3, pandas and matplotlib inside a command line interface in Python. I learned how to clean data as it is loaded (checking types, handling missing values and flagging out-of-range values), how to load a table into a DataFrame to plot it, and also got a better understanding of validating user input and keeping a menu loop working when someone types something unexpected.

# Reflection 
If I did this again, I would add a way to edit or delete a row from inside the program, since at the moment a mistake in an added row can only be fixed by opening data.csv directly. I would also add a graph of my progress over time, which I left out to keep the project focused on my three questions.

# Pictures and Videos
[Dissapear](18930.jpg)
This is one of the original songs i made while doing this project which my band loved
