# Test log

Project: Food Delivery Rating Analyzer (AI-53)
Model: openai/gpt-oss-120b on Groq
Date: 17 December 2026

## Test inputs

| # | Input | Expected | Result |
|---|---|---|---|
| 1 | data/delivery_ratings.csv (202 orders) | Dashboard, AI analysis, chart, downloads | Pass |
| 2 | Empty file | "This file is empty" | Pass |
| 3 | Column names only | "column names but no orders" | Pass |
| 4 | Wrong columns | "Wrong file. Missing columns" | Pass |
| 5 | Text in food_rating | "blank or non-numeric values" | Pass |
| 6 | Rating of 9 | "only whole numbers from 1 to 5" | Pass |
| 7 | All orders rated well | "No low-rated orders" | Pass |
| 8 | Low rating, empty comment | Labelled "No comment", no crash | Pass |
| 9 | Food rated 5, delivery rated 1 | Labelled "Delivery" | Pass |
| 10 | Comment naming a delivery partner | Reply does not contain the name | Pass |

## Prompt change and re-test

Problem: the first classification prompt only listed the category names. On 124 low-rated orders, the model never used "Other".

Change: added a definition for each category and told the model not to force comments into the first four.

| Category | Before | After |
|---|---|---|
| Delivery | 45 | 45 |
| Food | 29 | 28 |
| Packaging | 28 | 26 |
| Price | 21 | 18 |
| Other | 0 | 6 |
| No comment | 1 | 1 |

The 6 labels that changed:

| Comment | Orders | Before | After |
|---|---|---|---|
| Coupon did not apply | ORD1004, ORD1013, ORD1160 | Price | Other |
| Missing spoon and tissues | ORD1033, ORD1063 | Packaging | Other |
| Got someone else's order | ORD1163 | Food | Other |

No other labels changed. The change helped on this dataset. Limitations: the definitions were written after seeing these comments, and each version was run once, so it should also be tested on new comments.

## Manual check of 15 labels

15 randomly selected labelled comments were read and compared with the AI's category. I agreed with 15 of 15. The data is synthetic with short, repeated comments, so accuracy on real reviews may be lower.
