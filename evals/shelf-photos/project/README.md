# Shelf check

We supply 340 hardware shops with paint, tools and fixings. Drivers photograph the shelves on every visit, and Shelf check lists which of our products are on them so that we know what to restock.

- About 90,000 photos a month, usually 10 to 40 products in each
- Around 1,900 products. About 40 are added, dropped or repackaged every week.
- Drivers fix the list on their phone when they notice a mistake. The fix overwrites the original answer.

The bill is our largest software cost and the answer takes about 20 seconds, which drivers complain about. We have one Python developer who has used OpenCV, a workstation with one GPU, and about three months.

## Data

- `data/catalogue.csv`: a part of the catalogue. Every product has 2 to 5 studio photos.
- Shelf photos are kept for a year in our own storage. They are not in this repository.
- Last summer an intern drew boxes around the products in 150 shelf photos and wrote the product ID on each box.
