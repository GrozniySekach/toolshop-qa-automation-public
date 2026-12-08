from pydantic import BaseModel, ConfigDict, Field, RootModel


class CategoryResponse(BaseModel):
    model_config = ConfigDict(strict=True, hide_input_in_errors=True)

    id: str = Field(pattern=r"\S")
    name: str = Field(pattern=r"\S")
    slug: str = Field(pattern=r"\S")
    parent_id: str | None = None
    sub_categories: list[CategoryResponse] = Field(default_factory=list)


class CategoryListResponse(RootModel[list[CategoryResponse]]):
    model_config = ConfigDict(strict=True, hide_input_in_errors=True)
