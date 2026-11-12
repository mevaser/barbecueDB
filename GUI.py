import os
import re
import atexit
import tkinter as tk
from tkinter import messagebox
from pymongo import MongoClient, ReturnDocument
from pymongo.errors import PyMongoError

# ---------------------------
# Database Connection
# ---------------------------
_mongo_client = None
_client_uri = None


@atexit.register
def close_connection():
    global _mongo_client, _client_uri
    if _mongo_client is not None:
        _mongo_client.close()
    _mongo_client = None
    _client_uri = None


def connect_to_mongo():
    global _mongo_client, _client_uri
    uri = os.environ.get("BARBECUE_MONGO_URI", "mongodb://127.0.0.1:27018/barbecue_demo_local")
    if not re.fullmatch(r"mongodb://(?:127\.0\.0\.1|localhost|\[::1\])(?::[0-9]+)?/barbecue_demo_[a-z0-9_]{1,32}", uri):
        messagebox.showerror("Database configuration", "Set BARBECUE_MONGO_URI to a local barbecue_demo_<name> database.")
        return None
    try:
        if uri != _client_uri:
            close_connection()
            _mongo_client = MongoClient(uri, serverSelectionTimeoutMS=2000, connectTimeoutMS=2000,
                                        socketTimeoutMS=4000, directConnection=True)
            _client_uri = uri
        db = _mongo_client.get_default_database()
        db.command("ping")
        if db.demo_setup.find_one({"_id": "workshop-v1", "ready": True}, {"_id": 1}):
            return db
        messagebox.showerror("Database setup", "The selected demo is not ready. Initialize a fresh database with barbecueDB.js.")
    except (PyMongoError, ValueError):
        messagebox.showerror("Database unavailable", "Could not reach the local MongoDB demo. Check the server, port and database name.")
    return None


def next_id(db, kind):
    field = {"user": "userSequence", "event": "eventSequence"}[kind]
    counter = db.demo_setup.find_one_and_update(
        {"_id": "workshop-v1", "ready": True}, {"$inc": {field: 1}}, return_document=ReturnDocument.AFTER)
    if counter is None:
        raise ValueError("The demo database is not initialized.")
    return f"{kind}_{counter[field]}"


def lookup_labels(db, collection, field, identifiers):
    values = {row["_id"]: row[field] for row in db[collection].find({"_id": {"$in": identifiers}}, {field: 1})}
    return [values.get(identifier, identifier) for identifier in identifiers]


def refresh_participants(db, listbox, mapping, selected_ids=()):
    selected = set(selected_ids)
    selected.update(mapping[i][0] for i in listbox.curselection())
    listbox.delete(0, tk.END)
    mapping.clear()
    for i, row in enumerate(db.users.find({}, {"name": 1}).sort("_id", 1)):
        mapping[i] = (row["_id"], row["name"])
        listbox.insert(tk.END, row["name"])
        if row["_id"] in selected:
            listbox.selection_set(i)


