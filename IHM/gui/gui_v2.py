"""
Fraud Detection System - Terminal UI
A terminal-based user interface for fraud detection system with navigation support.
"""

import os
from datetime import datetime
from typing import List, Dict, Any, Optional
#from controller.MainController import MainController 


class FraudDetectionUI:
    """
    Terminal-based UI for Fraud Detection System.
    Provides navigation between different tabs using arrow keys.
    Follows SOLID principles with single responsibility for each method.
    """
    
    def __init__(self, controller):
        """
        Initialize the UI with a controller instance.
        
        Args:
            controller: MainController instance for business logic
        """
        self.controller = controller
        self.current_tab = 0
        self.tabs = ["Main Menu", "Alerts", "Add Transaction", "About"]
        self.running = True
        
    def clear_screen(self):
        """Clear the terminal screen for better UX."""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_header(self, tab_name: str):
        """
        Display the application header with current tab name.
        
        Args:
            tab_name: Name of the current tab
        """
        print("=" * 60)
        print(" " * 18 + "FRAUD DETECTION")
        print("=" * 60)
        print(f"\nCurrent Tab: {tab_name}")
        print("-" * 60)
    
    def get_input(self, prompt: str) -> str:
        """
        Get user input with a prompt.
        
        Args:
            prompt: The prompt message to display
            
        Returns:
            User input as string
        """
        return input(f"\n{prompt}: ").strip()
    
    def validate_float(self, value: str, field_name: str) -> Optional[float]:
        """
        Validate if a string can be converted to float.
        
        Args:
            value: String value to validate
            field_name: Name of the field for error message
            
        Returns:
            Float value if valid, None otherwise
        """
        try:
            return float(value)
        except ValueError:
            print(f"\n❌ Error: {field_name} must be a number!")
            return -1
    
    def validate_date(self, date_str: str, field_name: str) -> Optional[str]:
        """
        Validate and parse date string to ISO format.
        
        Args:
            date_str: Date string in format DD/MM/YYYY or DD/MM/YYYY HH:MM:SS
            field_name: Name of the field for error message
            
        Returns:
            ISO formatted date string if valid, None otherwise
        """
        try:
            # Try with time first
            if ' ' in date_str:
                dt = datetime.strptime(date_str, "%d/%m/%Y %H:%M:%S")
            else:
                dt = datetime.strptime(date_str, "%d/%m/%Y")
            return str(dt.isoformat())
        except ValueError:
            #print(f"\n❌ Error: {field_name} must be in format DD/MM/YYYY or DD/MM/YYYY HH:MM:SS!")
            return str(date_str)
    
    def run(self):
        """Main loop to run the UI."""
        while self.running:
            self.display_main_menu()

    # ==================== TAB 1: MAIN MENU ====================

    def display_main_menu(self):
        """
        Display the main menu with navigation options.
        Uses simple number selection for navigation.
        """
        self.clear_screen()
        self.display_header("Main Menu")

        print("\nPlease select an option:\n")
        print("1. View Alerts")
        print("2. Add Transaction")
        print("3. About")
        print("4. Exit")

        choice = self.get_input("\nEnter your choice (1-4)")

        if choice == "1":
            self.display_alerts_tab()
        elif choice == "2":
            self.display_add_transaction_tab()
        elif choice == "3":
            self.display_about_tab()
        elif choice == "4":
            self.confirm_exit()
        else:
            print("\n❌ Invalid choice! Press Enter to continue...")
            input()
    
    def confirm_exit(self):
        """Confirm before exiting the application."""
        print("\n⚠️  Are you sure you want to exit? (y/n)")
        choice = input().strip().lower()
        if choice == 'y':
            self.running = False
            print("\n👋 Thank you for using Fraud Detection System!")
    
    # ==================== TAB 2: ALERTS ====================
    
    def display_alerts_tab(self):
        """
        Display alerts retrieved from the controller.
        Shows a list of fraud alerts with their details.
        """
        self.clear_screen()
        self.display_header("Alerts")
        
        # Get alerts from controller
        alerts = self.controller.get_alerts()
        
        #TODO voir format des alertes, potentiels modifs
        if not alerts:
            print("\n✅ No alerts found. System is clean!")
        else:
            print(f"\n⚠️  Found {len(alerts)} alert(s):\n")
            
            for idx, alert in enumerate(alerts, 1):
                print(f"\n{'='*50}")
                print(f"Alert #{idx}")
                print(f"{'='*50}")
                print(f"Type: {alert.get('alertType', 'N/A')}")
                print(f"Detected: {alert.get('detectedTimestamp', 'N/A')}")
                print(f"Flagged Transactions: {alert.get('flaggedTransactions', 'N/A')}")
        
        print("\n" + "-" * 60)
        input("\nPress Enter to return to main menu...")
    
    # ==================== TAB 3: ADD TRANSACTION ====================
    
    def display_add_transaction_tab(self):
        """
        Display the add transaction interface.
        Collects transaction data and handles card/account/merchant creation.
        """
        self.clear_screen()
        self.display_header("Add Transaction")
        
        print("\n📝 Enter transaction details:\n")
        
        # Collect transaction data
        transaction_data = self.collect_transaction_data()
        
        if transaction_data:
            # Check and handle card existence
            if self.handle_card_creation(transaction_data['sourceCardId']):
                # Direct call to controller
                self.controller.add_transaction(
                    transactionId = transaction_data['transactionId'],
                    sourceCardId = transaction_data['sourceCardId'],
                    destBankAccountId = transaction_data['destBankAccountId'],
                    amount = transaction_data['amount'],
                    currency = transaction_data['currency'],
                    transactionDate = transaction_data['transactionDate'],
                    latitude = transaction_data['latitude'],
                    longitude = transaction_data['longitude'],
                    country = transaction_data['country'])
                print("\n✅ Transaction added successfully!")
            else:
                print("\n❌ Transaction cancelled.")
        
        input("\nPress Enter to return to main menu...")
    
    def collect_transaction_data(self) -> Optional[Dict[str, Any]]:
        """
        Collect all transaction data from user input.
        
        Returns:
            Dictionary with transaction data if all inputs are valid, None otherwise
        """
        data = {}
        
        # Transaction ID
        trans_id = self.get_input("Transaction ID (string)")
        data['transactionId'] = trans_id
        
        # Source Card ID
        card_id = self.get_input("Source Card ID (string)")
        data['sourceCardId'] = card_id
        
        # Destination Bank Account ID
        account_id = self.get_input("Destination Bank Account ID (string)")
        data['destBankAccountId'] = account_id
        
        # Amount
        amount = self.get_input("Amount (float)")
        validated_amount = self.validate_float(amount, "Amount")
        if validated_amount is None:
            return None
        data['amount'] = validated_amount
        
        # Currency
        data['currency'] = self.get_input("Currency (e.g., USD, EUR)(Press Enter to skip)")
        
        # Transaction Date
        print("\nTransaction Date (format: DD/MM/YYYY HH:MM:SS)(Press Enter to skip)")
        date = self.get_input("Date and Time")
        validated_date = self.validate_date(date, "Transaction Date")
        if validated_date is None:
            return None
        data['transactionDate'] = validated_date
        
        # Latitude
        lat = self.get_input("Latitude (float)(Press Enter to skip)")
        validated_lat = self.validate_float(lat, "Latitude")
        if validated_lat is None:
            return None
        data['latitude'] = validated_lat
        
        # Longitude
        lon = self.get_input("Longitude (float)(Press Enter to skip)")
        validated_lon = self.validate_float(lon, "Longitude")
        if validated_lon is None:
            return None
        data['longitude'] = validated_lon
        
        # Country
        data['country'] = self.get_input("Country")
        
        return data
    
    def handle_card_creation(self, card_id: int) -> bool:
        """
        Check if card exists and handle creation if necessary.
        
        Args:
            card_id: The card ID to check
            
        Returns:
            True if card exists or was created successfully, False otherwise
        """
        # Check if card exists
        card_exists = self.controller.check_card_exists(card_id)
        
        if not card_exists:
            print(f"\n⚠️  Card {card_id} does not exist in the database.")
            create = self.get_input("Would you like to create it? (y/n)")
            
            if create.lower() != 'y':
                return False
            
            # Get account number to link
            account_number = self.get_input("Enter Account Number to link this card to")
            
            # Handle account creation if needed
            if not self.handle_account_creation(account_number):
                return False
            
            # Collect card data
            card_data = self.collect_card_data(card_id, account_number)
            if card_data:
                # Direct call to controller
                self.controller.create_card(
                    cardNumber=card_data['cardNumber'],
                    cardHolderName=card_data['cardHolderName'],
                    bankAccountNumber=card_data['bankAccountNumber'],
                    expirationDate=card_data['expirationDate'],
                    cvv=card_data['cvv'],
                    creditLimit=card_data['creditLimit'],
                    availableCredit=card_data['availableCredit'],
                    issuedAt=card_data['issuedAt']
                )
                print(f"\n✅ Card {card_id} created successfully!")
                return True
            return False
        
        return True
    
    def collect_card_data(self, card_number: int, account_number: str) -> Optional[Dict[str, Any]]:
        """
        Collect card data from user.
        
        Args:
            card_number: The card number
            account_number: The associated account number
            
        Returns:
            Dictionary with card data if valid, None otherwise
        """
        print("\n📝 Enter card details:\n")
        
        data = {
            'cardNumber': str(card_number),
            'bankAccountNumber': account_number
        }
        
        data['cardHolderName'] = self.get_input("Card Holder Name")
        
        exp_date = self.get_input("Expiration Date (DD/MM/YYYY)")
        validated_exp = self.validate_date(exp_date, "Expiration Date")
        if validated_exp is None:
            return None
        data['expirationDate'] = validated_exp
        
        data['cvv'] = self.get_input("CVV")
        
        credit_limit = self.get_input("Credit Limit (float)")
        validated_limit = self.validate_float(credit_limit, "Credit Limit")
        if validated_limit is None:
            return None
        data['creditLimit'] = validated_limit
        
        available = self.get_input("Available Credit (float)")
        validated_available = self.validate_float(available, "Available Credit")
        if validated_available is None:
            return None
        data['availableCredit'] = validated_available
        
        issued_at = self.get_input("Issued At (DD/MM/YYYY)")
        validated_issued = self.validate_date(issued_at, "Issued At")
        if validated_issued is None:
            return None
        data['issuedAt'] = validated_issued
        
        return data
    
    def handle_account_creation(self, account_number: str) -> bool:
        """
        Check if account exists and handle creation if necessary.
        
        Args:
            account_number: The account number to check
            
        Returns:
            True if account exists or was created successfully, False otherwise
        """
        # Check if account exists
        account_exists = self.controller.check_account_exists(account_number)
        
        if not account_exists:
            print(f"\n⚠️  Account {account_number} does not exist in the database.")
            create = self.get_input("Would you like to create it? (y/n)")
            
            if create.lower() != 'y':
                return False
            
            # Get merchant ID to link
            merchant_id = self.get_input("Enter Merchant ID to link this account to")
            
            # Handle merchant creation if needed
            if not self.handle_merchant_creation(merchant_id):
                return False
            
            # Collect account data
            account_data = self.collect_account_data(account_number, merchant_id)
            if account_data:
                # Direct call to controller
                self.controller.create_account(
                    accountNumber=account_data['accountNumber'],
                    accountType=account_data['accountType'],
                    ownerId=account_data['ownerId'],
                    balance=account_data['balance'],
                    currency=account_data['currency'],
                    openedAt=account_data['openedAt']
                )
                print(f"\n✅ Account {account_number} created successfully!")
                return True
            return False
        
        return True
    
    def collect_account_data(self, account_number: str, owner_id: str) -> Optional[Dict[str, Any]]:
        """
        Collect account data from user.
        
        Args:
            account_number: The account number
            owner_id: The merchant/owner ID
            
        Returns:
            Dictionary with account data if valid, None otherwise
        """
        print("\n📝 Enter account details:\n")
        
        data = {
            'accountNumber': account_number,
            'ownerId': owner_id
        }
        
        data['accountType'] = self.get_input("Account Type (e.g., checking, savings)")
        
        balance = self.get_input("Balance (float)")
        validated_balance = self.validate_float(balance, "Balance")
        if validated_balance is None:
            return None
        data['balance'] = validated_balance
        
        data['currency'] = self.get_input("Currency (e.g., USD, EUR)")
        
        opened_at = self.get_input("Opened At (DD/MM/YYYY)")
        validated_opened = self.validate_date(opened_at, "Opened At")
        if validated_opened is None:
            return None
        data['openedAt'] = validated_opened
        
        return data
    
    def handle_merchant_creation(self, merchant_id: str) -> bool:
        """
        Check if merchant exists and handle creation if necessary.
        
        Args:
            merchant_id: The merchant ID to check
            
        Returns:
            True if merchant exists or was created successfully, False otherwise
        """
        # Check if merchant exists
        merchant_exists = self.controller.check_merchant_exists(merchant_id)
        
        if not merchant_exists:
            print(f"\n⚠️  Merchant {merchant_id} does not exist in the database.")
            create = self.get_input("Would you like to create it? (y/n)")
            
            if create.lower() != 'y':
                return False
            
            # Collect merchant data
            merchant_data = self.collect_merchant_data(merchant_id)
            if merchant_data:
                # Direct call to controller
                self.controller.create_merchant(
                    merchantId=merchant_data['merchantId'],
                    ownerFirstName=merchant_data['ownerFirstName'],
                    ownerLastName=merchant_data['ownerLastName'],
                    ownerEmail=merchant_data['ownerEmail'],
                    ownerPhone=merchant_data['ownerPhone'],
                    street=merchant_data['street'],
                    city=merchant_data['city'],
                    state=merchant_data['state'],
                    zipCode=merchant_data['zipCode'],
                    country=merchant_data['country'],
                    dateOfBirth=merchant_data['dateOfBirth'],
                    dateOfCreation=merchant_data['dateOfCreation']
                )
                print(f"\n✅ Merchant {merchant_id} created successfully!")
                return True
            return False
        
        return True
    
    def collect_merchant_data(self, merchant_id: str) -> Optional[Dict[str, Any]]:
        """
        Collect merchant data from user.
        
        Args:
            merchant_id: The merchant ID
            
        Returns:
            Dictionary with merchant data if valid, None otherwise
        """
        print("\n📝 Enter merchant details:\n")
        
        data = {'merchantId': merchant_id}
        
        data['ownerFirstName'] = self.get_input("Owner First Name")
        data['ownerLastName'] = self.get_input("Owner Last Name")
        data['ownerEmail'] = self.get_input("Owner Email")
        data['ownerPhone'] = self.get_input("Owner Phone")
        data['street'] = self.get_input("Street Address")
        data['city'] = self.get_input("City")
        data['state'] = self.get_input("State")
        data['zipCode'] = self.get_input("Zip Code")
        data['country'] = self.get_input("Country")
        
        dob = self.get_input("Date of Birth (DD/MM/YYYY)")
        validated_dob = self.validate_date(dob, "Date of Birth")
        if validated_dob is None:
            return None
        data['dateOfBirth'] = validated_dob
        
        doc = self.get_input("Date of Creation (DD/MM/YYYY)")
        validated_doc = self.validate_date(doc, "Date of Creation")
        if validated_doc is None:
            return None
        data['dateOfCreation'] = validated_doc
        
        return data
    
    # ==================== TAB 4: ABOUT ====================
    
    def display_about_tab(self):
        """Display information about the project and team members."""
        self.clear_screen()
        self.display_header("About")
        
        print("\n" + "="*60)
        print(" " * 18 + "PROJECT INFORMATION")
        print("="*60)
        
        print("\n📊 Project: Fraud Detection System")
        print("🎓 Academic Project")
        print("\n" + "-"*60)
        print("\n👥 Team Members:\n")
        print("   • DEBRUILLE Romain")
        print("   • LEVERRIER Mathys")
        print("   • MARCHIVE Andrea")
        print("   • MEMSOUT Naïm")
        print("\n" + "-"*60)
        print("\n📅 Year: 2024-2025")
        print("🏫 Université de Tours - Faculté des Sciences et Techniques")
        print("\n" + "="*60)
        
        input("\nPress Enter to return to main menu...")


