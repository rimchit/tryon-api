from fastapi import FastAPI, UploadFile
from fastapi.responses import FileResponse
from gradio_client import Client, handle_file
import asyncio
import requests
import os

app = FastAPI()

client = Client("WeShopAI/WeShopAI-Virtual-Try-On")

@app.post("/tryon")
async def try_on(cloth: UploadFile, person: UploadFile):
    # save input images
    with open("cloth.jpg", "wb") as f:
        f.write(await cloth.read())

    with open("person.jpg", "wb") as f:
        f.write(await person.read())

    loop = asyncio.get_event_loop()

    # AI run
    result = await loop.run_in_executor(
        None,
        lambda: client.predict(
            main_image=handle_file("cloth.jpg"),
            background_image=handle_file("person.jpg"),
            api_name="/generate_image"
        )
    )

    # 🔥 HF dan yuklab olish
    hf_url = f"https://weshopai-weshopai-virtual-try-on.hf.space/gradio_api/file={result}"
    img_data = requests.get(hf_url).content

    # lokalga saqlash
    output_path = "result.png"
    with open(output_path, "wb") as f:
        f.write(img_data)

    # 🔥 foydalanuvchiga berish
    return FileResponse(output_path, media_type="image/png")