# ---------------------------
# User Management
# ---------------------------
def add_user_window(refresh_users_list):
    db = connect_to_mongo()
    if db is None:
        return

    # Prepare lists and mappings for preferences and favorite recipes.
    # For preferences, we pull the "type" field from the meats collection.
    meats_list = []
    for meat in db["meats"].find({}, {"type": 1, "_id": 0}):
        meats_list.append(meat["type"])

    # For favorite recipes, we pull recipe documents (to store _id values).
    favorite_recipes_mapping = {}
    favorite_recipes_list = []
    recipes_cursor = list(db["recipes"].find({}, {"_id": 1, "name": 1}))
    for i, recipe in enumerate(recipes_cursor):
        favorite_recipes_list.append(recipe["name"])
        favorite_recipes_mapping[i] = recipe["_id"]

    def save_user_to_mongo():
        user_name = user_name_entry.get().strip()
        if not user_name:
            messagebox.showerror("Error", "User name must be filled!")
            return

        # Get selected preferences (meats). The displayed text is the meat type.
        selected_pref_indices = preferences_listbox.curselection()
        selected_preferences = [preferences_listbox.get(i) for i in selected_pref_indices]

        # Get selected favorite recipes by mapping the index to the recipe _id.
        selected_recipe_indices = favorite_recipes_listbox.curselection()
        selected_fav_recipes = [favorite_recipes_mapping[i] for i in selected_recipe_indices]

        user_data = {
            "name": user_name,
            "preferences": selected_preferences,
            "favorite_recipes": selected_fav_recipes
        }

        try:
            new_id = next_id(db, "user")
            user_data["_id"] = new_id
            db["users"].insert_one(user_data)
            messagebox.showinfo("Success", f"User '{user_name}' added with _id: {new_id}!")
            user_name_entry.delete(0, tk.END)
            # Clear selections in the listboxes
            preferences_listbox.selection_clear(0, tk.END)
            favorite_recipes_listbox.selection_clear(0, tk.END)
            refresh_users_list()  # Refresh the users listbox to include the new user
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add user: {e}")

    # Create the Add User window
    add_user_win = tk.Toplevel()
    add_user_win.title("Add User")

    tk.Label(add_user_win, text="User Name:").grid(row=0, column=0, sticky=tk.W)
    user_name_entry = tk.Entry(add_user_win, width=30)
    user_name_entry.grid(row=0, column=1, pady=5)

    # Create a Listbox for Preferences (meats)
    tk.Label(add_user_win, text="Preferences (select meats):").grid(row=1, column=0, sticky=tk.W)
    preferences_listbox = tk.Listbox(add_user_win, selectmode=tk.MULTIPLE, width=30, height=5, exportselection=False)
    preferences_listbox.grid(row=1, column=1, pady=5)
    for pref in meats_list:
        preferences_listbox.insert(tk.END, pref)

    # Create a Listbox for Favorite Recipes
    tk.Label(add_user_win, text="Favorite Recipes (select recipes):").grid(row=2, column=0, sticky=tk.W)
    favorite_recipes_listbox = tk.Listbox(add_user_win, selectmode=tk.MULTIPLE, width=30, height=5, exportselection=False)
    favorite_recipes_listbox.grid(row=2, column=1, pady=5)
    for recipe in favorite_recipes_list:
        favorite_recipes_listbox.insert(tk.END, recipe)

    # Attendance history is derived from events by the users_with_history view.

    tk.Button(add_user_win, text="Save User", command=save_user_to_mongo)\
        .grid(row=3, column=1, sticky=tk.E, pady=10, padx=5)
    tk.Button(add_user_win, text="Exit", command=add_user_win.destroy)\
        .grid(row=3, column=0, sticky=tk.W, pady=10, padx=5)


