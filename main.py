# Student ID: 012568004

import csv
from hash_table import HashTable

# Main hash table for storing package data
package_table = HashTable()

# Lists for storing distance table addresses and mileage data
addresses = []
distances = []


class Truck:
    # Truck object stores the truck number, assigned packages, start time,
    # current delivery time, current location, and total miles driven.
    def __init__(self, truck_id, packages, start_time):
        self.truck_id = truck_id
        self.packages = packages
        self.start_time = time_to_minutes(start_time)
        self.time = self.start_time
        self.location = "HUB"
        self.miles = 0.0


def time_to_minutes(time_text):
    # Converts a standard time string into minutes after midnight.
    # This makes it easier to compare package delivery times.
    hour_min, am_pm = time_text.split()
    hour, minute = hour_min.split(":")
    hour = int(hour)
    minute = int(minute)

    if am_pm.upper() == "PM" and hour != 12:
        hour += 12
    if am_pm.upper() == "AM" and hour == 12:
        hour = 0

    return hour * 60 + minute


def minutes_to_time(minutes):
    # Converts minutes after midnight back into a readable time.
    minutes = int(round(minutes))
    hour = minutes // 60
    minute = minutes % 60
    am_pm = "AM"

    if hour >= 12:
        am_pm = "PM"
    if hour > 12:
        hour -= 12
    if hour == 0:
        hour = 12

    return f"{hour}:{minute:02d} {am_pm}"


def load_packages():
    # Loads package data from the WGUPS Package File into the hash table.
    with open("WGUPS Package File.csv", "r") as file:
        reader = csv.reader(file)

        for row in reader:
            if len(row) > 0 and row[0].strip().isdigit():
                package_table.insert(
                    int(row[0].strip()),
                    row[1].strip(),
                    row[5].strip(),
                    row[2].strip(),
                    row[4].strip(),
                    row[6].strip(),
                    "At Hub"
                )


def load_distances():
    # Loads address and distance data from the WGUPS Distance Table.
    with open("WGUPS Distance Table.csv", "r") as file:
        reader = csv.reader(file)
        rows = list(reader)

    start_row = -1

    # Finds the row where the actual distance table begins.
    # The old code searched for HUB anywhere in the row, which accidentally
    # found the title row first. This version only starts where column 2 is HUB.
    for i in range(len(rows)):
        if len(rows[i]) > 1 and rows[i][1].strip() == "HUB":
            start_row = i
            break

    if start_row == -1:
        raise ValueError("Could not find the HUB row in the distance table.")

    # Loads the address list from the distance table.
    for row in rows[start_row:]:
        if len(row) > 1 and row[1].strip() != "":
            addresses.append(row[1].strip())

    # Creates a square distance matrix filled with 0.0.
    for i in range(len(addresses)):
        distances.append([0.0] * len(addresses))

    # Loads mileage values into the distance matrix.
    # Since the CSV only has half of the table filled in, each value is copied
    # into both directions.
    for i in range(len(addresses)):
        row = rows[start_row + i]

        for j in range(len(addresses)):
            col = j + 2

            if col < len(row):
                value = row[col].strip()

                if value != "":
                    distance = float(value)
                    distances[i][j] = distance
                    distances[j][i] = distance


def clean_address(address):
    # Standardizes addresses so package addresses and distance table addresses match.
    # Example: South becomes S, East becomes E, etc.
    address = address.lower()
    address = address.replace("\n", " ")
    address = address.replace(",", " ")
    address = address.replace("(", " ")
    address = address.replace(")", " ")

    replacements = {
        "north": "n",
        "south": "s",
        "east": "e",
        "west": "w"
    }

    cleaned_words = []

    for word in address.split():
        if word in replacements:
            cleaned_words.append(replacements[word])
        elif word.isdigit() and len(word) == 5:
            # Removes zip codes from distance table labels.
            continue
        else:
            cleaned_words.append(word)

    return " ".join(cleaned_words)


def address_index(address):
    # Finds the matching address in the distance table.
    target = clean_address(address)

    for i in range(len(addresses)):
        current = clean_address(addresses[i])

        if target == current or target in current or current in target:
            return i

    return -1


def get_distance(address1, address2):
    # Gets the distance between two delivery addresses.
    i = address_index(address1)
    j = address_index(address2)

    # Do not return 0.0 when an address is missing.
    # Returning 0.0 caused packages at different addresses to appear delivered instantly.
    if i == -1 or j == -1:
        raise ValueError("Address not found in distance table: " + address1 + " or " + address2)

    return distances[i][j]


def get_package_address(package_id, check_time):
    # Package 9 has the wrong address until 10:20 AM.
    # This function only returns the corrected address at or after 10:20 AM.
    if package_id == 9 and check_time >= time_to_minutes("10:20 AM"):
        return "410 S State St"

    package = package_table.lookup(package_id)
    return package[1]


