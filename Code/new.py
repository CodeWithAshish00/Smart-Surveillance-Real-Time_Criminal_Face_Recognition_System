import pickle
import os
import mysql.connector
from datetime import date
import random
from typing import Dict, List, Any

# --- Configuration ---
# Filepaths used by the Tkinter application
EMBEDDINGS_FILE = "Code/embeddings.pkl"
REF_NAME_FILE = "Code/ref_name.pkl"

# IMPORTANT: Update these MySQL credentials if they are different
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Admin7017@',
    'database': 'criminal_db'
}

# --- Utility Functions ---
def load_pickle(file):
    """Loads data from a pickle file, returns an empty dict if file doesn't exist."""
    if os.path.exists(file):
        try:
            with open(file, "rb") as f:
                print(f"Loading data from {file}...")
                return pickle.load(f)
        except pickle.UnpicklingError as e:
            print(f"Error loading pickle file {file}: {e}")
            return {}
    print(f"Warning: {file} not found. Initializing empty dictionary.")
    return {}


def save_pickle(file, data):
    """Saves data to a pickle file."""
    with open(file, "wb") as f:
        pickle.dump(data, f)
    print(f"Successfully saved updated data to {file}.")


def generate_mock_criminal_data(name: str) -> Dict[str, Any]:
    """Generates mock biographic and case data using the actual name."""

    # Simple list of mock attributes to make data look diverse
    GENDERS = ["Male", "Female"]
    CRIME_TYPES = ["Robbery", "Assault",
                   "Theft", "Fraud", "Murder", "Cybercrime"]
    STATUS_OPTIONS = ["Active", "Inactive", "Pending", "Released"]

    # Generate random data
    gender = random.choice(GENDERS)
    height = random.randint(160, 200)  # cm
    weight = random.randint(60, 100)  # kg
    crime_type = random.choice(CRIME_TYPES)
    status = random.choice(STATUS_OPTIONS)

    # Generate random date
    start_year = 1970
    end_year = 2005
    birth_date = date(random.randint(start_year, end_year),
                      random.randint(1, 12), random.randint(1, 28))

    # Simple mock marks/description
    marks = f"Distinguishing mark: {random.choice(['small scar on cheek', 'tattoo on left arm', 'birthmark on neck', 'none'])}."
    description = f"Subject {name} is wanted for recent activities related to {crime_type.lower()}. Status: {status}."

    return {
        "Name": name,
        "Birth_date": birth_date,
        "Gender": gender,
        "Height_cm": height,
        "Weight_kg": weight,
        "Special_marks": marks,
        "Crime_type": crime_type,
        "Description": description,
        "Status": status
    }


def migrate_data():
    """Main function to migrate name-keyed embeddings to ID-keyed records in pickle files and MySQL."""
    print("--- Starting Data Migration and Cleaning Process ---")

    # 1. Load existing data (Keys are assumed to be names from Colab)
    # The value is expected to be a list of numpy arrays (the embeddings)
    name_keyed_embeddings = load_pickle(EMBEDDINGS_FILE)

    if not name_keyed_embeddings:
        print("Error: Embeddings dictionary is empty or failed to load. Cannot proceed.")
        return

    print(
        f"Found {len(name_keyed_embeddings)} unique individuals in the uploaded embeddings file.")

    # 2. Initialize structures for the new, cleaned data
    new_embeddings_dict = {}  # Will have integer keys
    ref_dict = {}            # Will have integer keys

    # 3. Connect to MySQL
    connection = None
    cursor = None
    migrated_count = 0
    current_ref_id = 1

    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()

        # Ensure the table exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS criminals (
                id INT PRIMARY KEY AUTO_INCREMENT,
                Name VARCHAR(100),
                Birth_date DATE,
                Gender VARCHAR(10),
                Height_cm INT,
                Weight_kg INT,
                Special_marks VARCHAR(255),
                Crime_type VARCHAR(100),
                Description TEXT,
                Status VARCHAR(50),
                ref_id INT UNIQUE
            )
        """)

        print("\nMigrating and registering criminals...")

        # Iterate over the original (name-keyed) embeddings
        for name_key, embeddings_list in name_keyed_embeddings.items():

            # Use the name from the key for registration
            name = str(name_key).strip()
            if not name:
                print(f"Skipping empty or invalid name key: {name_key}")
                continue

            # Assign the new sequential ID
            ref_id = current_ref_id

            # Generate all mock data
            data = generate_mock_criminal_data(name)

            # --- 4. Update the in-memory dictionaries (The "cleaning") ---

            # Store the name mapping (ID -> Name)
            ref_dict[ref_id] = name

            # Store the embeddings using the new integer ID
            new_embeddings_dict[ref_id] = embeddings_list

            # --- 5. Insert data into MySQL ---

            sql = """INSERT INTO criminals 
                     (Name, Birth_date, Gender, Height_cm, Weight_kg, Special_marks, 
                      Crime_type, Description, Status, ref_id)
                      VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

            cursor.execute(sql, (
                data['Name'], data['Birth_date'], data['Gender'], data['Height_cm'],
                data['Weight_kg'], data['Special_marks'], data['Crime_type'],
                data['Description'], data['Status'], ref_id
            ))

            print(f"  -> Registered: {name} (New Ref ID: {ref_id})")

            current_ref_id += 1
            migrated_count += 1

        # 6. Save the final, cleaned pickle files
        save_pickle(REF_NAME_FILE, ref_dict)
        # Overwrites the old file with integer keys
        save_pickle(EMBEDDINGS_FILE, new_embeddings_dict)

        connection.commit()
        print("\n--- Migration Complete ---")
        print(
            f"Total records inserted into MySQL and updated in pickle files: {migrated_count}")
        print("Your Tkinter application can now use the clean ID-based data.")

    except mysql.connector.Error as err:
        print(f"\nMySQL Error: {err}")
        print("Please ensure your MySQL server is running and the credentials in DB_CONFIG are correct.")

    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")

    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()


if __name__ == "__main__":
    migrate_data()