# ---------------------------
# Create New Event Window (Updated)
# ---------------------------
def create_event_window(on_saved=None):
    db = connect_to_mongo()
    if db is None:
        return

    # Create mapping dictionaries for meats and side dishes.
    meats_mapping = {}
    additions_mapping = {}

    create_event_win = tk.Toplevel()
    create_event_win.title("Create Event")

    tk.Label(create_event_win, text="New event").grid(row=0, column=0, columnspan=2, pady=5)

    tk.Label(create_event_win, text="Event Name:").grid(row=1, column=0, sticky=tk.W)
    event_name_entry = tk.Entry(create_event_win, width=30)
    event_name_entry.grid(row=1, column=1, pady=5)

    tk.Label(create_event_win, text="Event Date:").grid(row=2, column=0, sticky=tk.W)
    event_date_entry = tk.Entry(create_event_win, width=30)
    event_date_entry.grid(row=2, column=1, pady=5)

    tk.Label(create_event_win, text="Event Location:").grid(row=3, column=0, sticky=tk.W)
    event_location_entry = tk.Entry(create_event_win, width=30)
    event_location_entry.grid(row=3, column=1, pady=5)

    # ---------------------------
    # Meats Listbox: Query the 'meats' collection
    # ---------------------------
    tk.Label(create_event_win, text="Select Meats:").grid(row=4, column=0, sticky=tk.W)
    meats_listbox = tk.Listbox(create_event_win, selectmode=tk.MULTIPLE, width=30, height=5, exportselection=False)
    meats_listbox.grid(row=4, column=1, pady=5)
    for i, meat in enumerate(db["meats"].find({}, {"_id": 1, "type": 1})):
        meats_listbox.insert(tk.END, meat["type"])
        meats_mapping[i] = meat["_id"]

    # ---------------------------
    # Side Dishes Listbox: (unchanged)
    # ---------------------------
    tk.Label(create_event_win, text="Select Side Dishes:").grid(row=5, column=0, sticky=tk.W)
    side_dishes_listbox = tk.Listbox(create_event_win, selectmode=tk.MULTIPLE, width=30, height=5, exportselection=False)
    side_dishes_listbox.grid(row=5, column=1, pady=5)
    for i, addition in enumerate(db["additions"].find({}, {"_id": 1, "name": 1})):
        side_dishes_listbox.insert(tk.END, addition["name"])
        additions_mapping[i] = addition["_id"]

    # ---------------------------
    # Participants Listbox: (unchanged)
    # ---------------------------
    tk.Label(create_event_win, text="Select Participants:").grid(row=6, column=0, sticky=tk.W)
    users_listbox = tk.Listbox(create_event_win, selectmode=tk.MULTIPLE, width=30, height=5, exportselection=False)
    users_listbox.grid(row=6, column=1, pady=5)
    users_mapping = {}
    def refresh_users():
        refresh_participants(db, users_listbox, users_mapping)
    refresh_users()

    def save_event_to_mongo():
        event_name = event_name_entry.get().strip()
        event_date = event_date_entry.get().strip()
        event_location = event_location_entry.get().strip()

        if not event_name or not event_date or not event_location:
            messagebox.showerror("Error", "All fields must be filled!")
            return

        # Get the selected meat IDs
        selected_meat_indices = meats_listbox.curselection()
        selected_meats = [meats_mapping[i] for i in selected_meat_indices]

        # Get the selected side dishes
        selected_addition_indices = side_dishes_listbox.curselection()
        selected_side_dishes = [additions_mapping[i] for i in selected_addition_indices]

        selected_users = [users_mapping[i] for i in users_listbox.curselection()]

        participants_data = [{"user_id": uid, "name": uname} for (uid, uname) in selected_users]

        event_data = {
            "name": event_name,
            "date": event_date,
            "location": event_location,
            "menu": {
                "meats": selected_meats,
                "side_dishes": selected_side_dishes
            },
            "participants": participants_data
        }

        try:
            event_data["_id"] = next_id(db, "event")
            db["events"].insert_one(event_data)
            messagebox.showinfo("Success", "Event saved to MongoDB!")
            create_event_win.destroy()
            if on_saved:
                on_saved()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save event: {e}")

    tk.Button(create_event_win, text="Add User", command=lambda: add_user_window(refresh_users))\
        .grid(row=7, column=0, sticky=tk.W, pady=10, padx=5)
    tk.Button(create_event_win, text="Save to Mongo", command=save_event_to_mongo)\
        .grid(row=7, column=1, sticky=tk.E, pady=10, padx=5)
    tk.Button(create_event_win, text="Exit", command=create_event_win.destroy)\
        .grid(row=8, column=0, sticky=tk.W, pady=10, padx=5)

# ---------------------------
# Global Mapping for Events
# ---------------------------
event_mapping = {}

