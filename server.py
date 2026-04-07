from fastapi import FastAPI, UploadFile
from gradio_client import Client, handle_file
import asyncio

app = FastAPI()

client = Client("WeShopAI/WeShopAI-Virtual-Try-On")

@app.post("/tryon")
async def try_on(cloth: UploadFile, person: UploadFile):
    with open("cloth.jpg", "wb") as f:
        f.write(await cloth.read())

    with open("person.jpg", "wb") as f:
        f.write(await person.read())

    loop = asyncio.get_event_loop()

    result = await loop.run_in_executor(
        None,
        lambda: client.predict(
            main_image=handle_file("cloth.jpg"),
            background_image=handle_file("person.jpg"),
            api_name="/generate_image"
        )
    )

    return {
        "result": f"https://weshopai-weshopai-virtual-try-on.hf.space/gradio_api/file={result}"
    }
