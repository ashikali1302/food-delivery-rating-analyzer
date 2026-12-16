import os
import random
import pandas as pd

random.seed(42)

restaurants = {
    "Chennai Biryani House": "Biryani",
    "Saravana Tiffins": "South Indian",
    "Punjab Grill Box": "North Indian",
    "Wok Express": "Chinese",
    "Pizza Junction": "Italian",
}

comments = {
    "food": ["Food was cold and tasteless", "Way too oily", "Rice was undercooked",
             "Tasted stale", "Far too salty, couldn't eat it", "Chicken was dry and hard"],
    "delivery": ["Took forever to arrive", "Waited more than an hour", "Order came very late",
                 "Delivered to the wrong floor first", "No update while I kept waiting"],
    "packaging": ["Gravy leaked all over the bag", "Box was crushed", "Lid was open on arrival",
                  "Container was broken", "Drink spilled on the food"],
    "price": ["Too expensive for this quantity", "Not worth the money",
              "Tiny portion for 350 rupees", "Overpriced"],
    "other": ["Missing spoon and tissues", "Got someone else's order",
              "My note was ignored", "Coupon did not apply"],
    "good": ["Loved it!", "Great food, on time", "Will order again", "Good value", "Very tasty"],
}

rows = []
for i in range(200):
    name = random.choice(list(restaurants))
    kind = random.choices(list(comments), weights=[15, 18, 12, 8, 7, 40])[0]
    minutes = random.randint(60, 95) if kind == "delivery" else random.randint(20, 50)

    if kind == "good":
        food, delivery = random.randint(4, 5), random.randint(3, 5)
    elif kind == "delivery":
        food, delivery = random.randint(3, 5), random.randint(1, 2)
    else:
        food, delivery = random.randint(1, 2), random.randint(3, 5)

    rows.append([f"ORD{1001 + i}", name, restaurants[name], minutes,
                 food, delivery, random.choice(comments[kind])])

# Edge cases required by the assignment
rows.append(["ORD1201", "Chennai Biryani House", "Biryani", 92, 5, 1,
             "Biryani was absolutely amazing"])
rows.append(["ORD1202", "Wok Express", "Chinese", 40, 2, 3, ""])

df = pd.DataFrame(rows, columns=["order_id", "restaurant", "cuisine", "delivery_minutes",
                                 "food_rating", "delivery_rating", "comment"])
os.makedirs("data", exist_ok=True)
df.to_csv("data/delivery_ratings.csv", index=False)

low = df[(df.food_rating <= 2) | (df.delivery_rating <= 2)]
print("Total orders:", len(df))
print("Low-rated orders:", len(low))