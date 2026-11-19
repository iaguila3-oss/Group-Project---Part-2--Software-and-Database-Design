from typing import Optional
from pydantic import BaseModel
from .resources import Resource
from .menu_items import MenuItem

class RecipeBase(BaseModel):
    amount: float | int

class RecipeCreate(RecipeBase):
    menu_item_id: int
    resource_id: int

class RecipeUpdate(BaseModel):
    menu_item_id: Optional[int] = None
    resource_id: Optional[int] = None
    amount: Optional[float | int] = None

class Recipe(RecipeBase):
    id: int
    menu_item_id: int
    resource_id: int
    menu_item: Optional[MenuItem] = None
    resource: Optional[Resource] = None

    class ConfigDict:
        from_attributes = True