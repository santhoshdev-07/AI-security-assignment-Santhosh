import logging
from fastapi import FastAPI, HTTPException, Query, Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from app import database, service
from app.client import ExternalAPIError

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="Secure Book Data Retrieval API")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.on_event("startup")
def startup():
    database.init_db()
    logger.info("Application started")

# No URL parameter on purpose: the destination is fixed in config.
@app.post("/books/sync")
@limiter.limit("5/minute")
def sync(request: Request):
    try:
        return service.sync_books()
    except ExternalAPIError:
        raise HTTPException(status_code=502, detail="Could not fetch data from external API")
    except Exception:
        logger.exception("Unexpected error during sync")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/books")
@limiter.limit("60/minute")
def get_books(request: Request,
              limit: int = Query(50, ge=1, le=100),
              offset: int = Query(0, ge=0)):
    return database.list_books(limit, offset)
