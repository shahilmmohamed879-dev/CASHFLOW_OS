"""
CASHFLOW OS - Models Package

Every ORM model must be imported here so that:

1. `Base.metadata` is fully populated before Alembic's `--autogenerate`
   diffs it against the database (see alembic/env.py, which imports
   this package rather than individual model modules).
2. String-based `relationship()` targets (declared via TYPE_CHECKING
   imports in each model, to avoid circular imports at module load
   time) can actually be resolved when SQLAlchemy configures mappers.

Do not import individual models directly from this package elsewhere
in the app (e.g. `from app.models import User`) purely as a style
choice to keep import graphs explicit -- import from the owning module
instead (`from app.models.user import User`). The __all__ below exists
for the metadata-discovery purpose described above and for convenience
in scripts/shells.
"""

from app.models.action import Action
from app.models.audit_log import AuditLog
from app.models.bank_account import BankAccount
from app.models.business import Business
from app.models.business_user import BusinessUser
from app.models.cash_gap import CashGap
from app.models.cashflow_forecast import CashflowForecast
from app.models.cashflow_snapshot import CashflowSnapshot
from app.models.consent import Consent
from app.models.customer import Customer
from app.models.expense import Expense
from app.models.financing_offer import FinancingOffer
from app.models.financing_request import FinancingRequest
from app.models.gap_cause import GapCause
from app.models.invoice import Invoice
from app.models.invoice_payment import InvoicePayment
from app.models.notification import Notification
from app.models.obligation import Obligation
from app.models.recommendation import Recommendation
from app.models.recurring_expense import RecurringExpense
from app.models.supplier import Supplier
from app.models.transaction import Transaction
from app.models.user import User

__all__ = [
    "Action",
    "AuditLog",
    "BankAccount",
    "Business",
    "BusinessUser",
    "CashGap",
    "CashflowForecast",
    "CashflowSnapshot",
    "Consent",
    "Customer",
    "Expense",
    "FinancingOffer",
    "FinancingRequest",
    "GapCause",
    "Invoice",
    "InvoicePayment",
    "Notification",
    "Obligation",
    "Recommendation",
    "RecurringExpense",
    "Supplier",
    "Transaction",
    "User",
]