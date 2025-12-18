import os
import json
import re
import time
import sqlite3

from fastapi import FastAPI, Query, Request, HTTPException, Depends, status, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

import asyncio
from pydantic import BaseModel


__location__ = os.path.realpath(os.path.join(os.getcwd(), os.path.dirname(__file__)))
print("service started")
app = FastAPI()

# Security
security = HTTPBearer()

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Verify the Bearer token against the API_SECRET environment variable.
    """
    api_secret = os.getenv("API_SECRET")
    if not api_secret:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="API_SECRET not configured"
        )
    
    if credentials.credentials != api_secret:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return credentials.credentials


class SageCreds(BaseModel):
    user: str
    password: str

url_to_node = {
    "https://storage.sagecontinuum.org/api/v1/data/imagesampler-bottom-2726/sage-imagesampler-bottom-0.3.7": "W097",
    "https://storage.sagecontinuum.org/api/v1/data/imagesampler-bottom-2711/sage-imagesampler-bottom-0.3.7": "W069",
    "https://storage.sagecontinuum.org/api/v1/data/imagesampler-hanwhaptz-2714/sage-imagesampler-hanwhaptz": "W069",
}

@app.get('/api/list')
async def list_all(
    limit: int = Query(default=100, description="Maximum number of entries to return"),
    token: str = Depends(verify_token)
):
    db_path = "./data/vlm.db"

    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            'SELECT timestamp, model, prompt, response, image, output FROM vlm ORDER BY timestamp DESC LIMIT ?',
            (limit,)
        )
        rows = cursor.fetchall()
        
    response_data = {}
    
    for timestamp, model, prompt, response, image_url, output in rows:
        node_name = url_to_node.get(image_url[0:101], None)
        if node_name:
            response_data.setdefault(node_name, []).append({
                'image_url': image_url,
                'results': {
                    "model": model,
                    "prompt": prompt, 
                    "response": response,
                },
                'detected': False if output == "0" else True,
                'timestamp': timestamp
            })

    return response_data


@app.get('/api/list-fire')
async def list_all(
    limit: int = Query(default=100, description="Maximum number of entries to return"),
    token: str = Depends(verify_token)
):
    db_path = "./data/vlm.db"

    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            "SELECT timestamp, model, prompt, response, image, output FROM vlm WHERE prompt LIKE '%fire%' ORDER BY timestamp DESC LIMIT ?",
            (limit,)
        )
        rows = cursor.fetchall()
        
    response_data = {}
    
    for timestamp, model, prompt, response, image_url, output in rows:
        node_name = url_to_node.get(image_url[0:101], None)
        if node_name:
            response_data.setdefault(node_name, []).append({
                'image_url': image_url,
                'results': {
                    "model": model,
                    "prompt": prompt, 
                    "response": response,
                },
                'detected': False if output == "0" else True,
                'timestamp': timestamp
            })

    return response_data

    # conn = sqlite3.connect('./data/vlm.db')
    # cursor = conn.cursor()
    
    # query = "SELECT * FROM vlm ORDER BY timestamp DESC LIMIT 20"
    # cursor.execute(query)
    # rows = cursor.fetchall()

    # column_names = [description[0] for description in cursor.description]

    # cursor.close()
    # conn.close()

    # return [{column_name: value for column_name, value in zip(column_names, row) if column_name != "id"} for row in rows]


# @app.get('/api/sagenode/detected')
# async def api_prompt_chart_llm():
#     conn = sqlite3.connect('./data/vlm.db')
#     cursor = conn.cursor()
    
#     query = "SELECT * FROM vlm WHERE output = 1 ORDER BY timestamp DESC LIMIT 20"
#     cursor.execute(query)
#     rows = cursor.fetchall()

#     column_names = [description[0] for description in cursor.description]

#     cursor.close()
#     conn.close()

#     return [{column_name: value for column_name, value in zip(column_names, row) if column_name != "id"} for row in rows]


@app.route('/')
def hello():
    return 'Backend, use /api'

if __name__ == "__main__":
    pass