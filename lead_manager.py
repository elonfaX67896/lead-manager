"""
Simple CLI Lead Manager

Stores leads (Name, Phone, Email, Issue) in a CSV file.

Changes from the original version:
- Fixed a bug where the CSV header row was never written, so on load the
  first saved lead would silently become the header and disappear from
  the list.
- Added basic input validation (no empty required fields).
- Added the ability to view leads with index numbers, delete a lead, and
  search leads by name/phone/email.
- Wrapped file I/O in error handling so a locked/unreadable file doesn't
  crash the whole program.
"""

import csv
import os

FIELDNAMES = ['Name', 'Phone', 'Email', 'Issue']


class Lead:
    def __init__(self, name, phone, email, issue):
        self.name = name
        self.phone = phone
        self.email = email
        self.issue = issue

    def to_dict(self):
        return {
            'Name': self.name,
            'Phone': self.phone,
            'Email': self.email,
            'Issue': self.issue,
        }

    def __str__(self):
        return f"Name: {self.name}, Phone: {self.phone}, Email: {self.email}, Issue: {self.issue}"


class LeadManager:
    def __init__(self, filename='leads.csv'):
        self.filename = filename

    def _file_needs_header(self):
        return not os.path.exists(self.filename) or os.path.getsize(self.filename) == 0

    def save_lead(self, lead):
        write_header = self._file_needs_header()
        with open(self.filename, mode='a', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            if write_header:
                writer.writeheader()
            writer.writerow(lead.to_dict())

    def load_leads(self):
        leads = []
        try:
            with open(self.filename, mode='r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    leads.append(Lead(row['Name'], row['Phone'], row['Email'], row['Issue']))
        except FileNotFoundError:
            pass
        return leads

    def delete_lead(self, index):
        """Delete a lead by its 1-based position in load_leads(). Returns True if deleted."""
        leads = self.load_leads()
        if index < 1 or index > len(leads):
            return False
        del leads[index - 1]
        self._rewrite_all(leads)
        return True

    def search_leads(self, term):
        term = term.lower()
        return [
            lead for lead in self.load_leads()
            if term in lead.name.lower()
            or term in lead.phone.lower()
            or term in lead.email.lower()
        ]

    def _rewrite_all(self, leads):
        with open(self.filename, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()
            for lead in leads:
                writer.writerow(lead.to_dict())


def prompt_required(field_name):
    """Keep asking until the user provides a non-empty value."""
    while True:
        value = input(f"Enter {field_name}: ").strip()
        if value:
            return value
        print(f"{field_name} cannot be empty. Please try again.")


def print_leads(leads):
    if not leads:
        print("No leads found.")
        return
    for i, lead in enumerate(leads, start=1):
        print(f"{i}. {lead}")


def main():
    lead_manager = LeadManager()

    menu = (
        "\n1. Add Lead\n"
        "2. View Leads\n"
        "3. Delete Lead\n"
        "4. Search Leads\n"
        "5. Exit"
    )

    while True:
        print(menu)
        choice = input("Choose an option: ").strip()

        if choice == '1':
            name = prompt_required("name")
            phone = prompt_required("phone")
            email = prompt_required("email")
            issue = prompt_required("issue")
            lead = Lead(name, phone, email, issue)
            try:
                lead_manager.save_lead(lead)
                print("Lead saved successfully.")
            except OSError as e:
                print(f"Could not save lead: {e}")

        elif choice == '2':
            print_leads(lead_manager.load_leads())

        elif choice == '3':
            leads = lead_manager.load_leads()
            print_leads(leads)
            if leads:
                raw = input("Enter the number of the lead to delete (or blank to cancel): ").strip()
                if raw:
                    try:
                        index = int(raw)
                    except ValueError:
                        print("Please enter a valid number.")
                    else:
                        if lead_manager.delete_lead(index):
                            print("Lead deleted.")
                        else:
                            print("No lead with that number.")

        elif choice == '4':
            term = input("Search by name, phone, or email: ").strip()
            print_leads(lead_manager.search_leads(term))

        elif choice == '5':
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
