// Optional historical comparison; no output collection is created.
if (!/^barbecue_demo_[a-z0-9_]{1,32}$/.test(db.getName()) ||
    !/^mongodb:\/\/(?:localhost|127\.0\.0\.1|\[::1\])(?::\d+)?\//i.test(db.getMongo().getURI()) ||
    !db.demo_setup.findOne({ _id: "workshop-v1", ready: true })) {
  throw new Error("Connect to an initialized local workshop database first.");
}
const result = db.runCommand({
  mapReduce: "recipes",
  map: function () { emit(this.type, { sum: this.cooking_time, count: 1 }); },
  reduce: function (key, values) {
    return values.reduce(function (total, item) {
      return { sum: total.sum + item.sum, count: total.count + item.count };
    }, { sum: 0, count: 0 });
  },
  out: { inline: 1 }
});
if (!result.ok) throw new Error("This server does not support legacy MapReduce; use recipe_times_by_type.");
printjson(result.results.map(row => ({ type: row._id, averageMinutes: row.value.sum / row.value.count })));
