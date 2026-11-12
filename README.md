# BarbecueDB

A MongoDB and Tkinter course project for planning a barbecue. The desktop interface manages events, participants, meats and side dishes. The local workshop starts with fictional guests and events.

## Run the local workshop

Install MongoDB Community Server, mongosh and Python with Tk support. This setup was exercised with MongoDB 8.0.3, mongosh 2.3.4, Python 3.13.12, Tk 8.6 and PyMongo 4.19.0. Clone the repository and install the Python dependency in a virtual environment.

```powershell
git clone https://github.com/mevaser/barbecueDB.git
cd barbecueDB
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start a dedicated local server in its own terminal. The following PowerShell commands create a fresh data directory and bind the server to loopback. On macOS or Linux, use `mktemp -d` to create the directory and pass it to the same `mongod` options. The executables must be on your PATH, or invoked by their installed paths.

```powershell
$demoDir = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ("barbecue-workshop-" + [guid]::NewGuid()))
mongod --bind_ip 127.0.0.1 --port 27018 --dbpath $demoDir.FullName
```

In a second terminal, seed and open the workshop.

```powershell
$env:BARBECUE_MONGO_URI = 'mongodb://127.0.0.1:27018/barbecue_demo_local'
mongosh $env:BARBECUE_MONGO_URI --norc --file barbecueDB.js
.\.venv\Scripts\python.exe GUI.py
```

On POSIX shells, set the same value with `export BARBECUE_MONGO_URI=mongodb://127.0.0.1:27018/barbecue_demo_local`, then use `mongosh "$BARBECUE_MONGO_URI" --norc --file barbecueDB.js` and `.venv/bin/python GUI.py`.

The seed accepts a fresh local database named `barbecue_demo_<name>` and refuses a database that already contains any collection. It inserts a unique setup marker before writing the sample and marks the database ready when setup completes. To repeat the exercise, use the same commands with a fresh suffix. A failed or interrupted seed leaves its original database available for inspection. Stop the dedicated server with Ctrl+C in its terminal.

## Exercise the event workflow

1. Select an event to see its menu and participants. The interface looks up meat and side-dish IDs while preserving their order.
2. Create an event with a name, date, location and selections. Add a fictional user with meat preferences and favorite recipe IDs from the same form. Save the event and select it in the refreshed list.
3. Open **Edit Event**. Add another guest, select that guest and save. Event participants contain user IDs and name snapshots. The `users_with_history` view derives attendance from saved events.
4. Select the event and choose **Delete Event**. Cancel or confirm the deletion. The history and analytics views follow the resulting event records.

## Query the workshop

Open mongosh using the same connection URI. These views are evaluated against the current collections.

| Query | Meaning |
| --- | --- |
| `db.menu_popularity.find()` | Unwind menu entries, count references per meat ID and join the IDs to their labels. Counts are menu occurrences across events. Equal counts are ordered by meat label. |
| `db.recipe_times_by_type.find()` | Count recipes and average their cooking time in minutes within each recipe type. |
| `db.ingredient_frequency.find()` | Count occurrences of each ingredient name across recipe ingredient lists. |
| `db.users_with_history.find({ _id: "user_1" })` | Look up events containing this participant ID, exposing their IDs as the current event history. |

The original course explored MapReduce. MongoDB deprecated it in 5.0. The default workshop uses aggregation views. On a compatible local server, `mongosh <demo-uri> --norc --file legacy-mapreduce.js` runs an optional inline comparison of cooking-time averages. [MongoDB Map-Reduce documentation](https://www.mongodb.com/docs/manual/core/map-reduce/)

## Verify

Run `python tests/test_demo.py` from the activated virtual environment. The tests start a separate temporary mongod on a free loopback port, verify its process identity before writing, and create new database names for each test. They drive actual hidden Tk forms for create, edit, participant mapping, confirmed delete and lookups, and check seed refusal and connection errors. Set `MONGOD_BIN` and `MONGOSH_BIN` to the installed executables if they are outside PATH. The optional legacy compatibility test reports the behavior of the server under test.

## License

MIT. See [LICENSE](LICENSE).