# ---------------------------
# Refresh, Delete, and Edit Functions
# ---------------------------
def refresh_events_list(events_listbox, details_text):
    db = connect_to_mongo()
    if db is None:
        return
    events_listbox.delete(0, tk.END)
    global event_mapping
    event_mapping = {}
    events = list(db["events"].find())
    for i, event in enumerate(events):
        display_text = f"{event['_id']} - {event.get('name', '')}"
        events_listbox.insert(tk.END, display_text)
        event_mapping[i] = event["_id"]
    # Clear the details box
    details_text.config(state=tk.NORMAL)
    details_text.delete("1.0", tk.END)
    details_text.insert(tk.END, "Select an event to view details.")
    details_text.config(state=tk.DISABLED)

def delete_selected_event(events_listbox, details_text):
    selected = events_listbox.curselection()
    if not selected:
        messagebox.showerror("Error", "Please select an event to delete!")
        return
    index = selected[0]
    event_id = event_mapping.get(index)
    if not event_id:
        messagebox.showerror("Error", "Selected event not found!")
        return
    confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this event?")
    if not confirm:
        return
    db = connect_to_mongo()
    if db is None:
        return
    try:
        db["events"].delete_one({"_id": event_id})
        messagebox.showinfo("Success", "Event deleted successfully!")
        refresh_events_list(events_listbox, details_text)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to delete event: {e}")

def edit_selected_event(events_listbox, details_text):
    selected = events_listbox.curselection()
    if not selected:
        messagebox.showerror("Error", "Please select an event to edit!")
        return
    index = selected[0]
    event_id = event_mapping.get(index)
    if not event_id:
        messagebox.showerror("Error", "Selected event not found!")
        return
    edit_event_window(event_id, events_listbox, details_text)

