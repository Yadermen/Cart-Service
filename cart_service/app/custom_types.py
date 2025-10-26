from fastapi_storages.integrations.sqlalchemy import FileType as _FileType
from fastapi_storages import FileSystemStorage


class FileType(_FileType):
    def __init__(self, *args: any, **kwargs: any) -> None:
        super().__init__(
            storage=FileSystemStorage(path='/tmp'), *args, **kwargs
        )
