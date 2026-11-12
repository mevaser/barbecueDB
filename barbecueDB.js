// Run with mongosh against a fresh local barbecue_demo_<name> database.
const demoName = db.getName();
const demoAddress = db.getMongo().getURI();
if (!/^barbecue_demo_[a-z0-9_]{1,32}$/.test(demoName) ||
    !/^mongodb:\/\/(?:localhost|127\.0\.0\.1|\[::1\])(?::[0-9]+)?\//i.test(demoAddress)) {
  throw new Error("Select an explicitly named local barbecue_demo_<name> database.");
}
if (db.getCollectionNames().length !== 0) {
  throw new Error("The selected database already contains collections. Choose a new demo name.");
}
// The unique marker also prevents two seed processes from populating the same fresh database.
db.demo_setup.insertOne({ _id: "workshop-v1", ready: false });

// =============================
// Meats Collection
// =============================
db.meats.insertMany([
  {
    "_id": "meat_1",
    "type": "Picanha",
    "category": "Beef",
    "fat_level": "Medium",
    "preferred_cooking_method": "Sous Vide",
    "recipes": ["recipe_2"]
  },
  {
    "_id": "meat_2",
    "type": "Goose Breast",
    "category": "Poultry",
    "fat_level": "High",
    "preferred_cooking_method": "Sous Vide",
    "recipes": ["recipe_1"]
  },
  {
    "_id": "meat_3",
    "type": "Denver Cut",
    "category": "Beef",
    "fat_level": "Medium",
    "preferred_cooking_method": "Grill",
    "recipes": ["recipe_5"]
  },
  {
    "_id": "meat_4",
    "type": "Hanger Steak",
    "category": "Beef",
    "fat_level": "Medium",
    "preferred_cooking_method": "Grill",
    "recipes": ["recipe_6"]
  },
  {
    "_id": "meat_5",
    "type": "Asado Strips",
    "category": "Beef",
    "fat_level": "High",
    "preferred_cooking_method": "Slow Roast",
    "recipes": []
  },
  {
    "_id": "meat_6",
    "type": "Kebab",
    "category": "Mixed Meat",
    "fat_level": "Varied",
    "preferred_cooking_method": "Grill",
    "recipes": ["recipe_7"]
  },
  {
    "_id": "meat_7",
    "type": "Ribeye Steak",
    "category": "Beef",
    "fat_level": "High",
    "preferred_cooking_method": "Reverse Sear",
    "recipes": ["recipe_3"]
  },
  {
    "_id": "meat_8",
    "type": "Chicken Thighs",
    "category": "Poultry",
    "fat_level": "Low",
    "preferred_cooking_method": "Grill",
    "recipes": ["recipe_4"]
  },
  {
    "_id": "meat_9",
    "type": "Lamb Chops",
    "category": "Lamb",
    "fat_level": "Medium",
    "preferred_cooking_method": "Grill",
    "recipes": ["recipe_8"]
  }
]);



// =============================
// Additions Collection
// =============================
db.additions.insertMany([
  {
    "_id": "addition_1",
    "name": "Chimichurri",
    "category": "Meat Addition",
    "description": "A fresh sauce made from parsley, garlic, olive oil, and vinegar."
  },
  {
    "_id": "addition_2",
    "name": "Onion Jam",
    "category": "Meat Addition",
    "description": "A sweet and savory jam made from caramelized onions."
  },
  {
    "_id": "addition_3",
    "name": "Garlic Confit",
    "category": "Meat Addition",
    "description": "Slow-cooked garlic in olive oil for a soft and rich flavor."
  },
  {
    "_id": "addition_4",
    "name": "Hummus",
    "category": "Side Dish",
    "description": "A creamy chickpea spread made with tahini, lemon, and garlic."
  },
  {
    "_id": "addition_5",
    "name": "Tahini",
    "category": "Side Dish",
    "description": "A sesame seed paste often used as a dip or dressing."
  },
  {
    "_id": "addition_6",
    "name": "Vegetable Salad",
    "category": "Side Dish",
    "description": "A fresh mix of tomatoes, cucumbers, and onions dressed with olive oil and lemon."
  }
]);






// Events Collection
// =============================