# ---------------------------
# Edit Event Window (Updated)
# ---------------------------
def edit_event_window(event_id, events_listbox, details_text):
    db = connect_to_mongo()
    if db is None:
        return
    event = db["events"].find_one({"_id": event_id})
    if not event:
        messagebox.showerror("Error", "Event not found!")
        return

    edit_win = tk.Toplevel()
    edit_win.title("Edit Event")

    tk.Label(edit_win, text=f"Editing Event ID: {event_id}").grid(row=0, column=0, columnspan=2, pady=5)

    # Event Name
    tk.Label(edit_win, text="Event Name:").grid(row=1, column=0, sticky=tk.W)
    event_name_entry = tk.Entry(edit_win, width=30)
    event_name_entry.grid(row=1, column=1, pady=5)
    event_name_entry.insert(0, event.get("name", ""))

    # Event Date
    tk.Label(edit_win, text="Event Date:").grid(row=2, column=0, sticky=tk.W)
    event_date_entry = tk.Entry(edit_win, width=30)
    event_date_entry.grid(row=2, column=1, pady=5)
    event_date_entry.insert(0, event.get("date", ""))

    # Event Location
    tk.Label(edit_win, text="Event Location:").grid(row=3, column=0, sticky=tk.W)
    event_location_entry = tk.Entry(edit_win, width=30)
    event_location_entry.grid(row=3, column=1, pady=5)
    event_location_entry.insert(0, event.get("location", ""))

    # Create mapping dictionaries for meats, side dishes, and users.
    meats_mapping = {}
    additions_mapping = {}
    users_mapping = {}

    # ---------------------------
    # Meats Listbox: Query the 'meats' collection
    # ---------------------------
    tk.Label(edit_win, text="Select Meats:").grid(row=4, column=0, sticky=tk.W)
    meats_listbox = tk.Listbox(edit_win, selectmode=tk.MULTIPLE, width=30, height=5, exportselection=False)
    meats_listbox.grid(row=4, column=1, pady=5)
    meats = list(db["meats"].find({}, {"_id": 1, "type": 1}))
    current_meat_ids = event.get("menu", {}).get("meats", [])
    for i, meat in enumerate(meats):
        meats_listbox.insert(tk.END, meat["type"])
        meats_mapping[i] = meat["_id"]
        if meat["_id"] in current_meat_ids:
            meats_listbox.selection_set(i)

    # ---------------------------
    # Side Dishes Listbox: (unchanged)
    # ---------------------------
    tk.Label(edit_win, text="Select Side Dishes:").grid(row=5, column=0, sticky=tk.W)
    side_dishes_listbox = tk.Listbox(edit_win, selectmode=tk.MULTIPLE, width=30, height=5, exportselection=False)
    side_dishes_listbox.grid(row=5, column=1, pady=5)
    additions = list(db["additions"].find({}, {"_id": 1, "name": 1}))
    current_addition_ids = event.get("menu", {}).get("side_dishes", [])
    for i, addition in enumerate(additions):
        side_dishes_listbox.insert(tk.END, addition["name"])
        additions_mapping[i] = addition["_id"]
        if addition["_id"] in current_addition_ids:
            side_dishes_listbox.selection_set(i)

    # ---------------------------
    # Participants Listbox: (unchanged)
    # ---------------------------
    tk.Label(edit_win, text="Select Participants:").grid(row=6, column=0, sticky=tk.W)
    users_listbox = tk.Listbox(edit_win, selectmode=tk.MULTIPLE, width=30, height=5, exportselection=False)
    users_listbox.grid(row=6, column=1, pady=5)
    def refresh_users():
        refresh_participants(db, users_listbox, users_mapping)
    current_user_ids = [participant["user_id"] for participant in event.get("participants", [])]
    refresh_participants(db, users_listbox, users_mapping, current_user_ids)

    tk.Button(edit_win, text="Add User", command=lambda: add_user_window(refresh_users))\
        .grid(row=7, column=0, sticky=tk.W, pady=10, padx=5)

    def save_edited_event():
        new_name = event_name_entry.get().strip()
        new_date = event_date_entry.get().strip()
        new_location = event_location_entry.get().strip()
        selected_meat_indices = meats_listbox.curselection()
        selected_meats = [meats_mapping[i] for i in selected_meat_indices]
        selected_addition_indices = side_dishes_listbox.curselection()
        selected_side_dishes = [additions_mapping[i] for i in selected_addition_indices]
        selected_user_indices = users_listbox.curselection()
        selected_users = [users_mapping[i] for i in selected_user_indices]
        participants_data = [{"user_id": uid, "name": uname} for (uid, uname) in selected_users]

        if not new_name or not new_date or not new_location:
            messagebox.showerror("Error", "All fields must be filled!")
            return

        update_data = {
            "name": new_name,
            "date": new_date,
            "location": new_location,
            "menu": {
                "meats": selected_meats,
                "side_dishes": selected_side_dishes
            },
            "participants": participants_data
        }
        try:
            result = db["events"].update_one({"_id": event_id}, {"$set": update_data})
            if not result.matched_count:
                messagebox.showerror("Edit event", "This event no longer exists.")
                edit_win.destroy()
                refresh_events_list(events_listbox, details_text)
                return
            messagebox.showinfo("Success", "Event updated successfully!")
            edit_win.destroy()
            refresh_events_list(events_listbox, details_text)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update event: {e}")

    tk.Button(edit_win, text="Save Changes", command=save_edited_event)\
        .grid(row=8, column=1, sticky=tk.E, pady=10, padx=5)
    tk.Button(edit_win, text="Exit", command=edit_win.destroy)\
        .grid(row=8, column=0, sticky=tk.W, pady=10, padx=5)


