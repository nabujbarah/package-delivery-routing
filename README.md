# package Delivery Routing

I built this Python project for Data Structures and Algorithms II (C950) at Western Governors University. It simulates a day of package deliveries, tracks total mileage, and lets users check a package’s delivery status at a specific time.

## How it works

- Uses a nearest-neighbor approach to choose the next delivery stop based on distance.
- Stores package records in a custom hash table so users can look them up by package ID.
- Tracks delivery times and mileage so users can see when packages were delivered and how far the trucks traveled.

## Run the program

Download or clone this repository. Keep `main.py`, `hash_table.py`, and both WGUPS CSV files in the same folder. Open a terminal in that folder and run:

```bash
python3 main.py
```

Follow the prompts to check package statuses and view delivery mileage.
