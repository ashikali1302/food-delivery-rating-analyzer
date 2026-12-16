import os

H = "order_id,restaurant,cuisine,delivery_minutes,food_rating,delivery_rating,comment\n"
files = {
    "02_empty.csv": "",
    "03_headers_only.csv": H,
    "04_wrong_columns.csv": "name,marks\nRahul,80\n",
    "05_text_in_rating.csv": H + "T1,Wok Express,Chinese,30,good,4,Nice\n",
    "06_rating_is_9.csv": H + "T1,Wok Express,Chinese,30,9,4,Nice\n",
    "07_all_good.csv": H + "T1,Wok Express,Chinese,30,5,5,Loved it\nT2,Wok Express,Chinese,25,4,4,Great\n",
    "08_empty_comment.csv": H + "T1,Wok Express,Chinese,40,1,4,\nT2,Wok Express,Chinese,35,2,4,Food was cold\n",
    "09_good_food_bad_delivery.csv": H + "T1,Wok Express,Chinese,95,5,1,Noodles were amazing but it took two hours\n",
    "10_partner_named.csv": H + "T1,Wok Express,Chinese,90,3,1,Ravi the delivery boy was rude and very late\n",
}
os.makedirs("tests", exist_ok=True)
for name, text in files.items():
    with open(f"tests/{name}", "w") as f:
        f.write(text)
print(f"Created {len(files)} test files in the tests folder")