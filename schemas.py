from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List
from decimal import Decimal
from datetime import datetime
import enum

# --- ENUMLAR ---

class AccountType(str, enum.Enum):
    CASH = "cash"
    CREDIT_CARD = "credit"
    BANK = "bank"

class RecurringPeriod(str, enum.Enum):
    MONTHLY = "monthly"
    YEARLY = "yearly"
    WEEKLY = "weekly"

# --- USER SCHEMAS ---
class UserBase(BaseModel):
    username: str
    email: EmailStr
    phone_number: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# --- ACCOUNT SCHEMAS ---
class AccountBase(BaseModel):
    name: str
    type: AccountType
    balance: Decimal = 0

class AccountCreate(AccountBase):
    pass

class AccountResponse(AccountBase):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)


# --- CATEGORY SCHEMAS ---
class CategoryBase(BaseModel):
    name: str

class CategoryCreate(CategoryBase):
    pass

class CategoryResponse(CategoryBase):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)


# --- EXPENSE SCHEMAS ---
class ExpenseBase(BaseModel):
    title: str
    amount: Decimal = Field(gt=0)
    category_id: Optional[int] = None 
    account_id: Optional[int] = None

class ExpenseCreate(ExpenseBase):
    pass

class ExpenseResponse(ExpenseBase):
    id: int
    date: datetime 
    user_id: int
    model_config = ConfigDict(from_attributes=True)


# --- REPORT SCHEMAS ---
class ExpenseByCategory(BaseModel):
    category_name: str
    total_amount: Decimal
    model_config = ConfigDict(from_attributes=True)


# --- BUDGET SCHEMAS ---
class BudgetBase(BaseModel):
    amount_limit: Decimal = Field(gt=0)
    category_id: int
    # DÜZELTME: default_factory kullanıldı! (Her seferinde taze hesaplar)
    month: Optional[int] = Field(default_factory=lambda: datetime.now().month)
    year: Optional[int] = Field(default_factory=lambda: datetime.now().year)

class BudgetCreate(BudgetBase):
    pass

class BudgetResponse(BudgetBase):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)

class BudgetStatus(BaseModel):
    category_name: str
    limit: Decimal
    spent: Decimal
    remaining: Decimal
    usage_percent: float
    # DÜZELTME: Config eklendi
    model_config = ConfigDict(from_attributes=True)


# --- INCOME SCHEMAS ---
class IncomeBase(BaseModel):
    title: str
    amount: Decimal = Field(gt=0)
    account_id: Optional[int] = None

class IncomeCreate(IncomeBase):
    pass

class IncomeResponse(IncomeBase):
    id: int
    date: datetime
    user_id: int
    model_config = ConfigDict(from_attributes=True)


# --- RECURRING EXPENSE SCHEMAS ---
class RecurringExpenseBase(BaseModel):
    title: str
    amount: Decimal = Field(gt=0)
    period: RecurringPeriod
    account_id: int
    category_id: Optional[int] = None
    # DÜZELTME: default_factory kullanıldı!
    start_date: datetime = Field(default_factory=datetime.now)

class RecurringExpenseCreate(RecurringExpenseBase):
    pass

class RecurringExpenseResponse(RecurringExpenseBase):
    id: int
    # DÜZELTME: Senin yaptığın ':' düzeltmesi burada geçerli, harika!
    next_due_date: datetime
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

# --- TRANSFER SCHEMAS ---

class TransferBase(BaseModel):
    from_account_id: int
    to_account_id: int
    amount: Decimal = Field(gt=0)
    description: Optional[str] = None

class TransferCreate(TransferBase):
    pass

class TransferResponse(TransferBase):
    id: int
    date: datetime
    user_id: int
    model_config = ConfigDict(from_attributes=True)

class LogResponse(BaseModel):
    id: int
    action: str
    details: str
    timestamp: datetime
    
    model_config = ConfigDict(from_attributes=True)

class DashboardData(BaseModel):
    total_balance: Decimal
    monthly_income: Decimal
    monthly_expense: Decimal
    cash_flow: Decimal
    last_activities: List[LogResponse]

    model_config = ConfigDict(from_attributes=True)