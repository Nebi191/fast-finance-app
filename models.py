from sqlite3.dbapi2 import Timestamp
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Numeric, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
from datetime import datetime
import enum
from typing import List


class AccountType(str, enum.Enum):
    CASH = "cash"          
    CREDIT_CARD = "credit" 
    BANK = "bank"           

class RecurringPeriod(str, enum.Enum):
    MONTHLY = "monthly"
    YEARLY = "yearly"
    WEEKLY = "weekly"



class User(Base):
    __tablename__ = "users" 
    
    __table_args__ = {'extend_existing': True} 

    
    id = Column(Integer, primary_key=True, index=True) 
    username = Column(String, unique=True, index=True) 
    email = Column(String, unique=True, index=True)    
    phone_number = Column(String)                      
    hashed_password = Column(String)                   

    
    expenses = relationship("Expense", back_populates="owner", cascade="all, delete-orphan")
    categories = relationship("Category", back_populates="owner", cascade="all, delete-orphan")
    budgets = relationship("Budget", back_populates="owner", cascade="all, delete-orphan")
    incomes = relationship("Income", back_populates="owner", cascade="all, delete-orphan")
    transfers = relationship("Transfer", back_populates="owner", cascade="all, delete-orphan")
    logs = relationship("AuditLog", back_populates="owner", cascade="all, delete-orphan")
    
    
    accounts = relationship("Account", back_populates="owner", cascade="all, delete-orphan")
    recurring_expenses = relationship("RecurringExpense", back_populates="owner", cascade="all, delete-orphan")


class Account(Base):
    __tablename__ = "accounts" 

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False) 
    
    
    type = Column(Enum(AccountType), nullable=False) 
    
    
    balance = Column(Numeric(10, 2), default=0) 

    
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))

    
    owner = relationship("User", back_populates="accounts")
    expenses = relationship("Expense", back_populates="account")
    incomes = relationship("Income", back_populates="account")
    recurring_expenses = relationship("RecurringExpense", back_populates="account")


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False) 
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))

    owner = relationship("User", back_populates="categories")
    expenses = relationship("Expense", back_populates="category")


class RecurringExpense(Base):
    __tablename__ = "recurring_expenses"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    period = Column(Enum(RecurringPeriod), default=RecurringPeriod.MONTHLY)


    start_date = Column(DateTime(timezone=True), default=datetime.now)
    next_due_date = Column(DateTime(timezone=True), nullable=False)

    is_active = Column(Boolean, default=True)

    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="SET NULL"))
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="SET NULL"))
    
    owner = relationship("User", back_populates="recurring_expenses")

    account = relationship("Account", back_populates="recurring_expenses")

class Expense(Base):
    
    __tablename__ = "user_expenses" 
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False) 
    amount = Column(Numeric(10, 2), nullable=False)
    
    
    date = Column(DateTime(timezone=True), default=datetime.now) 

   
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    
    
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)
    
    
    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="SET NULL"), nullable=True)

    owner = relationship("User", back_populates="expenses")
    category = relationship("Category", back_populates="expenses")
    account = relationship("Account", back_populates="expenses")

class Budget(Base):
    __tablename__ = "budgets"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    amount_limit = Column(Numeric(10,2), nullable=False)

    month = Column(Integer, default=datetime.now().month)
    year = Column(Integer, default=datetime.now().year)

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="CASCADE"))

    owner = relationship("User", back_populates="budgets")
    category = relationship("Category")
     

class Income(Base):
    __tablename__ = "incomes"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    date = Column(DateTime(timezone=True), default=datetime.now)
    
    # --- DÜZELTİLMİŞ KISIM ---
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    # Burada eskiden iki tane account_id vardı, şimdi tek:
    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="SET NULL"))

    owner = relationship("User", back_populates="incomes")
    account = relationship("Account", back_populates="incomes")


class Transfer(Base):
    __tablename__ = "transfers"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Numeric(10, 2), nullable=False)
    description = Column(String, nullable=True)
    date = Column(DateTime(timezone=True), default=datetime.now)

   
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    
    from_account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"))
    to_account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"))


    owner = relationship("User", back_populates="transfers", foreign_keys=[user_id])
    
    from_account = relationship("Account", foreign_keys=[from_account_id])
    to_account = relationship("Account", foreign_keys=[to_account_id]) #buradan devam transfer test yapılacak!


class AuditLog(Base):
    __tablename__ = "audit_logs"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String, nullable=False)
    details = Column(String, nullable=True)
    timestamp = Column(DateTime(timezone=True), default=datetime.now)

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    owner = relationship("User", back_populates="logs")

class TokenBlockList(Base):
    __tablename__ = "token_blocklist"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String, unique=True, index=True)
    logout_date = Column(DateTime(timezone=True), default= datetime.now)