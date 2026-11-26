"""SQLAlchemy models (database tables), like Eloquent models.

Importing every model here registers all tables on Base.metadata, which Alembic reads,
and lets relationships find each other by class name.
"""

from app.models.expense import Expense, ExpenseSplit, SplitType
from app.models.group import Group, GroupMember
from app.models.settlement import Settlement
from app.models.user import User

__all__ = ["Expense", "ExpenseSplit", "Group", "GroupMember", "Settlement", "SplitType", "User"]
