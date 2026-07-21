# DevLog

#### Video Demo: YOUR_VIDEO_URL
https://youtu.be/L51_xgp1o9w
#### Description

DevLog is a web application for students and developers who want to record,
review, and manage their programming studies. The application was created as
my final project for CS50x. Its main purpose is to make daily learning progress
visible. Users can register an account, log in, add study records, edit or
delete those records, filter their history by technical category, view
aggregated study time, and manage learning goals.

I selected this idea because programming students often study several
technologies at the same time. For example, one day may include Python and
Flask, while another day may include AWS, SQL, or algorithms. Notes may be
spread across notebooks, text files, and different online services. DevLog
provides one place where a user can save the subject, category, duration, date,
and notes for each study session.

The application was built with Python and Flask on the server side. SQLite is
used for permanent storage. HTML and Jinja are used to generate pages, CSS and
Bootstrap are used for presentation and responsive layout, and JavaScript is
used for confirmation dialogs and live character counting.

## Main Features

Users can create an account with a unique username and password. Passwords are
not saved as plain text. Werkzeug's password hashing functions are used to
generate and verify password hashes.

After logging in, the user sees a dashboard. The dashboard displays the total
number of study records, total study time, number of unfinished goals, five
recent study records, and study time grouped by category.

The Add Log page lets a user enter a title, category, study duration, study
date, and optional notes. Both HTML validation and server-side Python
validation are used. The server checks that the title exists, the category is
allowed, the duration is a positive integer, the duration is not greater than
one day, the date is valid, and the note is within the character limit.

The History page displays all records belonging to the currently logged-in
user. The user can filter the list by category. The displayed record count and
total duration are recalculated for the filtered result. Each record can be
edited or deleted.

The Goals page lets users create learning goals with a title, target duration,
and optional deadline. A goal can be marked as completed, returned to an
unfinished state, or deleted.

## File Structure

`app.py` contains the Flask application. It defines configuration, database
access, helper functions, authentication, dashboard queries, study record
routes, and goal routes. The `login_required` decorator protects routes that
should only be available to authenticated users.

`schema.sql` defines the SQLite database. The `users` table stores account
information. The `study_logs` table stores each learning session. The `goals`
table stores user-created learning goals. Foreign keys associate records and
goals with the correct user. Indexes were added for user IDs, dates, and
categories because those columns are frequently used in queries.

`requirements.txt` lists the Python packages required to run the project.

The `templates` directory contains Jinja templates. `layout.html` contains the
common navigation bar, flash messages, footer, Bootstrap imports, and page
blocks. `register.html` and `login.html` provide authentication forms.
`index.html` contains the dashboard. `add.html` and `edit.html` contain study
record forms. `history.html` displays study records and their action buttons.
`goals.html` contains both the goal creation form and goal list.

The `static` directory contains browser-side files. `styles.css` contains the
custom layout, cards, dashboard, goal, table, and responsive styles.
`script.js` displays confirmation dialogs before destructive operations and
updates textarea character counters.

## Database Design

I chose to store purchases or totals as individual study records rather than
saving a single total value. This means the application can calculate totals
from the original data and still preserve a complete history.

Every study record and goal includes a `user_id`. All update and delete queries
check both the record ID and the current session's user ID. This prevents a
logged-in user from changing another user's data by manually modifying a URL.

The `minutes` columns use integer values instead of floating-point hours. This
avoids values such as 1.499999 hours and makes calculations predictable. The
application converts total minutes into readable hours and minutes only when
displaying the result.

The goal completion state is stored as either 0 or 1. SQLite does not have a
separate Boolean storage class, so a CHECK constraint ensures that no other
value is accepted.

## Security and Validation

Passwords are hashed with Werkzeug. SQL queries use placeholders instead of
building SQL statements through string concatenation. The application validates
all important form values on the server because browser-side restrictions can
be modified using developer tools.

Flask-Session stores session information on the server. The session contains
the authenticated user's database ID. Routes that access private data use the
`login_required` decorator.

Delete operations use POST requests rather than GET requests. JavaScript asks
the user for confirmation, while the server still verifies ownership before
deleting a record.

## Design Decisions

The application uses a single dashboard rather than separate statistics pages
because the most useful information should be visible immediately after login.
Study records and goals are separate database tables because they represent
different concepts and have different fields.

Categories are defined in one Python list. The same list is used to generate
HTML options and validate submitted values. This avoids duplicating category
definitions in multiple files.

I used Bootstrap for the responsive grid, navigation bar, forms, buttons, and
tables, while custom CSS gives DevLog its own visual identity. The interface
works on desktop and mobile widths.

## Running the Project

Install the dependencies:

```bash
pip install -r requirements.txt

Create the database for a new installation:

sqlite3 devlog.db < schema.sql

Start the Flask development server:

flask run

Open the URL displayed in the terminal, register an account, and begin adding
study records.

AI Use Disclosure

Generative AI was used as a planning and coding assistant during development.
It helped propose project structure, explain Flask and SQL concepts, and review
draft code. I reviewed, tested, modified, and studied the generated suggestions
and can explain the application's routes, database tables, validation, and user
interface.


