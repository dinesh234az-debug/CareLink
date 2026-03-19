import sqlite3

def migrate():
    conn = sqlite3.connect('carelink.db')
    cursor = conn.cursor()
    
    # Create vitals table first as it's a dependency
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vitals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            recorded_by INTEGER,
            temperature VARCHAR(20),
            blood_pressure VARCHAR(20),
            pulse_rate VARCHAR(20),
            respiratory_rate VARCHAR(20),
            oxygen_saturation VARCHAR(20),
            weight VARCHAR(20),
            height VARCHAR(20),
            recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(patient_id) REFERENCES patient(id),
            FOREIGN KEY(recorded_by) REFERENCES user(id)
        )
    ''')
    print("Checked/Created vitals table")

    # Comprehensive schema definitions for existing tables
    schema_goals = {
        'patient': [
            ('user_id', 'INTEGER'),
            ('email', 'VARCHAR(150)'),
            ('current_status', "VARCHAR(50) DEFAULT 'Outpatient'"),
            ('created_at', 'DATETIME')
        ],
        'appointment': [
            ('vitals_id', 'INTEGER'),
            ('created_at', 'DATETIME')
        ],
        'billing': [
            ('invoice_no', 'VARCHAR(50)'),
            ('created_at', 'DATETIME')
        ],
        'laboratory': [
            ('price', 'FLOAT'),
            ('is_billed', 'BOOLEAN'),
            ('created_at', 'DATETIME')
        ],
        'ward': [
            ('daily_rate', 'FLOAT'),
            ('is_billed', 'BOOLEAN'),
            ('nursing_notes', 'TEXT'),
            ('treatment_plan', 'TEXT'),
            ('discharge_summary', 'TEXT'),
            ('created_at', 'DATETIME')
        ],
        'pharmacy': [
            ('created_at', 'DATETIME')
        ],
        'prescription': [
            ('is_billed', 'BOOLEAN'),
            ('date_dispensed', 'DATETIME')
        ]
    }
    
    for table, columns_to_add in schema_goals.items():
        try:
            cursor.execute(f"PRAGMA table_info({table})")
            existing_columns = [c[1] for c in cursor.fetchall()]
            
            for col_name, col_type in columns_to_add:
                if col_name not in existing_columns:
                    try:
                        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_type}")
                        print(f"Added {col_name} to {table} table")
                    except Exception as e:
                        print(f"Error adding {col_name} to {table}: {e}")
        except Exception as e:
            print(f"Table {table} does not exist or error: {e}")
                    
    conn.commit()
    conn.close()
    print("Migration check finished")

if __name__ == "__main__":
    migrate()