db.events.insertMany([
  {
    "_id": "event_1",
    "name": "Practice Menu A",
    "date": "2030-03-30",
    "location": "Test Pavilion A",
    "menu": {
      "meats": ["meat_1", "meat_2"],  // IDs for Picanha, Goose Breast
      "side_dishes": ["addition_1", "addition_4"]  // IDs for Chimichurri, Hummus
    },
    "participants": [
      { "user_id": "user_1", "name": "Demo Guest A" },
      { "user_id": "user_2", "name": "Demo Guest B" },
      { "user_id": "user_3", "name": "Demo Guest C" }
    ]
  },
  {
    "_id": "event_2",
    "name": "Practice Menu B",
    "date": "2030-03-31",
    "location": "Test Pavilion B",
    "menu": {
      "meats": ["meat_3", "meat_4"],  // IDs for Denver Cut, Hanger Steak
      "side_dishes": ["addition_2", "addition_6"]  // IDs for Onion Jam, Vegetable Salad
    },
    "participants": [
      { "user_id": "user_4", "name": "Demo Guest D" },
      { "user_id": "user_5", "name": "Demo Guest E" }
    ]
  },
  {
    "_id": "event_3",
    "name": "Practice Menu C",
    "date": "2030-03-25",
    "location": "Test Pavilion C",
    "menu": {
      "meats": ["meat_5", "meat_6"],  // IDs for Asado Strips, Kebab
      "side_dishes": ["addition_3", "addition_5"]  // IDs for Garlic Confit, Tahini
    },
    "participants": [
      { "user_id": "user_1", "name": "Demo Guest A" },
      { "user_id": "user_2", "name": "Demo Guest B" }]}
]);


db.events.insertOne({
  "_id": "event_4",
  "name": "Practice Menu D",
  "date": "2030-03-14",
  "location": "Test Pavilion A",
  "menu": {
    "meats": ["meat_7"],  // ID for Ribeye Steak
    "side_dishes": ["addition_3", "addition_5"]  // IDs for Garlic Confit, Tahini
  },
  "participants": [
    { "user_id": "user_1", "name": "Demo Guest A" },
    { "user_id": "user_2", "name": "Demo Guest B" }
  ]
});






// Users Collection
// =============================

db.users.insertMany([
  {
    "_id": "user_1",
    "name": "Demo Guest A",
    "preferences": ["Picanha", "Goose Breast"],
    "favorite_recipes": ["recipe_1", "recipe_2"]
  },
  {
    "_id": "user_2",
    "name": "Demo Guest B",
    "preferences": ["Chicken Thighs", "Denver Cut"],
    "favorite_recipes": ["recipe_4", "recipe_5"]
  },
  {
    "_id": "user_3",
    "name": "Demo Guest C",
    "preferences": ["Hanger Steak", "Ribeye Steak"],
    "favorite_recipes": ["recipe_3"]
  },
  {
    "_id": "user_4",
    "name": "Demo Guest D",
    "preferences": ["Kebab", "Asado Strips"],
    "favorite_recipes": ["recipe_7"]
  },
  {
    "_id": "user_5",
    "name": "Demo Guest E",
    "preferences": ["Picanha", "Denver Cut"],
    "favorite_recipes": ["recipe_2", "recipe_5"]
  }
]);




// Recipes Collection
// =============================

