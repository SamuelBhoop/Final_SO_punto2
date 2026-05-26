from fastapi import FastAPI, File, UploadFile, Form, HTTPException
import boto3
from botocore.exceptions import ClientError

app = FastAPI()

BUCKET_NAME = "user-1138025476-ueia-so"
s3_client = boto3.client("s3", region_name="us-east-1")

ALLOWED_TYPES = ["image/png", "image/jpeg", "image/jpg"]

@app.get("/")
def read_root():
    return {"message": "Universidad EIA"}


@app.post("/upload/")
async def upload_image(
    username: str = Form(...),
    file: UploadFile = File(...)
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Formato no permitido: {file.content_type}. Solo PNG o JPG/JPEG."
        )

    contents = await file.read()
    s3_key = f"{username}/{file.filename}"

    try:
        s3_client.put_object(
            Bucket=BUCKET_NAME,
            Key=s3_key,
            Body=contents,
            ContentType=file.content_type
        )
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "message": "Imagen subida exitosamente",
        "usuario": username,
        "archivo": file.filename,
        "s3_key": s3_key
    }


@app.get("/image/")
def get_image(username: str, filename: str):
    s3_key = f"{username}/{filename}"

    try:
        s3_client.head_object(Bucket=BUCKET_NAME, Key=s3_key)
    except ClientError as e:
        code = e.response["Error"]["Code"]
        if code == "404":
            raise HTTPException(
                status_code=404,
                detail=f"No existe la imagen '{filename}' para el usuario '{username}'."
            )
        raise HTTPException(status_code=500, detail=str(e))

    url = s3_client.generate_presigned_url(
        "get_object",
        Params={"Bucket": BUCKET_NAME, "Key": s3_key},
        ExpiresIn=3600
    )

    return {
        "usuario": username,
        "archivo": filename,
        "url": url
    }
