"""
CASHFLOW OS - Business Model

The core multi-tenant root entity. Every business-owned record in the
system (accounts, transactions, invoices, forecasts, etc.) carries a
business_id foreign key back to this table. A Business is never hard
deleted through normal application flow -- use `is_active` -- but the
FK/cascade behavior below keeps the schema consistent if it ever is.
"""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.action import Action
    from app.models.audit_log import AuditLog
    from app.models.bank_account import BankAccount
    from app.models.business_user import BusinessUser
    from app.models.cash_gap import CashGap
    from app.models.cashflow_forecast import CashflowForecast
    from app.models.cashflow_snapshot import CashflowSnapshot
    from app.models.consent import Consent
    from app.models.customer import Customer
    from app.models.expense import Expense
    from app.models.financing_request import FinancingRequest
    from app.models.invoice import Invoice
    from app.models.notification import Notification
    from app.models.obligation import Obligation
    from app.models.recommendation import Recommendation
    from app.models.recurring_expense import RecurringExpense
    from app.models.supplier import Supplier
    from app.models.transaction import Transaction


class Business(Base):
    """An SME entity onboarded onto CASHFLOW OS."""

    __tablename__ = "businesses"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    legal_name: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # India-centric identifiers, kept optional since not every tenant
    # will have them at signup time and other jurisdictions may not
    # use them at all.
    gstin: Mapped[str | None] = mapped_column(String(15), nullable=True)
    pan: Mapped[str | None] = mapped_column(String(10), nullable=True)

    industry: Mapped[str | None] = mapped_column(String(120), nullable=True)
    currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Kolkata", nullable=False)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # ------------------------------------------------------------------
    # Relationships
    # ------------------------------------------------------------------
    memberships: Mapped[List["BusinessUser"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    bank_accounts: Mapped[List["BankAccount"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    transactions: Mapped[List["Transaction"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    customers: Mapped[List["Customer"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    invoices: Mapped[List["Invoice"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    suppliers: Mapped[List["Supplier"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    obligations: Mapped[List["Obligation"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    expenses: Mapped[List["Expense"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    recurring_expenses: Mapped[List["RecurringExpense"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    cashflow_snapshots: Mapped[List["CashflowSnapshot"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    cashflow_forecasts: Mapped[List["CashflowForecast"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    cash_gaps: Mapped[List["CashGap"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    recommendations: Mapped[List["Recommendation"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    actions: Mapped[List["Action"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    financing_requests: Mapped[List["FinancingRequest"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    consents: Mapped[List["Consent"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    notifications: Mapped[List["Notification"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    audit_logs: Mapped[List["AuditLog"]] = relationship(back_populates="business")