db.recipes.insertMany([
  {
    "_id": "recipe_1",
    "name": "Goose Breast with Silane and Rosemary",
    "ingredients": [
      { "name": "Garlic Powder", "quantity": "1 tsp" },
      { "name": "Silane (Date Syrup)", "quantity": "2 tbsp" },
      { "name": "Coarse Salt", "quantity": "1 tbsp" },
      { "name": "Rosemary", "quantity": "2 sprigs" },
      { "name": "Orange", "quantity": "1 slice" }
    ],
    "preparation_method": "Cook sous vide for 4 hours at 56°C, then sear for 3 minutes on each side.",
    "preparation_time": 10,
    "cooking_time": 240,
    "difficulty": "Medium",
    "type": "Poultry"
  },
  {
    "_id": "recipe_2",
    "name": "Picanha with Silane and Garlic",
    "ingredients": [
      { "name": "Silane (Date Syrup)", "quantity": "2 tbsp" },
      { "name": "Garlic Powder", "quantity": "1 tsp" },
      { "name": "Coarse Salt", "quantity": "50g" }
    ],
    "preparation_method": "Dry brine for 24 hours on a salted rack, cook sous vide for 8 hours at 56°C, then sear for 4 minutes on each side.",
    "preparation_time": 1440,
    "cooking_time": 480,
    "difficulty": "High",
    "type": "Beef"
  },
  {
    "_id": "recipe_3",
    "name": "Ribeye Steak (Prime Rib) reverse sear",
    "ingredients": [
      { "name": "Ribeye Steak", "quantity": "500-600g" },
      { "name": "Coarse Salt", "quantity": "1 tsp" },
      { "name": "Black Pepper", "quantity": "1 tsp" }
    ],
    "preparation_method": "Reverse sear at 100-130°C for 45 minutes, rest for 5 minutes, then sear on high heat for 2.5 minutes on each side.",
    "preparation_time": 50,
    "cooking_time": 45,
    "difficulty": "Medium",
    "type": "Beef"
  },
  {
    "_id": "recipe_4",
    "name": "Chicken Thighs with Sweet Chili Sauce",
    "ingredients": [
      { "name": "Sweet Paprika", "quantity": "1 tbsp" },
      { "name": "Hot Paprika", "quantity": "1 tsp" },
      { "name": "Sweet Chili Sauce", "quantity": "2 tbsp" },
      { "name": "Crushed Garlic", "quantity": "1 clove" },
      { "name": "Soy Sauce", "quantity": "1 tbsp" },
      { "name": "Salt", "quantity": "1 tsp" }
    ],
    "preparation_method": "Marinate for 2 hours, then grill on medium heat for 6 minutes on each side.",
    "preparation_time": 120,
    "cooking_time": 12,
    "difficulty": "Easy",
    "type": "Poultry"
  },
  {
    "_id": "recipe_5",
    "name": "Denver Cut Steak with Salt and Pepper",
    "ingredients": [
      { "name": "Coarse Salt", "quantity": "1 tsp" },
      { "name": "Black Pepper", "quantity": "1 tsp" },
      { "name": "Garlic Powder", "quantity": "1 tsp" }
    ],
    "preparation_method": "Grill over high heat for 3 minutes on each side.",
    "preparation_time": 5,
    "cooking_time": 6,
    "difficulty": "Easy",
    "type": "Beef"
  },
  {
    "_id": "recipe_6",
    "name": "Hanger Steak with Salt and Pepper",
    "ingredients": [
      { "name": "Coarse Salt", "quantity": "1 tsp" },
      { "name": "Black Pepper", "quantity": "1 tsp" },
      { "name": "Olive Oil", "quantity": "1 tbsp" }
    ],
    "preparation_method": "Marinate for 1 hour, then grill over medium heat for 5 minutes on each side.",
    "preparation_time": 60,
    "cooking_time": 10,
    "difficulty": "Medium",
    "type": "Beef"
  },
  {
    "_id": "recipe_7",
    "name": "Kebab with Onion and Parsley",
    "ingredients": [
      { "name": "Ground Beef", "quantity": "500g" },
      { "name": "Onion", "quantity": "1, grated" },
      { "name": "Parsley", "quantity": "2 tbsp, chopped" },
      { "name": "Salt", "quantity": "1 tsp" },
      { "name": "Black Pepper", "quantity": "1 tsp" }
    ],
    "preparation_method": "Shape into patties, then grill on high heat for 3 minutes on each side.",
    "preparation_time": 20,
    "cooking_time": 6,
    "difficulty": "Easy",
    "type": "Mixed Meat"
  }
]);


// Add recipe_8 using a helper function
function addRecipe(db, recipe) {
  db.recipes.insertOne(recipe);
}

addRecipe(db, {
  "_id": "recipe_8",
  "meat_id": "meat_9",
  "name": "Grilled Lamb Chops",
  "ingredients": [
    { "name": "Lamb Chops", "quantity": "4 pcs" },
    { "name": "Garlic", "quantity": "2 cloves, minced" },
    { "name": "Olive Oil", "quantity": "2 tbsp" },
    { "name": "Rosemary", "quantity": "1 sprig" },
    { "name": "Salt", "quantity": "1 tsp" }
  ],
  "preparation_method": "Marinate for 2 hours, then grill for 5 minutes on each side.",
  "preparation_time": 120,
  "cooking_time": 10,
  "difficulty": "Medium",
  "type": "Meat"
});

// Example usage: find and print all Beef recipes.
function findRecipesByType(db, type) {
  return db.recipes.find({ "type": type }).toArray();
}
const beefRecipes = findRecipesByType(db, "Beef");
// The matching documents remain available in beefRecipes during an interactive session.

// --- Additional Operations ---
// Helpers for optional recipe edits, followed by read-only reports.

function updateRecipeCookingTime(db, recipeId, newTime) {
  db.recipes.updateOne(
    { "_id": recipeId },
    { $set: { "cooking_time": newTime } }
  );
}