# ---------------------------
# Main Window: Event List and Details
# ---------------------------
def main_window():
    root = tk.Tk()
    root.title("Event Management")

    # Main frame holds two subframes: left for list & buttons, right for event details
    main_frame = tk.Frame(root)
    main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    # Left frame for the events list and buttons
    left_frame = tk.Frame(main_frame)
    left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    tk.Label(left_frame, text="All Events:").pack(pady=5)
    events_listbox = tk.Listbox(left_frame, width=50, height=15)
    events_listbox.pack(pady=5)

    # Button frame for list operations
    button_frame = tk.Frame(left_frame)
    button_frame.pack(pady=10)

    tk.Button(button_frame, text="Refresh Events", command=lambda: refresh_events_list(events_listbox, details_text)).grid(row=0, column=0, padx=5)
    tk.Button(button_frame, text="Create Event", command=lambda: create_event_window(lambda: refresh_events_list(events_listbox, details_text))).grid(row=0, column=1, padx=5)
    tk.Button(button_frame, text="Edit Event", command=lambda: edit_selected_event(events_listbox, details_text)).grid(row=0, column=2, padx=5)
    tk.Button(button_frame, text="Delete Event", command=lambda: delete_selected_event(events_listbox, details_text)).grid(row=0, column=3, padx=5)
    tk.Button(button_frame, text="Exit", command=root.destroy).grid(row=0, column=4, padx=5)

    # Right frame for event details
    right_frame = tk.Frame(main_frame)
    right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))

    tk.Label(right_frame, text="Event Details:").pack(pady=5)
    details_text = tk.Text(right_frame, wrap=tk.WORD, width=40, height=20)
    details_text.pack(fill=tk.BOTH, expand=True)
    details_text.config(state=tk.DISABLED)

    # Function to update the details box when an event is selected.
    def update_event_details(event):
        selection = events_listbox.curselection()
        if not selection:
            details_text.config(state=tk.NORMAL)
            details_text.delete("1.0", tk.END)
            details_text.insert(tk.END, "No event selected.")
            details_text.config(state=tk.DISABLED)
            return
        index = selection[0]
        event_id = event_mapping.get(index)
        if not event_id:
            details_text.config(state=tk.NORMAL)
            details_text.delete("1.0", tk.END)
            details_text.insert(tk.END, "Event not found!")
            details_text.config(state=tk.DISABLED)
            return

        db = connect_to_mongo()
        if db is None:
            details_text.config(state=tk.NORMAL)
            details_text.delete("1.0", tk.END)
            details_text.insert(tk.END, "Error connecting to database!")
            details_text.config(state=tk.DISABLED)
            return

        event_data = db["events"].find_one({"_id": event_id})
        if not event_data:
            details_text.config(state=tk.NORMAL)
            details_text.delete("1.0", tk.END)
            details_text.insert(tk.END, "Event not found in database!")
            details_text.config(state=tk.DISABLED)
            return

        # Format the event details.
        details_str = f"Event ID: {event_data.get('_id', '')}\n"
        details_str += f"Name: {event_data.get('name', '')}\n"
        details_str += f"Date: {event_data.get('date', '')}\n"
        details_str += f"Location: {event_data.get('location', '')}\n\n"
        details_str += "Menu:\n"
        menu = event_data.get("menu", {})

        # Preserve menu order when resolving stored IDs or legacy labels.
        meats = menu.get("meats", [])
        meats = lookup_labels(db, "meats", "type", meats)
        details_str += "  Meats: " + ", ".join(meats) + "\n"

        # Process side dishes similarly.
        side_dishes = menu.get("side_dishes", [])
        side_dishes = lookup_labels(db, "additions", "name", side_dishes)
        details_str += "  Side Dishes: " + ", ".join(side_dishes) + "\n\n"

        participants = event_data.get("participants", [])
        details_str += "Participants: " + ", ".join([p.get("name", "") for p in participants]) + "\n"

        details_text.config(state=tk.NORMAL)
        details_text.delete("1.0", tk.END)
        details_text.insert(tk.END, details_str)
        details_text.config(state=tk.DISABLED)

    # Bind selection changes to update the details box.
    events_listbox.bind('<<ListboxSelect>>', update_event_details)

    # Initially load events into the list and clear the details box.
    refresh_events_list(events_listbox, details_text)

    root.mainloop()

if __name__ == "__main__":
    main_window()