def get_package_zip(package_id, check_time):
    # Package 9 also has the wrong zip code until 10:20 AM.
    if package_id == 9 and check_time >= time_to_minutes("10:20 AM"):
        return "84111"

    package = package_table.lookup(package_id)
    return package[4]


def assign_truck_info(truck):
    # Adds truck number and truck start time to each package.
    # This is used later to determine whether a package is at hub, en route, or delivered.
    for package_id in truck.packages:
        package = package_table.lookup(package_id)

        while len(package) < 10:
            package.append(None)

        package[8] = truck.truck_id
        package[9] = truck.start_time


def deliver(truck):
    # Delivers packages using the nearest neighbor algorithm.
    # The truck repeatedly chooses the closest remaining package.
    remaining = truck.packages[:]

    while remaining:
        nearest_package = None
        nearest_distance = 9999.0

        for package_id in remaining:
            delivery_address = get_package_address(package_id, truck.time)
            distance = get_distance(truck.location, delivery_address)

            if distance < nearest_distance:
                nearest_distance = distance
                nearest_package = package_id

        package = package_table.lookup(nearest_package)

        # Adds mileage to the truck and updates the delivery time.
        truck.miles += nearest_distance
        truck.time += (nearest_distance / 18) * 60

        # Updates truck location after the package is delivered.
        truck.location = get_package_address(nearest_package, truck.time)

        # Updates package status and stores the delivery time.
        package[6] = "Delivered"
        package[7] = truck.time

        remaining.remove(nearest_package)


def package_status(package, check_time):
    # Determines package status at the user-entered time.
    # The returned status includes a time, which is required by the rubric.
    if check_time < package[9]:
        return "At Hub at " + minutes_to_time(check_time)

    if package[7] is not None and check_time >= package[7]:
        return "Delivered at " + minutes_to_time(package[7])

    return "En Route at " + minutes_to_time(check_time)


def print_package(package, check_time):
    # Prints package data using the correct address for the selected time.
    package_id = package[0]
    display_address = get_package_address(package_id, check_time)
    display_zip = get_package_zip(package_id, check_time)

    print(
        "Package:", package_id,
        "| Address:", display_address,
        "| Deadline:", package[2],
        "| City:", package[3],
        "| Zip:", display_zip,
        "| Weight:", package[5],
        "| Status:", package_status(package, check_time)
    )


def show_all_packages():
    # Shows all packages grouped by truck at the user-entered time.
    time_text = input("Enter time, like 9:00 AM: ")
    check_time = time_to_minutes(time_text)

    for truck_num in [1, 2, 3]:
        print("\nTruck", truck_num)

        for bucket in package_table.table:
            for package in bucket:
                if len(package) >= 10 and package[8] == truck_num:
                    print_package(package, check_time)


def show_one_package():
    # Allows user to look up one package at a specific time.
    package_id = int(input("Enter package ID: "))
    time_text = input("Enter time, like 10:00 AM: ")
    check_time = time_to_minutes(time_text)

    package = package_table.lookup(package_id)

    if package:
        print_package(package, check_time)
    else:
        print("Package not found.")


def show_mileage(trucks):
    # Adds the mileage from each truck route and prints total mileage.
    total = 0.0

    for truck in trucks:
        total += truck.miles

    print("Total mileage:", round(total, 2), "miles")


def menu(trucks):
    # Main user interface.
    # The user can view package statuses, look up one package, or see total mileage.
    while True:
        print("\nWGUPS Delivery System")
        print("1. View all packages by truck")
        print("2. Look up one package")
        print("3. View total mileage")
        print("4. Exit")

        choice = input("Choose option: ")

        if choice == "1":
            show_all_packages()
        elif choice == "2":
            show_one_package()
        elif choice == "3":
            show_mileage(trucks)
        elif choice == "4":
            break
        else:
            print("Invalid option.")


# Program starts here.
# The package and distance data are loaded first.
load_packages()
load_distances()

# Trucks are loaded with package IDs.
# Truck 2 is used twice because it leaves once at 9:05 AM and again at 11:00 AM.
truck1 = Truck(1, [1, 13, 14, 15, 16, 19, 20, 29, 30, 31, 34, 37, 40], "8:00 AM")
truck2 = Truck(2, [3, 6, 18, 25, 28, 32, 36, 38], "9:05 AM")
truck3 = Truck(3, [2, 4, 5, 7, 8, 9, 10, 11, 12, 17, 21, 22, 23, 24, 26, 27], "10:20 AM")
truck4 = Truck(2, [33, 35, 39], "11:00 AM")

trucks = [truck1, truck2, truck3, truck4]

# Assigns packages to trucks and runs each truck route.
for truck in trucks:
    assign_truck_info(truck)
    deliver(truck)

# Starts the user menu after all delivery calculations are complete.
menu(trucks)