// Example for an interactive session: updateRecipeCookingTime(db, "recipe_2", 500);


function deleteRecipe(db, recipeId) {
  db.recipes.deleteOne({ "_id": recipeId });
}
// Call deleteRecipe only on a throwaway recipe created for the CRUD exercise.

db.recipes.find({ "type": "Beef", "cooking_time": { $lt: 60 } }).pretty();

db.recipes.find(
  { difficulty: "Easy" },
  { difficulty: 0, _id: 0 }
).limit(5).sort({ preparation_time: 1 }).toArray();

db.meats.find(
  { preferred_cooking_method: "Grill" },
  { type: 1, fat_level: 1, _id: 0 }
).skip(2).sort({ fat_level: -1 }).toArray();

db.recipes.find(
  { cooking_time: { $gt: 120 } }
).itcount();

db.events.find(
  { "menu.meats": "meat_3" },
  { name: 1, location: 1, _id: 0 }
).toArray();

db.events.find(
  { _id: "event_2" },
  { "participants.name": 1, _id: 0 }
).forEach(event => {
  event.participants.forEach(participant => print(participant.name));
});

// Resolve the original recipe examples to their meat IDs.
db.recipes.updateMany(
  { _id: { $in: ["recipe_1", "recipe_2", "recipe_3", "recipe_4", "recipe_5", "recipe_6", "recipe_7"] } },
  [
    {
      $set: {
        meat_id: {
          $switch: {
            branches: [
              { case: { $eq: ["$_id", "recipe_1"] }, then: "meat_2" },
              { case: { $eq: ["$_id", "recipe_7"] }, then: "meat_6" },
              { case: { $eq: ["$_id", "recipe_2"] }, then: "meat_1" },
              { case: { $eq: ["$_id", "recipe_3"] }, then: "meat_7" },
              { case: { $eq: ["$_id", "recipe_4"] }, then: "meat_8" },
              { case: { $eq: ["$_id", "recipe_5"] }, then: "meat_3" },
              { case: { $eq: ["$_id", "recipe_6"] }, then: "meat_4" }
            ],
            default: null
          }
        }
      }
    }
  ]
);


db.recipes.aggregate([
  {
    $lookup: {
      from: "meats",
      localField: "meat_id",
      foreignField: "_id",
      as: "meat_details"
    }
  }
]).pretty();

db.recipes.aggregate([
  { $match: { "cooking_time": { $gt: 60 } } }
]).pretty();

db.recipes.aggregate([
  { $project: { _id: 0, name: 1, cooking_time: 1, type: 1 } }
]).pretty();

db.recipes.aggregate([
  { $sort: { "cooking_time": -1 } }
]).pretty();

db.createView("recipe_times_by_type", "recipes", [
  { $group: { _id: "$type", recipes: { $sum: 1 }, averageMinutes: { $avg: "$cooking_time" } } },
  { $sort: { _id: 1 } }
]);

// Aggregate occurrences directly instead of treating the first ingredient as the most common.
db.createView("ingredient_frequency", "recipes", [
  { $unwind: "$ingredients" },
  { $group: { _id: "$ingredients.name", count: { $sum: 1 } } },
  { $sort: { count: -1, _id: 1 } }
]);

db.createView("users_with_history", "users", [
  { $lookup: { from: "events", localField: "_id", foreignField: "participants.user_id", as: "attended" } },
  { $set: { event_history: "$attended._id" } },
  { $unset: "attended" }
]);

db.createView("menu_popularity", "events", [
  {
      $unwind: "$menu.meats" // Break down the meats array
  },
  {
      $group: {
          _id: "$menu.meats", // Group by meat ID
          count: { $sum: 1 } // Count occurrences of each meat
      }
  },
  {
      $lookup: {
          from: "meats", // Join with the "meats" collection
          localField: "_id",
          foreignField: "_id",
          as: "meat_details"
      }
  },
  {
      $unwind: "$meat_details" // Flatten the joined meat details
  },
  {
      $project: {
          _id: 0,
          meat: "$meat_details.type", // Show meat type instead of ID
          count: 1
      }
  },
  {
      $sort: { count: -1, meat: 1 } // Resolve equal counts by display label.
  }
]);
db.demo_setup.updateOne({ _id: "workshop-v1" }, { $set: { ready: true, eventSequence: 4, userSequence: 5 } });
print("Seeded the fictional workshop in " + demoName);
