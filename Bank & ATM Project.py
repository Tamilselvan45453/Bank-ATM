import random
from twilio.rest import Client
import mysql.connector

# --- Twilio setup (replace with your details) ---
account_sid = "ACe6d055ca92ae57aa1a687500b190ee18"
auth_token = "c734d5d73c3a8dca4cf59e1e9b6ab43c"
twilio_number = "+14482175223"  # include + and country code

client = Client(account_sid, auth_token)

# --- MySQL Database setup ---
mydb = mysql.connector.connect(
    host='localhost',
    user='root',
    password='Tamilselvan26',
    database='Bankaccount'
)
mycursor = mydb.cursor()

# --- Ensure 'Adress' column exists ---
try:
    mycursor.execute("DESCRIBE customers")
    columns = [col[0] for col in mycursor.fetchall()]
    if 'Adress' not in columns:
        mycursor.execute("ALTER TABLE customers ADD COLUMN Adress VARCHAR(50)")
        mydb.commit()
        print("✅ Added missing column 'Adress' to customers table.")
except mysql.connector.errors.ProgrammingError:
    # If the table doesn't exist yet, create it
    mycursor.execute('''
    CREATE TABLE IF NOT EXISTS customers (
        id INT AUTO_INCREMENT PRIMARY KEY,
        account_no VARCHAR(20),
        name VARCHAR(60),
        dob DATE,
        mobile VARCHAR(15),
        adhar VARCHAR(20),
        pan VARCHAR(20),
        Adress VARCHAR(50),
        balance FLOAT DEFAULT 0
    )
    ''')
    mydb.commit()
    print("✅ Customers table created successfully.")


# --- Create new account ---
def create_account():
    name = input("Enter Name: ")
    dob = input("Enter DOB (YYYY-MM-DD): ")
    mobile = input("Enter Mobile Number (10 digits): ")
    adhar = input("Enter Aadhaar Number: ")
    pan = input("Enter PAN Number: ")
    Adress = input("Enter Address: ")

    #---Starting Deposite---
    deposit=float(input("Enter your Opening Deposit Amount: ")) 

    # Generate random 10-digit account number
    account_no = str(random.randint(1000000000, 9999999999))

    # Insert data into MySQL
    mycursor.execute('''
        INSERT INTO customers (account_no, name, dob, mobile, adhar, pan, Adress, balance)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    ''', (account_no, name, dob, mobile, adhar, pan, Adress,deposit))
    mydb.commit()

    # Send confirmation SMS
    mobile = "+91" + mobile  # add country code
    msg = f"Hello {name}, your new Bank Account {account_no} has been created successfully!"
    try:
        client.messages.create(to=mobile, from_=twilio_number, body=msg)
        print("📩 SMS sent successfully!")
    except Exception as e:
        print("⚠️ SMS could not be sent:", e)

    print(f"✅ Account created successfully! Your Account No: {account_no}")

# --- Deposit Money ---
def deposit_money():
    acc = input("Enter Account Number: ")
    amount = float(input("Enter amount to deposit: "))
    mycursor.execute("SELECT balance FROM customers WHERE account_no=%s", (acc,))
    result = mycursor.fetchone()
    if result:
        new_balance = result[0] + amount
        mycursor.execute("UPDATE customers SET balance=%s WHERE account_no=%s", (new_balance, acc))
        mydb.commit()
        print(f"✅ ₹{amount} deposited successfully. New balance: ₹{new_balance}")
    else:
        print("❌ Account not found!")

# --- Withdraw Money ---
def withdraw_money():
    acc = input("Enter Account Number: ")
    amount = float(input("Enter amount to withdraw: "))
    mycursor.execute("SELECT balance FROM customers WHERE account_no=%s", (acc,))
    result = mycursor.fetchone()
    if result:
        if result[0] >= amount:
            new_balance = result[0] - amount
            mycursor.execute("UPDATE customers SET balance=%s WHERE account_no=%s", (new_balance, acc))
            mydb.commit()
            print(f"✅ ₹{amount} withdrawn successfully. Remaining balance: ₹{new_balance}")
        else:
            print("⚠️ Insufficient balance!")
    else:
        print("❌ Account not found!")

# --- Balance Enquiry ---
def balance_enquiry():
    acc = input("Enter Account Number: ")
    mycursor.execute("SELECT name, balance FROM customers WHERE account_no=%s", (acc,))
    result = mycursor.fetchone()
    if result:
        print(f"👤 Name: {result[0]} | 💰 Balance: ₹{result[1]}")
    else:
        print("❌ Account not found!")

# --- Show All Customers ---
def show_all_customers():
    mycursor.execute("SELECT * FROM customers")
    for row in mycursor.fetchall():
        print(row)

# --- Main Menu ---
while True:
    print("\n🏧 BANK & ATM MENU")
    print("1. Create Account")
    print("2. Deposit Money")
    print("3. Withdraw Money")
    print("4. Balance Enquiry")
    print("5. Show All Customers")
    print("6. Exit")

    ch = input("Enter choice: ")

    if ch == '1':
        create_account()
    elif ch == '2':
        deposit_money()
    elif ch == '3':
        withdraw_money()
    elif ch == '4':
        balance_enquiry()
    elif ch == '5':
        show_all_customers()
    elif ch == '6':
        print("👋 Thank you for using our Bank System!")
        break
    else:
        print("❌ Invalid choice! Please try again.")
