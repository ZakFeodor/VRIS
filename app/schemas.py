from typing import Annotated

from pydantic import BaseModel, Field, EmailStr


class Base(BaseModel):
    pass

class RegisterForm(BaseModel):
    username: Annotated[str, Field(min_length=1, max_length=50)]
    email: EmailStr
    password: Annotated[str, Field(min_length=6)]

class Login(BaseModel):
    username: Annotated[str, Field(min_length=1, max_length=15)]
    password: Annotated[str, Field(min_length=1, max_length=50)]

class HabitForm(BaseModel):
    title: Annotated[str, Field(min_length=2, max_length=50)]
    category_id: Annotated[int, Field(gt=0)]
    target_days_per_week: Annotated[int, Field(ge=1, le=7)]
    description: Annotated[str, Field(max_length=200)] = ""

class CategoryForm(BaseModel):
    name: Annotated[str, Field(min_length=2, max_length=50)]
    description: Annotated[str, Field(min_length=2, max_length=200)]

class CSVHabitRow(BaseModel):
    title: str = Field(min_length=2, max_length=50)
    category: str
    target_days_per_week: int = Field(ge=1, le=7)
    description: str = Field(default="", max_length=200)
