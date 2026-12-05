"""
### 4. Transaction Class
#### Properties:
- Transaction ID
- Member (Associated member)
- Amount Paid
- Payment Date
- Membership Type/Service Paid For
#### Methods:
1. Constructor: Initializes transaction details.
2. process_payment(member, amount, service): Handles payment and updates membership
status.
3. generate_receipt(): Generates a transaction receipt.
"""

from .ID import ID
from datetime import datetime, timedelta
from .Member import Member, MembershipType  # MembershipType is now top-level


from datetime import datetime, timedelta


class Transaction(ID):
    """
    Represents a payment transaction for a member, including service, amount, and validity period.

    Class Attributes:
        ALL_TRANSACTION_LIST (dict): Registry of all Transaction instances, keyed by transaction ID.
    """

    ALL_TRANSACTION_LIST = {}

    def __init__(self, member, amount_paid, service, payment_date=None):
        """
        Initializes a Transaction instance.

        Args:
            member (Member): The member associated with the transaction.
            amount_paid (float): The amount paid.
            service (MembershipType or str): The service purchased (e.g., membership type or description).
            payment_date (datetime, optional): The payment date. Defaults to now.
        """
        super().__init__()
        self._member = member
        self._amount_paid = amount_paid
        self._service = service
        self._payment_date = payment_date if payment_date else datetime.now()
        self._paid_till = self._payment_date + timedelta(
            weeks=2
        )  # Valid for two weeks from payment date
        Transaction.ALL_TRANSACTION_LIST[self.id] = self  # Register this transaction

    def paid(self):
        """
        Checks if the membership or service is still valid.

        Returns:
            bool: True if current date is before the paid-till date, else False.
        """
        return datetime.now() < self._paid_till

    @property
    def member(self):
        """Member: The member associated with the transaction."""
        return self._member

    @property
    def amount_paid(self):
        """float: The amount paid in the transaction."""
        return self._amount_paid

    @property
    def payment_date(self):
        """datetime: The date and time of payment."""
        return self._payment_date

    @property
    def service(self):
        """MembershipType or str: The service purchased in the transaction."""
        return self._service

    def process_payment(self, member, amount, service):
        """
        Handles payment and updates the member's membership type if applicable.

        Args:
            member (Member): The member making the payment.
            amount (float): The amount paid.
            service (MembershipType or str): The service purchased.
        """
        self._member = member
        self._amount_paid = amount
        self._service = service
        self._payment_date = datetime.now()
        self._paid_till = self._payment_date + timedelta(weeks=2)
        # Update member's membership if applicable
        if hasattr(member, "update_membership") and isinstance(service, MembershipType):
            member.update_membership(service)

    def generate_receipt(self):
        """
        Generates a formatted transaction receipt.

        Returns:
            str: The transaction receipt.
        """
        return (
            f"--- Transaction Receipt ---\n"
            f"Transaction ID: {self.id}\n"
            f"Member: {self._member}\n"
            f"Amount Paid: ${self._amount_paid:.2f}\n"
            f"Service: {self._service}\n"
            f"Date: {self._payment_date.strftime('%Y-%m-%d %H:%M:%S')}\n"
        )

    def __str__(self):
        """
        Returns a string representation of the transaction.

        Returns:
            str: Human-readable transaction information.
        """
        return (
            f"Transaction - {super().__str__()}\n"
            f"\tMember: {self._member}\n"
            f"\tAmount Paid: ${self._amount_paid:.2f}\n"
            f"\tService: {self._service}\n"
            f"\tPayment Date: {self._payment_date.strftime('%Y-%m-%d %H:%M:%S')}\n"
        )


# Example usage:
if __name__ == "__main__":
    from Member import Member, MembershipType

    member = Member("Alice", "Wonderland", 30, MembershipType.Basic)
    transaction = Transaction(member, 99.99, MembershipType.Premium)
    print(transaction)
    print(transaction.generate_receipt())
    # Simulate a new payment and upgrade
    transaction.process_payment(member, 149.99, MembershipType.VIP)
    print(transaction.generate_receipt())
