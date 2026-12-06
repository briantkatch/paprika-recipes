from __future__ import annotations

from abc import ABCMeta, abstractmethod, abstractproperty
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Iterable, Iterator, Optional

from typing_extensions import TypedDict

if TYPE_CHECKING:
    from .recipe import BaseRecipe


UNKNOWN = Any  # Used for documenting unknown API responses


@dataclass
class RemoteRecipeIdentifier:
    hash: str
    uid: str


class RecipeManager(metaclass=ABCMeta):
    def __iter__(self) -> Iterator[BaseRecipe]:
        yield from self.recipes

    @abstractproperty
    def recipes(self) -> Iterable[BaseRecipe]: ...

    @abstractmethod
    def count(self) -> int: ...


class ConfigDict(TypedDict, total=False):
    default_account: str


class Nutrition(TypedDict, total=False):
    """Structured nutrition data used by Paprika 4 to render a nutrition table.

    Unset values are None. Fat, carbohydrate, fiber, sugar, and protein values
    are in grams; cholesterol and sodium are in milligrams.
    """

    calories: Optional[float]
    total_fat: Optional[float]
    saturated_fat: Optional[float]
    trans_fat: Optional[float]
    polyunsaturated_fat: Optional[float]
    monounsaturated_fat: Optional[float]
    cholesterol: Optional[float]
    sodium: Optional[float]
    total_carbohydrate: Optional[float]
    dietary_fiber: Optional[float]
    total_sugars: Optional[float]
    added_sugars: Optional[float]
    protein: Optional[float]
    vitamin_d: Optional[float]
    calcium: Optional[float]
    iron: Optional[float]
    potassium: Optional[float]
    serving_size: Optional[str]
    serving_grams: Optional[float]
    servings: Optional[float]
    overrides: UNKNOWN
    version: int
