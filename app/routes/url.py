from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
from app.models.schema import URLCreate, URLResponse
from app.services.dynamo_service import DynamoService

router = APIRouter()
db_service = DynamoService()


@router.post("/shorten", response_model=URLResponse)
def shorten_url(data: URLCreate):
    code = db_service.create_short_url(str(data.target_url))
    return {"short_code": code, "original_url": str(data.target_url), "access_count": 0}

@router.get("/{short_code}")
def redirect_to_url(short_code: str):
    item = db_service.get_and_increment(short_code)
    if not item:
        raise HTTPException(status_code=404, detail="URL não encontrada")
    return RedirectResponse(url=item['original_url'])

@router.get("/stats/{short_code}")
def get_stats(short_code: str):
    item = db_service.table.get_item(Key={'short_code': short_code})
    if 'Item' not in item:
        raise HTTPException(status_code=404, detail="URL não encontrada")
    return item['Item']