# ==================== TESTING CODE ====================

class MockController:
    """Mock controller for testing the UI without actual backend."""
    
    def get_alerts(self) -> List[Dict[str, Any]]:
        """Return mock alerts for testing."""
        return [
            {
                "alertType": "Suspicious Transaction Pattern",
                "detectedTimestamp": "2024-12-14 10:30:45",
                "flaggedTransactions": "[TX-1001, TX-1002, TX-1003]"
            },
            {
                "alertType": "High-Risk Location",
                "detectedTimestamp": "2024-12-14 11:15:22",
                "flaggedTransactions": "[TX-2001]"
            }
        ]
    
    def check_card_exists(self, card_id: int) -> bool:
        """Mock card existence check."""
        return False
    
    def check_account_exists(self, account_number: str) -> bool:
        """Mock account existence check."""
        return False
    
    def check_merchant_exists(self, merchant_id: str) -> bool:
        """Mock merchant existence check."""
        return False
    
    def create_card(self, card_data: Dict[str, Any]):
        """Mock card creation."""
        print(f"[MOCK] Creating card with data: {card_data}")
    
    def create_account(self, account_data: Dict[str, Any]):
        """Mock account creation."""
        print(f"[MOCK] Creating account with data: {account_data}")
    
    def create_merchant(self, merchant_data: Dict[str, Any]):
        """Mock merchant creation."""
        print(f"[MOCK] Creating merchant with data: {merchant_data}")
    
    def add_transaction(self, transaction_data: Dict[str, Any]):
        """Mock transaction addition."""
        print(f"[MOCK] Adding transaction with data: {transaction_data}")


if __name__ == "__main__":
    # Create mock controller for testing
    mock_controller = MockController()
    
    # Initialize and run UI
    ui = FraudDetectionUI(mock_controller)
    ui.run()