"""Exercise real Tk callbacks and MongoDB queries on a dedicated, temporary server."""
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import tkinter as tk
import unittest
from unittest.mock import patch
from uuid import uuid4

from pymongo import MongoClient
from pymongo.errors import PyMongoError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import GUI


def shell(connection, script, expect_success=True):
    result = subprocess.run([os.environ.get("MONGOSH_BIN", "mongosh"), connection, "--norc", "--quiet",
                             "--file", str(ROOT / script)], capture_output=True, text=True, timeout=25)
    if (result.returncode == 0) != expect_success:
        raise AssertionError(f"{script} returned {result.returncode}: {result.stderr[-600:]}")
    return result.stdout + result.stderr


def named_button(window, label):
    return next(widget for widget in window.winfo_children()
                if isinstance(widget, tk.Button) and widget.cget("text") == label)


class Workshop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        binary = os.environ.get("MONGOD_BIN") or shutil.which("mongod")
        if not binary or not (os.environ.get("MONGOSH_BIN") or shutil.which("mongosh")):
            raise unittest.SkipTest("Install mongod and mongosh or set MONGOD_BIN and MONGOSH_BIN.")
        folder = tempfile.TemporaryDirectory(prefix="barbecuedb-smoke-")
        cls.addClassCleanup(folder.cleanup)
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        cls.base = f"mongodb://127.0.0.1:{port}/"
        proc = subprocess.Popen([binary, "--bind_ip", "127.0.0.1", "--port", str(port),
                                 "--dbpath", folder.name, "--logpath", str(Path(folder.name) / "mongod.log")],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        def stop():
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=20)
        cls.addClassCleanup(stop)
        cls.client = MongoClient(cls.base, directConnection=True, serverSelectionTimeoutMS=350)
        cls.addClassCleanup(cls.client.close)
        for _ in range(60):
            if proc.poll() is not None:
                raise RuntimeError("The private MongoDB process failed to start.")
            try:
                if cls.client.admin.command("serverStatus")["pid"] != proc.pid:
                    raise RuntimeError("Unexpected database process on the allocated port.")
                break
            except PyMongoError:
                time.sleep(0.15)
        else:
            raise RuntimeError("The private MongoDB server did not become ready.")
        print("Isolated MongoDB", cls.client.server_info()["version"], flush=True)

    def setUp(self):
        self.name = "barbecue_demo_" + uuid4().hex[:10]
        self.uri = self.base + self.name
        self.db = self.client[self.name]
        shell(self.uri, "barbecueDB.js")
        self.addCleanup(GUI.close_connection)

    def test_seed_guards_and_reports(self):
        self.assertEqual(self.db.events.count_documents({}), 4)
        self.assertEqual(self.db.users.count_documents({}), 5)
        self.assertEqual(self.db.recipes.count_documents({}), 8)
        self.assertEqual(self.db.users.find_one({"_id": "user_1"})["name"], "Demo Guest A")
        self.assertEqual(self.db.menu_popularity.count_documents({}), 7)
        self.assertEqual(sum(row["count"] for row in self.db.menu_popularity.find()), 7)
        self.assertEqual(self.db.recipe_times_by_type.find_one({"_id":"Beef"})["averageMinutes"],
                         sum(row["cooking_time"] for row in self.db.recipes.find({"type":"Beef"})) /
                         self.db.recipes.count_documents({"type":"Beef"}))
        for recipe in self.db.recipes.find():
            self.assertIsNotNone(self.db.meats.find_one({"_id": recipe["meat_id"], "recipes": recipe["_id"]}))
        before = list(self.db.demo_setup.find())
        self.assertIn("already contains", shell(self.uri, "barbecueDB.js", False))
        self.assertEqual(list(self.db.demo_setup.find()), before)
        unowned = self.db.name + "_filled"
        self.client[unowned].keep.insert_one({"_id": "sentinel"})
        self.assertIn("already contains", shell(self.base + unowned, "barbecueDB.js", False))
        self.assertEqual(self.client[unowned].list_collection_names(), ["keep"])
        wrong = "unrelated_empty"
        self.assertIn("explicitly named", shell(self.base + wrong, "barbecueDB.js", False))
        self.assertEqual(self.client[wrong].list_collection_names(), [])

    def test_real_gui_crud_and_lookups(self):
        with patch.dict(os.environ, {"BARBECUE_MONGO_URI": self.uri}), patch.object(GUI, "messagebox") as dialogs:
            root = tk.Tk()
            root.withdraw()
            self.addCleanup(root.destroy)
            class HiddenWindow(tk.Toplevel):
                def __init__(self, *args, **kwargs):
                    super().__init__(*args, **kwargs)
                    self.withdraw()
            def toplevel(title):
                return next(w for w in root.winfo_children() if isinstance(w, HiddenWindow) and w.title() == title)
            users = self.db.users.count_documents({})
            with patch.object(GUI.tk, "Toplevel", HiddenWindow):
                events = tk.Listbox(root)
                details = tk.Text(root)
                GUI.create_event_window(lambda: GUI.refresh_events_list(events, details))
                create = toplevel("Create Event")
                for i, value in enumerate(["Practice test", "2030-06-03", "Test Pavilion"], start=1):
                    create.grid_slaves(row=i, column=1)[0].insert(0, value)
                for row in (4, 5, 6):
                    create.grid_slaves(row=row, column=1)[0].selection_set(0)
                named_button(create, "Save to Mongo").invoke()
                saved = self.db.events.find_one({"name": "Practice test"})
                self.assertEqual(events.size(), 5)
                self.assertEqual(saved["participants"], [{"user_id":"user_1","name":"Demo Guest A"}])
                self.assertEqual(GUI.lookup_labels(self.db, "meats", "type", saved["menu"]["meats"]), ["Picanha"])
                self.assertEqual(GUI.lookup_labels(self.db, "additions", "name", saved["menu"]["side_dishes"]), ["Chimichurri"])
                self.assertEqual(self.db.menu_popularity.find_one({"meat":"Picanha"})["count"], 2)
                GUI.edit_event_window(saved["_id"], events, details)
                edit = toplevel("Edit Event")
                named_button(edit, "Add User").invoke()
                add = toplevel("Add User")
                add.grid_slaves(row=0, column=1)[0].insert(0, "Demo Guest F")
                add.grid_slaves(row=1, column=1)[0].selection_set(0)
                add.grid_slaves(row=2, column=1)[0].selection_set(0)
                named_button(add, "Save User").invoke()
                self.assertEqual(self.db.users.count_documents({}), users + 1)
                choices = edit.grid_slaves(row=6, column=1)[0]
                selected = choices.get(0, tk.END).index("Demo Guest F")
                choices.selection_set(selected)
                named_button(edit, "Save Changes").invoke()
                updated = self.db.events.find_one({"_id":saved["_id"]})
                self.assertEqual([p["user_id"] for p in updated["participants"]], ["user_1","user_6"])
                self.assertEqual(self.db.users_with_history.find_one({"_id":"user_6"})["event_history"], [saved["_id"]])
                pos = next(i for i, event_id in GUI.event_mapping.items() if event_id == saved["_id"])
                events.selection_set(pos)
                dialogs.askyesno.return_value = False
                GUI.delete_selected_event(events, details)
                self.assertIsNotNone(self.db.events.find_one({"_id":saved["_id"]}))
                dialogs.askyesno.return_value = True
                GUI.delete_selected_event(events, details)
                self.assertIsNone(self.db.events.find_one({"_id":saved["_id"]}))
                self.assertEqual(self.db.users_with_history.find_one({"_id":"user_6"})["event_history"], [])
                self.assertEqual(self.db.menu_popularity.find_one({"meat":"Picanha"})["count"], 1)
                dialogs.showerror.assert_not_called()

    def test_unseeded_and_unreachable(self):
        missing = self.base + "barbecue_demo_unseeded"
        with patch.object(GUI, "messagebox") as dialogs, patch.dict(os.environ, {"BARBECUE_MONGO_URI": missing}):
            self.assertIsNone(GUI.connect_to_mongo())
            self.assertEqual(dialogs.showerror.call_args.args[0], "Database setup")
            # Reserve a port without listening so the connection really fails.
            with socket.socket() as unused:
                unused.bind(("127.0.0.1", 0))
                os.environ["BARBECUE_MONGO_URI"] = f"mongodb://127.0.0.1:{unused.getsockname()[1]}/barbecue_demo_absent"
                started = time.monotonic()
                self.assertIsNone(GUI.connect_to_mongo())
                self.assertLess(time.monotonic() - started, 6)
                self.assertEqual(dialogs.showerror.call_args.args[0], "Database unavailable")

    def test_optional_legacy_comparison(self):
        # Run explicitly so lack of MapReduce never prevents seed or GUI startup.
        output = shell(self.uri, "legacy-mapreduce.js")
        self.assertIn("averageMinutes", output)
        self.assertNotIn("cookingTimesByType", self.db.list_collection_names())


if __name__ == "__main__":
    unittest.main(verbosity=2)
