from pydantic import BaseModel, ConfigDict, Field, RootModel


class BrandResponse(BaseModel):
    model_config = ConfigDict(strict=True, hide_input_in_errors=True)

    id: str = Field(pattern=r"\S")
    name: str = Field(pattern=r"\S")
    slug: str = Field(pattern=r"\S")


class BrandListResponse(RootModel[list[BrandResponse]]):
    model_config = ConfigDict(strict=True, hide_input_in_errors=True)
