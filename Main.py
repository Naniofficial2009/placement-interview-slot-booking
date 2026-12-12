import json
import os
import hashlib
from datetime import datetime

STUDENTS = "students.json"
SLOTS = "slots.json"
BOOKINGS = "bookings.json"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


# File handling functions
def load_data(filename):
    if not os.path.exists(filename):
        return []
    try:
        with open(filename, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []


def save_data(filename, data):
    with open(filename, "w") as file:
        json.dump(data, file, indent=4)


def password_hash(password):
    return hashlib.sha256(password.encode()).hexdigest()


def initialize():
    for filename in [STUDENTS, SLOTS, BOOKINGS]:
        if not os.path.exists(filename):
            save_data(filename, [])

    slots = load_data(SLOTS)

    # Add sample interview slots on first run
    if not slots:
        sample_slots = [
            {
                "id": "S1",
                "company": "TCS",
                "role": "Python Developer",
                "date": "2027-01-15",
                "time": "10:00 AM",
                "booked": False
            },
            {
                "id": "S2",
                "company": "Infosys",
                "role": "Web Developer",
                "date": "2027-01-16",
                "time": "11:00 AM",
                "booked": False
            },
            {
                "id": "S3",
                "company": "Wipro",
                "role": "Software Trainee",
                "date": "2027-01-17",
                "time": "02:00 PM",
                "booked": False
            }
        ]
        save_data(SLOTS, sample_slots)


# Student registration
def register():
    students = load_data(STUDENTS)

    print("\n--- STUDENT REGISTRATION ---")
    name = input("Enter name: ").strip()
    email = input("Enter email: ").strip().lower()
    password = input("Create password: ")

    if not name or not email or not password:
        print("All fields are required!")
        return

    if any(s["email"] == email for s in students):
        print("Email already registered!")
        return

    students.append({
        "name": name,
        "email": email,
        "password": password_hash(password)
    })

    save_data(STUDENTS, students)
    print("Registration successful!")


# Student login
def student_login():
    email = input("Enter email: ").strip().lower()
    password = input("Enter password: ")

    students = load_data(STUDENTS)

    for student in students:
        if (student["email"] == email and
                student["password"] == password_hash(password)):
            print("\nWelcome,", student["name"])
            student_menu(student)
            return

    print("Invalid email or password!")


# Display available interview slots
def view_slots():
    slots = load_data(SLOTS)

    print("\n--- INTERVIEW SLOTS ---")

    available = [s for s in slots if not s["booked"]]

    if not available:
        print("No available slots.")
        return

    print("-" * 75)
    print(f"{'ID':<8}{'Company':<15}{'Role':<22}{'Date':<15}{'Time':<12}")
    print("-" * 75)

    for slot in available:
        print(
            f"{slot['id']:<8}{slot['company']:<15}"
            f"{slot['role']:<22}{slot['date']:<15}"
            f"{slot['time']:<12}"
        )


# Book an interview
def book_slot(student):
    slots = load_data(SLOTS)
    bookings = load_data(BOOKINGS)

    view_slots()

    slot_id = input("\nEnter slot ID to book: ").strip().upper()

    slot = next((s for s in slots if s["id"] == slot_id), None)

    if slot is None:
        print("Invalid slot ID!")
        return

    if slot["booked"]:
        print("This slot is already booked!")
        return

    active_booking = any(
        b["email"] == student["email"] and
        b["status"] == "Booked"
        for b in bookings
    )

    if active_booking:
        print("You already have an active booking!")
        return

    slot["booked"] = True

    bookings.append({
        "email": student["email"],
        "slot_id": slot_id,
        "status": "Booked"
    })

    save_data(SLOTS, slots)
    save_data(BOOKINGS, bookings)

    print("Interview slot booked successfully!")


# View personal bookings
def my_bookings(student):
    bookings = load_data(BOOKINGS)
    slots = load_data(SLOTS)

    print("\n--- MY BOOKINGS ---")

    found = False

    for booking in bookings:
        if booking["email"] == student["email"]:
            slot = next(
                (s for s in slots
                 if s["id"] == booking["slot_id"]),
                None
            )

            if slot:
                found = True
                print("\nCompany:", slot["company"])
                print("Role:", slot["role"])
                print("Date:", slot["date"])
                print("Time:", slot["time"])
                print("Status:", booking["status"])

    if not found:
        print("No bookings found.")


# Cancel an interview
def cancel_booking(student):
    bookings = load_data(BOOKINGS)
    slots = load_data(SLOTS)

    active = [
        b for b in bookings
        if b["email"] == student["email"]
        and b["status"] == "Booked"
    ]

    if not active:
        print("No active booking to cancel.")
        return

    my_bookings(student)

    slot_id = input("\nEnter slot ID to cancel: ").strip().upper()

    booking = next(
        (b for b in active if b["slot_id"] == slot_id),
        None
    )

    if booking is None:
        print("Invalid booking ID!")
        return

    booking["status"] = "Cancelled"

    for slot in slots:
        if slot["id"] == slot_id:
            slot["booked"] = False

    save_data(BOOKINGS, bookings)
    save_data(SLOTS, slots)

    print("Booking cancelled successfully!")


# Student menu
def student_menu(student):
    while True:
        print("\n===== STUDENT MENU =====")
        print("1. View Available Slots")
        print("2. Book Interview Slot")
        print("3. My Bookings")
        print("4. Cancel Booking")
        print("5. Logout")

        choice = input("Enter choice: ")

        if choice == "1":
            view_slots()
        elif choice == "2":
            book_slot(student)
        elif choice == "3":
            my_bookings(student)
        elif choice == "4":
            cancel_booking(student)
        elif choice == "5":
            print("Logged out successfully!")
            break
        else:
            print("Invalid choice!")


# Admin login
def admin_login():
    print("\n--- ADMIN LOGIN ---")

    username = input("Username: ")
    password = input("Password: ")

    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        print("Admin login successful!")
        admin_menu()
    else:
        print("Invalid admin credentials!")


# Add new interview slot
def add_slot():
    slots = load_data(SLOTS)

    print("\n--- ADD INTERVIEW SLOT ---")

    slot_id = input("Enter slot ID: ").strip().upper()

    if not slot_id or any(s["id"] == slot_id for s in slots):
        print("Invalid or duplicate slot ID!")
        return

    company = input("Enter company name: ").strip()
    role = input("Enter job role: ").strip()
    date = input("Enter date (YYYY-MM-DD): ").strip()
    time = input("Enter time (e.g. 10:00 AM): ").strip()

    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        print("Invalid date format!")
        return

    if not company or not role or not time:
        print("All fields are required!")
        return

    slots.append({
        "id": slot_id,
        "company": company,
        "role": role,
        "date": date,
        "time": time,
        "booked": False
    })

    save_data(SLOTS, slots)
    print("Interview slot added successfully!")


# View all bookings (Admin)
def all_bookings():
    bookings = load_data(BOOKINGS)
    slots = load_data(SLOTS)

    print("\n--- ALL STUDENT BOOKINGS ---")

    if not bookings:
        print("No bookings available.")
        return

    for booking in bookings:
        slot = next(
            (s for s in slots if s["id"] == booking["slot_id"]),
            None
        )

        print("\nStudent Email:", booking["email"])
        print("Slot ID:", booking["slot_id"])

        if slot:
            print("Company:", slot["company"])
            print("Date:", slot["date"])
            print("Time:", slot["time"])

        print("Status:", booking["status"])


# Admin menu
def admin_menu():
    while True:
        print("\n===== ADMIN MENU =====")
        print("1. View All Slots")
        print("2. Add Interview Slot")
        print("3. View All Bookings")
        print("4. Logout")

        choice = input("Enter choice: ")

        if choice == "1":
            view_slots()
        elif choice == "2":
            add_slot()
        elif choice == "3":
            all_bookings()
        elif choice == "4":
            print("Admin logged out!")
            break
        else:
            print("Invalid choice!")


# Main program
def main():
    initialize()

    while True:
        print("\n===================================")
        print(" PLACEMENT INTERVIEW SLOT BOOKING")
        print("===================================")
        print("1. Student Registration")
        print("2. Student Login")
        print("3. Admin Login")
        print("4. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            register()
        elif choice == "2":
            student_login()
        elif choice == "3":
            admin_login()
        elif choice == "4":
            print("Thank you for using the system!")
            break
        else:
            print("Invalid choice! Try again.")


if __name__ == "__main__":
    main()